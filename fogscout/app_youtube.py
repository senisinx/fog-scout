"""Mixin of App (1.10): YouTube upload – the settings card under Einstellungen → Verbindungen (client id and
secret, login, privacy, status), the events of the ``ytupload.Uploader`` thread, and what the recordings
tab needs (enqueue a clip or a round, links of uploaded videos)."""
from __future__ import annotations

import dataclasses
import logging
import math
import os
import re
import time
from types import SimpleNamespace

from . import encoders, filekey, fsops, launch, obsrec, scope, spotify, uploadcover, ytupload
from . import uimodel as ui
from .capture import foreground_root, is_game_window
from .config import DEFAULTS
from .diagnose import Told
from .i18n import _
from .lobby import killer_label_en

log = logging.getLogger("fogscout")
FOLDER_EVERY_S = 5.0      # recorder.folder() asks every drive letter on Windows – not four times a second


def sound_sources(settings) -> tuple:
    """The sources chosen for the one sound of a round (the instant clips' own)."""
    return obsrec.clip_choice(settings)


def _beside(app) -> tuple:
    """FSC-0132: (folder, place) of the other folders with recordings or clips, as they were seen last."""
    others = getattr(app.recorder, "others", None)
    return tuple((one.root.folder or "", one.root.place) for one in others.every()) if others is not None else ()


class YouTubeUpload:
    def _youtube_init(self):
        self.youtube = ytupload.Uploader(lambda kind, data: self.events.put(("youtube", kind, data)),
                                         cache=os.path.join(self.data_dir, "cache", "youtube"),
                                         store=os.path.join(self.data_dir, ytupload.QUEUE_FILE))
        self._yt_sent = None                 # (paused, sources, (folder, place)) last given to the thread
        self._yt_folder, self._yt_folder_at = (None, ""), 0.0
        self._yt_others = ()                 # FSC-0132: … and those beside it (_beside)
        self._yt_queued = set()              # rels waiting (mirror of the thread's queue, for the tables)
        self.youtube.hold_back = self._yt_round_runs
        self.youtube.awaited = lambda *file: self.recorder.awaited(*file)
        self.youtube.choice = self._yt_hidden
        self.youtube.game_open = lambda: getattr(self, "game", None) is not None
        self._youtube_setting(save=False)    # reads the queue, before the thread looks for work
        if not self.settings.get("youtube_client_id"):
            self.youtube.hold()              # started over or not readable: the choice of the sound was another one
        self._youtube_start()                # … youtube.start()

    def _youtube_start(self):
        """FSC-0081: with "Minimal" the thread rests, or is not there yet – the queue stays as it is."""
        self._yt_sent, rest = None, not scope.has(self.settings, "youtube")
        self.youtube.rest(rest)
        if not rest and self.youtube.ident is None:
            self.youtube.start()

    # ---------------------------------------------------------- settings card (Einstellungen → Verbindungen)
    def _youtube_card(self, more):
        yc = self._reg("st.more.youtube", ui.LabelFrame(more, text=_("YouTube"), padding=8))
        yc.pack(fill="x", pady=(8, 0))
        self.yt_on_var = ui.BooleanVar(value=bool(self.settings.get("youtube_on", False)))
        self._reg("st.more.yt_on", ui.Checkbutton(yc, text=_("Clips automatisch auf YouTube hochladen"),
                                                   variable=self.yt_on_var, command=self._youtube_setting)).pack(anchor="w")
        self.yt_sound_var = ui.BooleanVar(value=bool(self.settings.get("youtube_one_sound", True)))   # FSC-0021
        self._reg("st.more.yt_sound", ui.Checkbutton(yc, text=_("Nur den hörbaren Ton hochladen"),
                                                      variable=self.yt_sound_var, command=self._youtube_setting)).pack(anchor="w")
        self.yt_voices_var = ui.StringVar(value="")
        self._reg("st.more.yt_voices", ui.Label(yc, textvariable=self.yt_voices_var,                # 1.57.216
                                                 style="Dim.TLabel", wraplength=420)).pack(anchor="w")
        self._yt_voices_text()
        row = ui.Frame(yc)
        row.pack(fill="x", pady=(4, 0))
        self._reg("st.more.yt_id.label", ui.Label(row, text=_("Client-ID"))).pack(side="left")
        self.yt_id_var = ui.StringVar(value=str(self.settings.get("youtube_client_id", "")))
        self.yt_id_var.trace_add("write", lambda *a: self._youtube_setting())
        self._reg("st.more.yt_id", ui.Entry(row, textvariable=self.yt_id_var, width=34)).pack(side="left", padx=6)
        self._reg("st.more.yt_secret.label", ui.Label(row, text=_("Client-Secret"))).pack(side="left")
        self.yt_secret_var = ui.StringVar(value=spotify.unprotect(self.settings.get("youtube_client_secret", "")))
        self._yt_secret_loaded = self.yt_secret_var.get().strip()   # 1.28: only a new input is stored
        self.yt_secret_var.trace_add("write", lambda *a: self._youtube_setting())
        secret = self._reg("st.more.yt_secret", ui.Entry(row, textvariable=self.yt_secret_var, width=22))
        secret._dbdms_secret = True
        secret.pack(side="left", padx=6)
        self._reg("st.more.yt_file", ui.Button(row, text=_("Client-Datei laden …"),
                                                command=self._youtube_file)).pack(side="left")       # 1.10.1
        self._reg("st.more.yt_console", ui.Button(row, text=_("Google Cloud Console öffnen"),
                                                   command=lambda: launch.open_url(ytupload.CONSOLE))).pack(side="left", padx=(6, 0))
        row2 = ui.Frame(yc)
        row2.pack(fill="x", pady=(4, 0))
        self._reg("st.more.yt_privacy.label", ui.Label(row2, text=_("Sichtbarkeit"))).pack(side="left")
        self._yt_privacies = [(k, _(label)) for k, label in ytupload.PRIVACY]
        current = str(self.settings.get("youtube_privacy", "private"))
        self.yt_privacy_var = ui.StringVar(value=dict(self._yt_privacies).get(current, self._yt_privacies[0][1]))
        cb = self._reg("st.more.yt_privacy", ui.Combobox(row2, textvariable=self.yt_privacy_var, state="readonly",
                                                          width=14, values=[lbl for _k, lbl in self._yt_privacies]))
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self._youtube_setting())
        self._reg("st.more.yt_login", ui.Button(row2, text=_("Mit YouTube verbinden"),
                                                 command=self._youtube_login)).pack(side="left", padx=(6, 0))
        self._reg("st.more.yt_logout", ui.Button(row2, text=_("YouTube-Verbindung trennen"),
                                                  command=self._youtube_logout)).pack(side="left", padx=(6, 0))
        # 1.11: playlists – the login asks for the wider scope "youtube" only with this box ticked
        row3 = ui.Frame(yc)
        row3.pack(fill="x", pady=(4, 0))
        self.yt_pl_var = ui.BooleanVar(value=bool(self.settings.get("youtube_playlists", False)))
        self._reg("st.more.yt_pl_on", ui.Checkbutton(row3, text=_("Uploads in Playlists einsortieren"),
                                                      variable=self.yt_pl_var,
                                                      command=self._youtube_playlists_toggle)).pack(side="left")
        self._reg("st.more.yt_pl_load", ui.Button(row3, text=_("Playlists laden"),
                                                   command=self._youtube_playlists_load)).pack(side="left", padx=(6, 0))
        row4 = ui.Frame(yc)
        row4.pack(fill="x", pady=(4, 0))
        self.yt_pl_vars = {"clip": ui.StringVar(), "round": ui.StringVar()}
        self._yt_pl_items = []
        self._reg("st.more.yt_pl_clip.label", ui.Label(row4, text=_("Clips in"))).pack(side="left")
        self.yt_pl_cbs = {"clip": self._reg("st.more.yt_pl_clip", ui.Combobox(
            row4, textvariable=self.yt_pl_vars["clip"], state="readonly", width=22, values=[]))}
        self.yt_pl_cbs["clip"].pack(side="left", padx=6)
        self._reg("st.more.yt_pl_round.label", ui.Label(row4, text=_("Runden in"))).pack(side="left", padx=(10, 0))
        self.yt_pl_cbs["round"] = self._reg("st.more.yt_pl_round", ui.Combobox(
            row4, textvariable=self.yt_pl_vars["round"], state="readonly", width=22, values=[]))
        self.yt_pl_cbs["round"].pack(side="left", padx=6)
        for cb in self.yt_pl_cbs.values():
            cb.bind("<<ComboboxSelected>>", lambda e: self._youtube_setting())
        self._yt_playlists_fill()
        self.yt_status_var = ui.StringVar(value="")
        self._reg("st.more.yt_status", ui.Label(yc, textvariable=self.yt_status_var, wraplength=420,
                                                 style="Dim.TLabel")).pack(anchor="w", pady=(4, 0))
        row5 = ui.Frame(yc)
        row5.pack(fill="x")
        self.yt_elsewhere_btn = self._reg("st.more.yt_elsewhere", ui.Button(      # FSC-0087: there only while some wait
            row5, text=_("Uploads anderer Ordner herausnehmen …"), command=self._yt_elsewhere_ask))
        self._yt_elsewhere_show()
        self._reg("st.more.yt_text", ui.Label(yc, text=_(
            "Clips lädt Fog Scout von selbst hoch, Runden nur auf Wunsch – nie während Lobby oder Runde, "
            "höchstens 100 am Tag.\n"
            "1. In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.\n"
            "2. OAuth-Client „Desktop-App“ erstellen und den Zustimmungsbildschirm veröffentlichen.\n"
            "3. Die JSON-Datei hier laden, dann „Mit YouTube verbinden“.\n"
            "Für Playlists einmal neu verbinden."),
            style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(4, 0))

    def _yt_voices_text(self):
        """1.57.216: whose voices go up – as the box above says (FSC-0021)."""
        text = (
            _("Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird höchstens eine Tonspur. "
              "Discord und Mikrofon sind darin, wenn sie für den Clip gewählt waren, bei Runden für Sofort-Clips.")
            if self.yt_sound_var.get() else
            _("Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird die Datei mit all "
              "ihren Tonspuren, auch Discord und Mikrofon."))
        if obsrec.own_wanted(self.settings):                 # FSC-0099: RECHT-001
            text += " " + _("Im PC-Ton und im Hintergrund können Musik und Stimmen aus anderen Programmen sein. An Musik können andere Rechte haben.")
        self.yt_voices_var.set(text)

    def _youtube_setting(self, save=True):
        on, cid = bool(self.yt_on_var.get()), self.yt_id_var.get().strip()
        secret = self.yt_secret_var.get().strip()
        privacy = next((k for k, lbl in self._yt_privacies if lbl == self.yt_privacy_var.get()), "private")
        manage = bool(self.yt_pl_var.get())
        one_sound = bool(self.yt_sound_var.get())
        self._yt_voices_text()
        playlists = {key: self._yt_pl_id(var.get()) for key, var in self.yt_pl_vars.items()}
        if save:
            if cid != (self.settings.get("youtube_client_id") or "") or secret != self._yt_secret_loaded:
                self.settings.set("youtube_token", "")            # CR-016: the old client's sign-in goes with it
            self.settings.set("youtube_on", on)
            self.settings.set("youtube_client_id", cid)
            if secret != self._yt_secret_loaded:         # 1.28 (audit F2b): a value not readable here stays
                self._yt_secret_loaded = secret
                try:
                    self.settings.set("youtube_client_secret", spotify.protect(secret))
                except spotify.CannotProtect:            # works for this session (the field holds it), not stored
                    self._log(_("YouTube: Client-Secret gilt nur bis zum Beenden – die Windows-Verschlüsselung ist "
                                "nicht verfügbar, darum wird es nicht gespeichert."), "System")
            self.settings.set("youtube_privacy", privacy)
            self.settings.set("youtube_playlists", manage)
            for key, pid in playlists.items():
                self.settings.set(f"youtube_playlist_{key}", pid)
            self._save_soon()
        sound = one_sound != bool(self.settings.get("youtube_one_sound", True))
        if sound:
            self.settings.set("youtube_one_sound", one_sound)
        self.youtube.configure(on, cid, secret, privacy, self.settings.get("youtube_token", ""),
                               self.settings.get("youtube_queue") or [], self.settings.get("youtube_quota") or {},
                               manage=manage, playlists=playlists, one_sound=one_sound, sources=sound_sources(self.settings))
        if sound and not self.settings.save():               # FSC-0032: at once – the program may end before _save_soon
            self._save_soon()
        self._yt_mirror(self.youtube.rows())

    def _yt_sound_now(self):
        """FSC-0032: a source for the one sound was ticked or taken out: the uploader learns it and the disk has it before
        anything that can take long – looking for the recordings folder took seconds, and the old choice went up."""
        self.settings.set("rec_clip_sources", [k for k in obsrec.SOURCES if self.rec_clip_src_vars[k].get()])
        self.youtube.set_sources(sound_sources(self.settings))
        if not self.settings.save():
            self._save_soon()

    def _youtube_login(self):
        self._youtube_setting()
        if not ytupload.valid_client_id(self.yt_id_var.get()) or not self.yt_secret_var.get().strip():
            self.yt_status_var.set(_("YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen."))
            return
        self.yt_status_var.set(_("YouTube: öffne die Anmeldung im Browser …"))
        self.youtube.login()

    def _youtube_logout(self):
        """1.57.194: the stored sign-in goes before the thread is told – a setting changed while it had not answered
        yet handed the old token to it again (configure). The playlists Google listed and the ones chosen belong to
        that account: gone too (they are not exported either, config.LOCAL_KEYS). Client-ID and Client-Secret stay
        (the user's own OAuth client, for the next sign-in). Fog Scout revokes nothing at Google itself – the access
        is withdrawn at myaccount.google.com/permissions."""
        self.settings.set("youtube_token", "")
        self.settings.set("youtube_playlist_names", {})
        for key in self.yt_pl_vars:
            self.settings.set(f"youtube_playlist_{key}", "")
        self._save_soon()
        self.youtube.logout()
        self._yt_playlists_fill()

    # ---------------------------------------------------------- playlists (1.11)
    def _yt_pl_names(self) -> dict:
        names = self.settings.get("youtube_playlist_names") or {}
        return {str(k): str(v) for k, v in names.items() if k} if isinstance(names, dict) else {}

    def _yt_playlists_fill(self):
        """The two choices: "(keine)" + the playlists Google listed; a chosen id Google no longer lists stays
        selectable under its id. Labels are made unique (two playlists may share a title)."""
        names = self._yt_pl_names()
        chosen = {key: str(self.settings.get(f"youtube_playlist_{key}") or "") for key in self.yt_pl_vars}
        for pid in chosen.values():
            if pid:
                names.setdefault(pid, pid)
        items, seen = [("", _("(keine)"))], {_("(keine)")}
        for pid, title in sorted(names.items(), key=lambda kv: (kv[1].lower(), kv[0])):
            label = title
            if label in seen:
                label = f"{title} ({pid[-4:]})"
            seen.add(label)
            items.append((pid, label))
        self._yt_pl_items = items
        labels = [lbl for _pid, lbl in items]
        for key, cb in self.yt_pl_cbs.items():
            cb.configure(values=labels)
            self.yt_pl_vars[key].set(next((lbl for pid, lbl in items if pid == chosen[key]), labels[0]))

    def _yt_pl_id(self, label: str) -> str:
        return next((pid for pid, lbl in self._yt_pl_items if lbl == label), "")

    def _youtube_playlists_toggle(self):
        self._youtube_setting()
        if self.yt_pl_var.get() and self._yt_ready() and not self._yt_pl_names():
            self.yt_status_var.set(_("YouTube: lade Playlists …"))
            self.youtube.list_playlists()

    def _youtube_playlists_load(self):
        self._youtube_setting()
        if not self.yt_pl_var.get():
            self.yt_status_var.set(_("YouTube: zuerst „Uploads in Playlists einsortieren“ anhaken."))
            return
        if not self._yt_ready():
            self.yt_status_var.set(_("YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken."))
            return
        self.yt_status_var.set(_("YouTube: lade Playlists …"))
        self.youtube.list_playlists()

    def _youtube_file(self, path=None):
        """1.10.1: the client_secret_….json Google offers after the OAuth client was created – no copying of id
        and secret by hand (Google shows the secret only once). The file is read once and stays where it is."""
        if path is None:
            from .official import downloads_dir
            start = downloads_dir()
            self._qt_file("open", _("Client-Datei von Google laden"), start if os.path.isdir(start) else "",
                          self._youtube_file)
            return
        try:
            cid, secret = ytupload.read_client_file(path)
        except ValueError as e:
            self._inform(_("Client-Datei laden"), _("Das ist keine Client-Datei von Google ({error}).", error=e))
            return
        self.yt_id_var.set(cid)
        self.yt_secret_var.set(secret)
        self._youtube_setting()
        self.yt_status_var.set(_("YouTube: Client-ID und Client-Secret aus {file} übernommen – jetzt „Mit YouTube verbinden“ klicken.",
                               file=os.path.basename(path)))
        self._log(Told(_("YouTube: Client-Daten aus {file} übernommen.", file=os.path.basename(path)), os.path.basename(path)), "System")

    def _youtube_tick(self):
        """Every tick: the thread learns whether uploads must pause and where the recordings are. 1.11.2: paused
        not only during a round (map detected / OBS recording) but from the lobby on – searching, lobby found,
        custom game, loading screen – while the game window is there: the upload saturates the upstream, and the
        connection to the server is made before the banner (before, the first ~40 s of a match were unprotected)."""
        yt = getattr(self, "youtube", None)
        if yt is None:
            return
        if getattr(getattr(self, "qt", None), "uploads", None) is not None:
            self._yt_list_show()                          # its window is open
        elif getattr(self, "_yt_seen", None) is not None:
            self._yt_seen = None
        now, pause = time.time(), self._yt_pause_wanted()
        yt.latch()                                        # FSC-0126: the switch counts from here on for all that waits
        if pause and not (self._yt_sent and self._yt_sent[0]):
            yt.set_paused(True)                           # FSC-0073: before the drive is asked – that can take its time
        # 1.38.23 (PERF-7): off, nothing queued, no copy left over and no link to tell – no drive lookup
        if (yt.on or yt.jobs or yt.sweeping or yt.told) and (now - self._yt_folder_at >= FOLDER_EVERY_S
                                                              or self._yt_folder[1] != self.recorder.place):      # FSC-0087: at once
            self._yt_folder, self._yt_folder_at, self._yt_others = self.recorder.where(), now, _beside(self)
        state = (pause, sound_sources(self.settings), self._yt_folder, *filter(None, [getattr(self, "_yt_others", ())]))
        if state != self._yt_sent:
            self._yt_sent = state
            yt.set_state(*state[:2], *state[2], *state[3:])           # FSC-0021: at once, never half of it

    @staticmethod
    def _yt_key(rel: str, place: str = ""):
        """What a file is called in ``_yt_queued`` and ``_yt_up``: its name, in another folder than the normal one with its ``place``
        (recroots.place_of)."""
        return (place, rel) if place else rel

    def _yt_hidden(self) -> dict:
        """FSC-0126: what the upload thread asks before it sends anything: whether names are hidden, and how."""
        return {k: self.settings.get(k, DEFAULTS[k]) for k in uploadcover.KEYS}

    def _yt_hides(self) -> bool:
        return uploadcover.wanted(self._yt_hidden())

    def _yt_pause_wanted(self) -> bool:
        """A round runs, or DBD is open and the lobby state is not idle (search / lobby / custom)."""
        if self._round_running():
            return True
        in_game = getattr(self, "game", None) is not None
        return in_game and str((getattr(self, "_queue", None) or {}).get("state", "idle")) != "idle"

    def _yt_round_runs(self) -> bool:
        """FSC-0073: asked by the upload thread itself (Uploader.hold_back). The window may be held up, by a drive for one:
        then what the detection has found since still waits for it, and counts all the same."""
        if self._yt_pause_wanted():
            return True
        with self.events.mutex:
            waiting = [e for e in self.events.queue if not isinstance(e, tuple)]       # worker.Event
        return any(e.kind in ("detected", "match_loading", "match_start") or e.kind == "queue" and e.data.get("what") in ("search", "found")
                   for e in waiting)

    _yt_up = frozenset()                 # rels in the queue whose video is up: only the playlist is still to come
    YT_UP_KEPT = 5                       # … at most so many that are up
    _yt_seen, _yt_no_list = None, {}     # while the window is open: key -> (Job, Row) of what it showed; rel -> why it is in no playlist
    _yt_pct, _yt_sent_pct = 0, None      # how far the last upload came, … and while one runs (overview.upload_row)
    _yt_pictures = None                  # qt_library.ThumbLoader of the window of what waits
    _yt_asked = frozenset()              # clips put into the queue by hand (a new one goes by itself, quietly)

    # ---------------------------------------------------------- events from the thread
    def _youtube_event(self, kind, data):
        if kind == "status":
            text, ok = data
            self.yt_status_var.set(text)
            self._yt_sent_pct = self._yt_pct if text == _("YouTube: lädt hoch ({pct} %)", pct=self._yt_pct) else None
            if not ok:
                self._log(text, "Fehler")
        elif kind == "progress":
            self._yt_pct = int(100 * data[1] / max(1, data[2]))
        elif kind == "token":
            self.settings.set("youtube_token", str(data or ""))
            self._save_soon()
        elif kind == "queue":
            self._yt_mirror(data)
            self._rec_dirty = True
        elif kind == "store":                                 # FSC-0032: the queue lies in its own file
            if data == "broken":
                text = _("YouTube: Die Upload-Warteschlange war nicht lesbar und beginnt leer. Die alte Datei liegt als "
                         "{file} daneben.", file=ytupload.QUEUE_FILE + ".broken")
                self._log(text, "Fehler")
                self._inform(_("YouTube"), text)
            else:
                self._yt_old_values()
                self._yt_ask_held()
        elif kind == "held":                                  # FSC-0126: hidden names were switched on while a round waited
            self._yt_ask_held()
        elif kind == "done":
            self.recorder.set_link(data.get("kind", "clip"), data.get("rel", ""), data.get("id", ""), data.get("ident", ""),
                                   data.get("place", ""))
            if data.get("ident") and not data.get("place"):   # FSC-0073: of another folder, said when it came up
                return
            # 1.38.57 (security review): no video link in the log (it is pasted into issues; an unlisted/private
            # video stays findable) – the link is in the index, reachable per right-click
            self._log(Told(_("YouTube: hochgeladen – {file}", file=os.path.basename(data.get("rel", ""))), os.path.basename(data.get("rel", ""))), "System")
            if not (self.game is not None and not self.simulate and is_game_window(foreground_root())):
                self._note(_("YouTube"), _("Hochgeladen: {file}", file=os.path.basename(data.get("rel", ""))))
        elif kind == "failed" and data.get("maybe"):          # FSC-0032 (user): only told, never sent again by itself
            text = Told(_("YouTube: {file} ist vielleicht schon oben – bitte auf YouTube nachsehen. Von selbst lädt Fog Scout "
                     "das Video nicht noch einmal hoch.", file=os.path.basename(data.get("rel", ""))), os.path.basename(data.get("rel", "")))
            self._log(text, "Fehler")
            self._inform(_("YouTube"), text)
        elif kind == "failed":
            text = Told(_("YouTube: nicht hochgeladen – {file}: {why}", file=os.path.basename(data.get("rel", "")),
                     why=data.get("why", "")), os.path.basename(data.get("rel", "")))
            self._log(text, "Fehler")
            if data.get("kind") == "round" or data.get("rel") in getattr(self, "_yt_asked", ()):      # FSC-0021: asked for
                self._inform(_("YouTube"), text)              # by right-click – answered in the window
        elif kind == "playlists":                             # 1.11
            if data.get("ok"):
                names = {str(pid): str(title) for pid, title in (data.get("items") or []) if pid}
                self.settings.set("youtube_playlist_names", names)
                self._save_soon()
                self._yt_playlists_fill()
                self.yt_status_var.set(_("YouTube: {n} Playlists geladen – im Kasten auswählen", n=len(names)) if names
                                       else _("YouTube: keine Playlists auf dem Kanal – zuerst auf YouTube eine anlegen"))
            else:
                self._log(_("YouTube: Playlists nicht geladen – {why}", why=data.get("why", "")), "Fehler")
        elif kind == "playlist":
            file = os.path.basename(data.get("rel", ""))
            if data.get("ok"):
                self._yt_no_list = {rel: why for rel, why in self._yt_no_list.items() if rel != data.get("rel")}
                self._log(Told(_("YouTube: {file} in die Playlist einsortiert", file=file), file), "System")     # FSC-0071: never its title
            else:
                self._yt_no_list = {**self._yt_no_list, str(data.get("rel", "")): str(data.get("why", ""))}
                self._log(Told(_("YouTube: {file} hochgeladen, aber nicht in die Playlist – {why}", file=file,
                            why=data.get("why", "")), file), "Fehler")

    def _yt_mirror(self, rows):
        """The queue ``rows`` for the tables and menus: what is in it of the folder of now and those beside it, and what of that is
        up already."""
        beside = {place for _folder, place in _beside(self)}
        rows = [(self._yt_key(str(d["rel"]), d["folder"] if d.get("folder") in beside else ""), d) for d in rows
                if isinstance(d, dict) and d.get("rel") and (d.get("folder") in beside or self._yt_near(d.get("folder")))]
        self._yt_elsewhere_show()
        self._yt_queued = {key for key, _d in rows}
        self._yt_up = {key for key, d in rows if d.get("video")}

    # FSC-0087 (user): uploads of another recordings folder wait until that is chosen again
    def _yt_near(self, folder) -> bool:
        """``folder`` (filekey.place_of, "" = not known) may be the recordings folder of now. The uploader knows more of it,
        as soon as it was told which one is chosen."""
        yt, place = self.youtube, self.recorder.place
        return not yt.other(folder or "") if yt.place == place else filekey.may_be(folder or "", place)

    def _yt_elsewhere_show(self):
        btn = getattr(self, "yt_elsewhere_btn", None)
        if btn is None:
            return
        yt = getattr(self, "youtube", None)                       # the page is built before the queue is there
        if yt is not None and yt.elsewhere():
            btn.pack(side="left", pady=(4, 0))
        else:
            btn.pack_forget()

    def _yt_elsewhere_ask(self):
        """All of them out of the queue at once, after one question."""
        asked = self.youtube.elsewhere()
        if asked:
            self._ask(_("Uploads anderer Ordner"),
                      _("{n} Uploads warten, bis ihr Aufnahmeordner wieder gewählt ist.\n\nAlle aus der Warteschlange nehmen? "
                        "Die Dateien selbst bleiben, wo sie sind.", n=len(asked)),
                      lambda: self._yt_elsewhere_out(asked), ok_text=_("Herausnehmen"))

    def _yt_elsewhere_out(self, asked: list):
        n, stored = self.youtube.take_elsewhere(asked)
        self._log(_("YouTube: {n} Uploads anderer Ordner aus der Warteschlange genommen.", n=n), "System")
        if not stored:
            self._log(_("YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, stehen sie beim nächsten Start wieder "
                        "in der Warteschlange."), "Fehler")

    def _yt_old_values(self):
        """FSC-0032: queue and count of older versions out of the settings – only once the new file lies there."""
        if self.settings.get("youtube_queue") or self.settings.get("youtube_quota"):
            self.settings.set("youtube_queue", [])
            self.settings.set("youtube_quota", {})
            if not self.settings.save():
                self._save_soon()

    HELD_NAMES = 8                       # this many files are named in the question

    def _yt_ask_held(self):
        """FSC-0032 (user): asked once, for all together, whether uploads of an older version (or of settings that are
        gone, _youtube_init, or chose another sound, Uploader._load) still go up.
        Until then none of them does; the answer is kept in the queue. Closing the
        question is a no: the files stay, and what is up cannot be taken back."""
        held = self.youtube.held()
        if not held:
            return
        names = [os.path.basename(rel) for rel in held[:self.HELD_NAMES]]
        if len(held) > len(names):
            names.append(_("… und {n} weitere", n=len(held) - len(names)))
        self._ask(_("Wartende YouTube-Uploads"),
                  _("Es warten noch Uploads von früher ({n}):\n\n{files}\n\nSollen sie zu YouTube hochgeladen "
                    "werden? Bis zu deiner Antwort geht keiner davon hoch. Für den Ton gilt, was jetzt in den Einstellungen "
                    "gewählt ist. „Nicht hochladen“ nimmt sie aus der "
                    "Warteschlange, die Dateien bleiben.", n=len(held), files="\n".join(names))
                  + ("\n\n" + _("Runden gehen mit verdeckten Namen hoch. Auf dem Ergebnisbildschirm und in der Lobby bleiben Namen lesbar.")
                     if any(j.held and j.hide and j.kind == "round" for j in list(self.youtube.jobs)) else ""),
                  lambda: self._yt_held_answer(True), ok_text=_("Hochladen"), cancel_text=_("Nicht hochladen"),
                  unasked=True, no=lambda: self._yt_held_answer(False))

    def _yt_held_answer(self, yes: bool):
        held = self.youtube.held()
        if not yes:
            self.youtube.remove(*held, only=lambda j: j.held)
            self._log(_("YouTube: {n} Uploads von früher aus der Warteschlange genommen.", n=len(held)), "System")
            return
        place, folder = self.recorder.place, self.recorder.folder() or ""      # FSC-0071: once – it asks every drive letter
        if place != self.recorder.place:                           # another one was chosen just then: which it was is not known
            place = ""
        lost = self.youtube.release({rel: self._yt_ident(rel, folder) for rel in held}, place)
        if len(held) > len(lost):
            self._log(_("YouTube: {n} Uploads von früher freigegeben.", n=len(held) - len(lost)), "System")
        if lost:
            self._yt_not_queued(lost[0], self._yt_unread(), more=len(lost) - 1)

    @staticmethod
    def _yt_unread() -> str:
        return _("die Datei ist gerade nicht lesbar")

    def _yt_not_queued(self, rel: str, why: str, more: int = 0, show: bool = True):
        text = _("YouTube: nicht eingereiht – {file}: {why}", file=os.path.basename(rel), why=why)
        if more:
            text += " " + _("… und {n} weitere", n=more)
        self._log(Told(text, os.path.basename(rel)), "Fehler")
        if show:
            self._inform(_("YouTube"), text)

    YT_QUIT_S = 1.0                      # quitting waits this long for the upload thread, after Uploader.quit

    def _yt_quit(self):
        """The thread is told to end and waited for a moment (it may still be sending then). Its queue is in its file
        already; the links of videos that came up are stored here – its events are not looked at any more. FSC-0071: they
        stay in that file as well, and the next start tells them once more."""
        yt = self.youtube
        yt.quit()
        if yt.is_alive():
            yt.join(timeout=self.YT_QUIT_S)
        yt.flush()
        for d in yt.links():                                      # up, and the index does not have the link yet
            if d["place"]:                                        # FSC-0087: its own folder only
                self.recorder.set_link(d["kind"], d["rel"], d["id"], d["ident"], d["place"])

    # ---------------------------------------------------------- what the recordings tab asks for
    def _yt_who(self, role, killer) -> str:
        return killer_label_en(self._killer_of(killer)) if role == "killer" and killer else (self._role_name(role) or "")

    def _yt_enqueue(self, kind: str, rel: str, label: str, role: str, killer: str, t: float, seconds: float = 0.0,
                    source: float = 0.0, tracks=0, mix=False, ident="", key=None, edited=False, hide=False, at=""):
        """A file of the recordings folder into the upload queue (nothing twice). ``tracks``: the audio tracks OBS wrote
        into a round, as its index entry says (FSC-0021, 0/None = it does not; FSC-0099: obsrec.Named). ``mix``: a clip's first track is for
        certain the sound chosen for it (Clip.mix). ``source``: the start of the round
        a clip came from (a round's own is ``t``) – 1.57.206: the title names the killer of that round, 1.57.208: and
        its role (RecordingsTab._who_played). ``ident``: the file the user said yes to (_yt_ask_again).
        ``key``: the file that was just made (_yt_auto_clip) – this one is queued, whatever its name leads to by now, and the
        disk is not asked. FSC-0126: ``edited``: a clip just exported in an editor (True), or how many bytes that
        export had (Clip.edited_size): the list may be older than the file there by now. ``hide``: with hidden names, whatever the
        switch says by now (what the user said yes to). FSC-0132: ``at``: the other folder it is in (recroots.place_of)."""
        yt, row = getattr(self, "youtube", None), self._yt_key(rel, at)
        if yt is None or not rel or row in self._yt_queued:
            return False
        if not self._yt_video(rel):
            return False
        show = kind == "round" or rel in self._yt_asked
        if not yt.ready:
            self._yt_not_queued(rel, _("die Warteschlange ist gerade nicht lesbar"), show=show)
            return False
        if self._yt_linking(rel, at):                                 # FSC-0073: known only since the click
            text = _("YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen")
            self._log(text, "Fehler")
            if show:
                self._inform(_("YouTube"), text)
            return False
        if at and key is None:                                    # FSC-0132: which file it is, once its drive is awake
            self.recorder.ask_there(at, lambda: self._yt_ident(rel, *self._yt_where(at)), lambda now: self._yt_enqueue(
                kind, rel, label, role, killer, t, seconds, source, tracks, mix, ident,
                filekey.FileKey(at, rel, now), edited, hide, at))
            return False
        self._yt_queued.add(row)
        place = at or (key.place if key is not None else self.recorder.place)
        self._yt_coming = {self._yt_key(rel.replace(os.sep, "/"), at)}
        self._rec_protect()                                       # FSC-0071: first – cleaning up may be under way …
        now = "" if self.recorder.deleting((at, rel)) else self._yt_ident(rel) if key is None else \
            key.ident if key.seen else ""                         # … FSC-0073: and may have been faster
        if key is None and self.recorder.place != place:          # FSC-0087: another folder was chosen meanwhile: whose file was it?
            now = ""
        if not now:                                               # FSC-0032: another file could go up under its name
            self._yt_coming = set()
            self._yt_queued.discard(row)
            self._rec_protect()
            self._yt_not_queued(rel, self._yt_unread(), show=show)
            return False
        if not ident and yt.twin(rel.replace(os.sep, "/"), now):  # FSC-0087: not once more without his yes
            self._yt_coming = set()
            self._yt_queued.discard(row)
            self._rec_protect()
            self._yt_not_queued(rel, _("dieselbe Datei wartet schon, aus einem anderen Aufnahmeordner"), show=show)
            return False
        ident = ident or now
        edited = edited is True or type(edited) is int and edited > 0 and ident.startswith(f"{edited}-")     # fsops.identity
        start = t if kind == "round" else source
        rnd = next((r for r in self._joined().rounds if r.t == start), None) if start else None
        role, killer = self._who_played(SimpleNamespace(role=role, killer=killer), rnd)
        title, text = ytupload.describe(kind, label or "", self._yt_who(role, killer), t, seconds)
        stored = yt.add(ytupload.Job(rel=rel.replace(os.sep, "/"), kind=kind, title=title, description=text,
                                     ident=ident, tracks=tracks if ytupload.says_tracks(tracks) else 0,
                                     mix=mix is True, folder=place, hide=hide or self._yt_hides(), edited=edited))
        self._yt_coming = set()
        self._rec_protect()                                       # now with its folder
        self._yt_up = self._yt_up - {row}
        self._rec_dirty = True
        self._log(Told(_("YouTube: in die Warteschlange – {file}", file=os.path.basename(rel)), os.path.basename(rel)), "System")
        if not stored:
            self._log(Told(_("YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, geht {file} nicht hoch.",
                        file=os.path.basename(rel)), os.path.basename(rel)), "Fehler")
        return True

    def _yt_dequeue(self, rel: str, at: str = ""):
        """1.57.190 (review E-N2): a waiting upload taken back – PRIVACY.md promised it, nothing offered it. One that
        is being sent stops after its chunk; YouTube makes no video of an unfinished upload."""
        yt, row = getattr(self, "youtube", None), self._yt_key(rel, at)
        if yt is None or row not in self._yt_queued:
            return
        name, beside = rel.replace(os.sep, "/"), {place for _folder, place in _beside(self)}
        meant = [j for j in yt.jobs if j.rel == name and (j.folder == at if at or j.folder in beside else self._yt_near(j.folder))]
        if len(meant) > 1:                                        # FSC-0087: of several folders – the one of this very file
            now = self._yt_ident(rel)
            same = [j for j in meant if ytupload.alike(j.ident, now)] or meant
            meant = same if len(same) == 1 else [j for j in same if yt.here(j.folder, self.recorder.place)]
            if len(meant) != 1:
                text = _("YouTube: nicht herausgenommen – {file}: {why}", file=os.path.basename(rel), why=self._yt_unread())
                self._log(Told(text, os.path.basename(rel)), "Fehler")
                self._inform(_("YouTube"), text)
                return
        stored = yt.remove(name, only=lambda j: any(j is m for m in meant))
        self._yt_queued.discard(row)
        self._yt_taken(rel, stored)

    def _yt_taken(self, rel: str, stored: bool):
        self._rec_dirty = True
        self._log(Told(_("YouTube: aus der Warteschlange genommen – {file}", file=os.path.basename(rel)), os.path.basename(rel)), "System")
        if not stored:
            self._log(Told(_("YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, steht {file} beim nächsten Start "
                        "wieder in der Warteschlange.", file=os.path.basename(rel)), os.path.basename(rel)), "Fehler")

    # ---- the window of what waits (qt_uploads)
    def _yt_steps(self, job, pct=None, up=False) -> tuple:
        """The steps of one upload for its row, with what each is called; ``up``: nothing of it is left to do."""
        from .qt_uploads import Step
        names = {"names": _("Namen verdecken"), "sound": _("Nur eine Tonspur nehmen"), "send": _("Hochladen"), "list": _("In die Playlist")}
        out, why = [], self._yt_no_list.get(job.rel, "")
        for step, state in self.youtube.steps(job):
            if up:
                state = "miss" if step == "list" and why else "done"
            far = pct if step == "send" else job.far if step == "names" else None
            out.append(Step(names[step], state, f"{far} %" if state == "run" and far is not None else "",
                            why if state == "miss" else ""))
        return tuple(out)

    def _yt_follow(self, rows: list, jobs: list) -> list:
        """While the window is open, what went up stays in it with all its signs: it would be gone with the last one."""
        from . import qt_uploads
        if self._yt_seen is None:
            return rows
        here, up = {r.key for r in rows}, []
        for key, (job, row) in self._yt_seen.items():
            if key not in here and job.video:
                up.append((job, qt_uploads.Row(key, row.title, row.file, _("ist auf YouTube"), "ok", out=False, path=row.path,
                                               steps=self._yt_steps(job, up=True))))
        up = up[-self.YT_UP_KEPT:]
        self._yt_seen = {**{r.key: (job, r) for job, r in up}, **{r.key: (job, r) for (job, _s, _w), r in zip(jobs, rows)}}
        return [r for _job, r in up] + rows

    def _yt_list(self):
        from . import qt_uploads
        yt, rows, said = self.youtube, [], False
        jobs, status = yt.waiting(), str(yt.status or "")
        many = _("YouTube: {n} in der Warteschlange – {why}", n=sum(state != "away" for _j, state, _w in jobs), why="")
        status = status[len(many):] if status.startswith(many) else re.sub(r"^YouTube\s*[:：]\s*", "", status)
        pause, game = self._yt_pause_wanted(), getattr(self, "game", None) is not None
        for job, state, why in jobs:
            pct = self._yt_sent_pct if state == "busy" else None
            # DBD is what it waits for, or would; what is on its way waits for the round alone, its names are hidden already
            kept = state in ("", "later", "busy") and (pause or pct is None and game and job.hide and not job.edited)
            said = said or state in ("busy", "later")         # the row says it itself
            if job.now and kept and state == "":
                state = "next"
            words = {"up": _("ist auf YouTube, die Playlist fehlt noch"), "busy": status, "held": _("wartet auf deine Antwort"),
                     "away": _("wartet, bis sein Aufnahmeordner wieder gewählt ist"), "later": why,
                     "next": _("kommt gleich dran")}.get(state) or _("wartet")
            file, folder = os.path.basename(job.rel), yt.known_folder(job)
            steps = self._yt_steps(job, pct)
            if state not in ("busy", "next") and all(s.state == "todo" for s in steps):
                steps = ()                                        # it only waits: the line says why
            rows.append(qt_uploads.Row((id(job), job.rel), job.title or file,
                                       f"{file} · {_('Namen werden verdeckt')}" if job.hide and not job.edited else file, words,
                                       "ok" if state in ("busy", "up", "next") else "warn" if state in ("held", "later", "away") else "idle",
                                       pct, state != "up", "" if not kept else "wait" if job.now else "now",
                                       (fsops.rel_path(folder, job.rel) or "") if folder and state != "away" else "", steps))
        rows = self._yt_follow(rows, jobs)
        n = sum(r.out for r in rows)
        head = _("{n} Videos warten", n=n) if n > 1 else _("1 Video wartet") if n else _("Kein Video wartet")
        note = status[:1].upper() + status[1:] if n and not said else "" if rows else \
            _("Hier stehen deine Clips und Runden, bis sie auf YouTube sind.")
        return qt_uploads.Uploads(head, note, tuple(rows))

    def _yt_elsewhere(self, path: str) -> bool:
        """FSC-0132: ``path`` is in another folder than the normal one: its drive may sleep."""
        return path.startswith(tuple(os.path.join(f, "") for f in self.youtube.beside()))

    def _yt_list_open(self):
        if getattr(self, "youtube", None) is None:
            return
        if self._yt_pictures is None:                             # those of the tiles, from the same cache
            from .qt_gallery import VIDEO_THUMB
            from .qt_library import ThumbLoader
            self._yt_pictures = ThumbLoader(os.path.join(self.data_dir, "cache", "clips"), obsrec.ffmpeg_exe(), self.qt.devicePixelRatioF(),
                                            size=VIDEO_THUMB, busy=lambda: bool(self._hist), elsewhere=self._yt_elsewhere)
        self._yt_seen = {}
        self.qt.open_uploads(self._yt_list(), self._yt_pictures)

    def _yt_list_show(self):
        if self.qt.uploads is not None:
            self.qt.uploads.show_uploads(self._yt_list())

    def _yt_list_do(self, what, key):
        """„Jetzt hochladen“ ("now"), „Nach der Runde“ ("wait"), „Herausnehmen“ ("out"): this one, and only while it can be."""
        job = next((j for j, state, _why in self.youtube.waiting() if (id(j), j.rel) == key and state != "up"), None)
        if job is not None and what != "out":
            log.info("YouTube: one upload %s", "goes up at once, whatever DBD does" if what == "now" else "waits for the round again")
            self.youtube.hurry(job, what == "now")
        elif job is not None:
            stored = self.youtube.remove(job.rel, only=lambda j: j is job)
            at = self.youtube.beside_place(job.folder)
            if at or self._yt_near(job.folder):
                self._yt_queued -= {self._yt_key(job.rel, at), self._yt_key(job.rel.replace("/", os.sep), at)}
            self._yt_taken(job.rel, stored)
        self._yt_list_show()

    def _yt_takes_clips(self) -> bool:
        """New clips go up by themselves – what _yt_auto_clip asks, and „Schnell teilen“, to say so before the export."""
        return bool(self.settings.get("youtube_on", False) and getattr(self, "youtube", None) and self.youtube.linked)

    def _yt_auto_clip(self, name: str, label: str, role: str, killer: str, t: float, seconds: float = 0.0,
                      source: float = 0.0, mix=False, key=None, edited=False):
        """1.10: a new clip (F8 / editor) – uploaded by itself when the box is ticked and the login is there. ``key`` (filekey): the
        file as it was finished; only that one goes up, and none when it is not known. With it the disk is not asked: a drive may
        sleep, and this is the window's thread."""
        if not self._yt_takes_clips():
            return
        # 1.57.174: an editor opened before the folder changed – a video of the same name in the new one went up
        # FSC-0087: nor one of a folder that only may be the one of now; its path is asked for right after another was chosen
        at = key.place if key is not None and key.place and self.recorder.for_clips(key.place) else ""        # FSC-0133
        if at:
            meant = True
        elif key is None:
            meant = not os.path.isabs(name) or self._in_clips(name)
        elif not (meant := self.youtube.here(key.place, self.recorder.place)):
            meant = filekey.may_be(key.place, self.recorder.place) and os.path.isabs(name) and self._in_clips(name) and \
                filekey.clip_place(name) == key.place
            key = dataclasses.replace(key, place=self.recorder.place)      # by this name the uploads know it
        if not meant:
            return
        self._yt_enqueue("clip", f"{obsrec.CLIPS_DIR}/{os.path.basename(name)}", label, role, killer, t, seconds,
                         source=source, mix=mix, key=key or filekey.FileKey("", "", filekey.NOT_SEEN), edited=edited, at=at)

    def _in_clips(self, path: str) -> bool:
        """``path`` lies in the Clips folder of the recordings folder of now."""
        folder = self.recorder.folder()
        return bool(folder) and (os.path.normcase(os.path.abspath(os.path.dirname(path)))
                                 == os.path.normcase(os.path.abspath(obsrec.clips_dir(folder))))

    def _yt_ident(self, rel: str, folder: str | None = None) -> str:
        """1.57.174: which file is queued (ytupload.identity); "" when it cannot be looked at now. ``folder``: the
        recordings folder, if it was looked for already ("" = not there)."""
        folder = self.recorder.folder() if folder is None else folder
        path = obsrec.rel_path(folder, rel) if folder else None
        try:
            return ytupload.identity(os.stat(path)) if path else ""
        except OSError:
            return ""

    def _yt_where(self, at: str) -> tuple:
        """FSC-0132: (folder,) for the two below, () = the normal one. Another one only through _yt_look: its drive may sleep."""
        return (self.recorder.folder_of(at, fresh=True) or "",) if at else ()

    def _yt_look(self, rel: str, at: str, then, readable: bool = False):
        """``then(which file it is now)`` – for the normal folder at once, for another one when its drive is awake (Recorder.ask_there)."""
        def look():
            return (not readable or self._yt_readable(rel, *self._yt_where(at))) and self._yt_ident(rel, *self._yt_where(at))
        if at:
            self.recorder.ask_there(at, look, then)
        else:
            then(look())

    def _yt_readable(self, rel: str, folder: str | None = None) -> bool:
        """FSC-0073: the file can be opened and read, not only looked at."""
        folder = self.recorder.folder() if folder is None else folder
        path = obsrec.rel_path(folder, rel) if folder else None
        if not path:
            return False
        try:
            with ytupload.open_source(folder, path) as fh:
                return bool(fh.read(1))
        except OSError:
            return False

    @staticmethod
    def _yt_video(rel: str) -> bool:
        """A file YouTube takes – not a GIF of the clip editor (1.12): its upload button stays grey."""
        return os.path.splitext(rel)[1].lower() in ytupload.VIDEO_EXTS

    def _yt_ready(self) -> bool:
        yt = getattr(self, "youtube", None)
        return yt is not None and yt.linked

    def _yt_mark(self, rel: str, video_id: str, at: str = "") -> str:
        """What the tables show in their YouTube column. FSC-0057: waiting goes before the video of an earlier upload."""
        if video_id and not self._yt_waits(rel, at):
            return "✓"
        return "…" if self._yt_key(rel, at) in self._yt_queued else ""

    def _yt_linking(self, rel: str, at: str = "") -> bool:
        """FSC-0071: the file's video is up and the index does not have its link yet: no other upload of it until then."""
        return self.youtube.linking(rel.replace(os.sep, "/"), at or self.recorder.place)

    def _yt_waits(self, rel: str, at: str = "") -> bool:
        """The file is still to be sent (not: its video is up and only the playlist is missing)."""
        return self._yt_key(rel, at) in self._yt_queued - self._yt_up

    def _yt_why(self, rel: str, video_id: str, at: str = "") -> str:
        """FSC-0111: why „YouTube“ of the player cannot be pressed."""
        if not self._yt_ready():
            return _("Auf YouTube hochladen: zuerst in den Einstellungen unter Verbindungen mit YouTube verbinden.")
        if self._yt_linking(rel, at) or (self._yt_key(rel, at) in self._yt_queued and not self._yt_waits(rel, at)):
            return _("Das Video ist auf YouTube, sein Link kommt gleich.")
        if self._yt_waits(rel, at):
            return _("Wartet schon auf das Hochladen zu YouTube.")
        return _("Schon auf YouTube. Link und erneutes Hochladen stehen unter „…“.") if video_id else ""

    def _yt_menu(self, rel: str, video_id: str, uploadable: bool, again: bool, at: str = "") -> list:
        """The YouTube entries of a clip's or a recording's right-click menu. ``uploadable``/``again``: a first upload,
        one more of a file that has a video, can be asked for now. FSC-0057: a video deleted on YouTube is never noticed
        (nothing is asked there), so the second upload is offered beside the links – here only, not on the button."""
        items = []
        if video_id:                                                               # 1.10
            items += [("yt_link", _("YouTube-Link kopieren"), True), ("yt_open", _("Auf YouTube öffnen"), True)]
        if self._yt_waits(rel, at) or (self._yt_key(rel, at) in self._yt_queued and not video_id):       # 1.57.190
            items += [("yt_cancel", _("Aus der YouTube-Warteschlange nehmen"), True)]
        elif video_id:
            items += [("yt_again", _("Erneut auf YouTube hochladen …"), again)]
        else:
            items += [("youtube", _("Auf YouTube hochladen"), uploadable)]
        return items + [None]

    def _yt_ask_again(self, rel: str, go, covered="", at=""):
        """FSC-0057: before a file that has a video goes up once more. The video there stays as it is. FSC-0071: the yes is
        for the file that lay there when it was asked: ``go(ident)`` queues that one. ``covered``: _yt_round_text, in the same
        question."""
        def ask(asked):
            if not asked:
                self._yt_not_queued(rel, self._yt_unread())
                return

            def answer(now):
                if now == asked:
                    go(asked)
                else:
                    self._yt_not_queued(rel, _("die Datei ist inzwischen eine andere") if now else self._yt_unread())
            self._ask(_("Erneut auf YouTube hochladen"),
                      _("{file} noch einmal hochladen?\n\nDas alte Video bleibt auf YouTube, falls es noch da ist. "
                        "Der Upload zählt zum Tageslimit. Ist er fertig, führt der Link hier zum neuen Video.",
                        file=os.path.basename(rel)) + (covered and "\n\n" + covered), lambda: self._yt_look(rel, at, answer, True),
                      ok_text=_("Verdeckt hochladen") if covered else _("Hochladen"))
        self._yt_look(rel, at, ask, True)

    def _yt_round_text(self, seconds: float, size: int) -> str:
        """FSC-0126 (user): what is said before a whole round goes up while names are hidden: how long that takes, how large it
        gets, and what stays readable. "" = they are not."""
        values = self._yt_hidden()
        if not uploadcover.wanted(values):
            return ""
        minutes, gigabytes = uploadcover.estimate(values, seconds, size, encoders.known(obsrec.ffmpeg_exe()))

        def span(pair, text=str):
            a, b = map(text, pair)
            return a if a == b else _("{a} bis {b}", a=a, b=b)
        return _("„Namen zensieren“ ist an. Vor dem Hochladen rechnet Fog Scout eine Kopie, in der die Survivor-Liste, der Name "
                 "oben in der Mitte und deine Kästen verdeckt sind.\n\nDas dauert ungefähr {minutes} Minuten, nur solange DBD "
                 "geschlossen ist. Die Kopie wird ungefähr {size} GB gross und nach dem Upload gelöscht.\n\nNamen auf dem "
                 "Ergebnisbildschirm und in der Lobby bleiben lesbar. Schneide sie vorher weg, wenn sie nicht zu sehen sein sollen.",
                 minutes=span(minutes), size=span(gigabytes, lambda g: str(max(1, math.ceil(g)))))

    def _yt_ask_round(self, rel: str, text: str, go, at: str = ""):
        """… asked for the first upload. „Abbrechen“ is the only other way: from here nothing goes up uncovered. The yes is for
        the file that lay there then."""
        def ask(asked):
            def answer(now):
                if now and now == asked:
                    go()
                else:
                    self._yt_not_queued(rel, _("die Datei ist inzwischen eine andere") if now and asked else self._yt_unread())
            self._ask(_("Runde auf YouTube hochladen"), text, lambda: self._yt_look(rel, at, answer), ok_text=_("Verdeckt hochladen"))
        self._yt_look(rel, at, ask)

    def _yt_copy_link(self, video_id: str):
        self.root.clipboard_set(ytupload.video_url(video_id))
        self._log(_("YouTube-Link kopiert."), "System")      # CR-013: never the video's link in the log (1.38.57)

    def _yt_open_link(self, video_id: str):
        launch.open_url(ytupload.video_url(video_id))
