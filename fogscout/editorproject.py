"""1.18.1 (Implementierungsplan Fassung 6): the editor's side of project saving – mixed into qt_editor.EditorWindow.

* loading in a thread: the recording's identity (size, quick fingerprint, duration; the full SHA-256 from the hasher
  and its cache), the catalog of project files, ``project.resolve`` → load / ask / start new (2.5);
* a slot in ``projectsave.registry()`` per project (claim on open, release on close; a reopened window starts from
  the slot's newest state);
* autosave: ``_changed`` restarts a 1.5 s timer (at most 10 s while changes keep coming), never during a drag; a
  5 s safety net; the view (playhead, visible span) on focus loss, close, Strg+S and quit;
* ``NoticeBar`` – every question in one bar under the top bar, the first button the safe choice, never modal;
* the status beside the project name from ``projectsave.status_of``.

Nothing here writes a file itself – projectsave does, through fsops."""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from types import SimpleNamespace

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QPushButton

from . import editorparts, clipedit, filehash, keptboxes, project, projectsave, sequence
from .qt_common import Menu
from .editormontage import QUESTIONS
from .projectsave import source_meta
from .diagnose import Told, home_masked
from .i18n import _

log = logging.getLogger("fogscout")
# 1.57.70 (deep review STAB-06): what a project file the parsers cannot take may raise while it is shown
PROJECT_ERRORS = (TypeError, ValueError, ArithmeticError, AttributeError, KeyError, IndexError, RecursionError)

SAVE_DELAY_MS = 1500
SAVE_MAX_MS = 10000
SAFETY_MS = 5000
STATUS_MS = 400


class NoticeBar(QFrame):
    """One question at a time under the top bar: text and up to three buttons (the first is the safe choice), or a
    button with a menu. ``show_notice(key, text, buttons)`` – buttons = [(id, label) | (id, label, info text) |
    (id, label, [(sub_id, sub_label)])];
    ``on_choice(key, id)``; ``choose(id)`` for tests. Esc never answers it."""

    def __init__(self, on_choice):
        super().__init__()
        self.setObjectName("noticebar")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.on_choice = on_choice
        self.on_show = None              # told when a question comes up
        self.key = None
        self.last = None                 # the last show_notice, to say it again after a question took its place
        self.buttons = {}
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 6, 12, 6)
        lay.setSpacing(8)
        self.text = QLabel("")
        self.text.setWordWrap(True)
        self.text.setTextFormat(Qt.PlainText)
        lay.addWidget(self.text, 1)
        self._row = lay
        self.setVisible(False)

    def show_notice(self, key: str, text: str, buttons):
        for b in self.buttons.values():
            b.setParent(None)
            b.deleteLater()
        self.buttons = {}
        self.key, self.last = key, (key, text, buttons)
        self.text.setText(text)
        for i, spec in enumerate(buttons):
            ident, label = spec[0], spec[1]
            btn = QPushButton(label)
            btn.setFocusPolicy(Qt.NoFocus)
            if i == 0:
                btn.setObjectName("primary")
            if len(spec) > 2 and isinstance(spec[2], str):
                btn.setToolTip(spec[2])
            if len(spec) > 2 and not isinstance(spec[2], str):
                menu = Menu(btn)
                for sub, sub_label in spec[2]:
                    menu.addAction(sub_label).triggered.connect(lambda _c=False, s=sub: self.choose(s))
                btn.setMenu(menu)
            else:
                btn.clicked.connect(lambda _c=False, i_=ident: self.choose(i_))
            self._row.addWidget(btn)
            self.buttons[ident] = btn
        self.setVisible(True)
        if self.on_show is not None:
            self.on_show()

    def clear(self, key: str | None = None):
        if key is None or key == self.key:
            self.key = None
            self.setVisible(False)

    def choose(self, ident):
        key = self.key
        self.clear()
        self.on_choice(key, ident)


def _when(ts) -> str:
    try:
        return time.strftime("%d.%m. %H:%M", time.localtime(float(ts)))
    except (TypeError, ValueError, OverflowError, OSError):
        return "?"


def _mtime(path) -> float:
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


class ProjectMixin:
    """Mixed into EditorWindow (``self.path``, ``self.info``, ``self.clips_dir``, ``self.bridge``, ``self.preview``,
    ``self.timeline``, ``self.history``, ``_state``/``_apply``/``_project_extra``/``_apply_project_extra``)."""

    # ---- set-up
    def _project_init(self, registry=None, autosave: bool = True, round_t=None):
        self._reg = registry if registry is not None else projectsave.registry()
        self._token = object()
        self._slot = None
        self._pstate = "loading"          # loading / verify / bound / unbound
        self._rec = None
        self._entries = []
        self._known_before = []           # the recording's slots before the folder was looked through
        self._shown = None                # the project data shown last
        self._autosave = bool(autosave)
        self._round_t = round_t
        self._pdirty = False
        self._ploading = False
        self._save_after_gesture = False
        self._last_submitted = None
        self._last_view = None
        self._last_view_event = False
        self._last_meta = None
        self._saved_at = None
        self._seen_written = 0
        self._hash_progress = None
        self._unverified = False
        self._local_kept = None           # (slot, content hash, seq) last handed to the local copies (Autosave off)
        self._pending_take_over = None
        self._sound_there = None          # FSC-0080: the sound of the preview it goes on from (_take_sound)
        self._boxes_there = [], False, None                    # … and the boxes made there (_take_boxes)
        self._boxes_early = [], False     # … by an earlier hand-over: a project that is loaded later gets them too
        self._boxes_gone = []             # places of boxes that were removed in this window (_apply_data)
        self._open_choice = None          # it is open which of several projects this is (_which): what was handed over is not saved
        self._broken_slot = None          # the closed window's slot that is shown where the look for a project failed
        self._boxes_had = None            # what waited for a project and is here already
        self._manual_seq = None
        self._migrated_from = None
        self._closing_asked = False
        self._notice_done = None          # (slot, its status) that „Nichts tun“ was the answer to: the status line says it alone
        self._project_loaded = False
        self._boxes_unchecked = ""        # FSC-0039: the loaded project's boxes are to be looked at – until „Verstanden“
        self._rescue_offer = None         # a rescue copy the user is asked about …
        self._rescue_chosen = None        # … and the one to take
        self._check_open = None           # FSC-0045: that answer is not in the file yet: the save it went with, 0 = none

    def _project_widgets(self, topbar_layout, index):
        """The status label beside the name (inserted at ``index`` of the top bar) and the notice bar."""
        self.save_status = editorparts.ShortLine()
        self.save_status.setObjectName("savestatus")
        self.save_status.setProperty("class", "dim")
        topbar_layout.insertWidget(index, self.save_status)
        self.notice = NoticeBar(self._notice_choice)
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(SAVE_DELAY_MS)
        self._save_timer.timeout.connect(self._save_due)
        self._max_timer = QTimer(self)
        self._max_timer.setSingleShot(True)
        self._max_timer.setInterval(SAVE_MAX_MS)
        self._max_timer.timeout.connect(self._save_due)
        self._safety = QTimer(self)
        self._safety.setInterval(SAFETY_MS)
        self._safety.timeout.connect(self._safety_net)
        self._status_timer = QTimer(self)
        self._status_timer.setInterval(STATUS_MS)
        self._status_timer.timeout.connect(self._status_tick)
        self.bridge.project.connect(self._project_found)
        self.bridge.hash.connect(self._hash_event)
        self.name_edit.textEdited.connect(lambda _t: self._changed())

    # ---- identity and loading (2.5)
    def _project_folder(self) -> str:
        return os.path.join(self.clips_dir, project.PROJECT_DIR)

    def _src_key(self) -> str:
        return "src:" + os.path.normcase(os.path.abspath(self.path))

    def _project_begin(self):
        """Called by ``_ready`` once the recording is known: the lookup runs in a thread, the result comes back
        through the bridge (``project``); the full hash through ``hash``."""
        path, folder, duration, t, b = self.path, self._project_folder(), float(self.info.duration or 0), \
            self._round_t, self.bridge
        cache = filehash.hasher().cache

        def lookup():
            rec = {"file": os.path.basename(path), "duration": round(duration, 2), "t": t, "sha256": None,
                   "size": 0, "qfp": None}
            try:
                st = os.stat(path)
                rec["size"] = st.st_size
                rec["qfp"] = filehash.qfp(path)
                rec["sha256"] = cache.get(st)
            except OSError:
                pass
            try:
                self._known_before = self._reg.projects()         # which are of this recording is seen later (_unseen)
                entries = project.scan(folder)
            except Exception:                                    # FSC-0080: the window waits for this – it goes on without
                log.exception("Projektsuche")
                entries = None
            b.project.emit(rec, entries)
        threading.Thread(target=lookup, name="project-lookup", daemon=True).start()
        self._status_timer.start()
        self._safety.start()
        self._status_tick()

    def _request_hash(self):
        b = self.bridge
        done = lambda r: b.hash.emit(r)                              # noqa: E731
        self._hash_asked = (self.path, done)
        filehash.hasher().request(self.path, done,
                                  on_progress=lambda d, total: b.hash.emit({"kind": "progress", "done": d,
                                                                             "total": total}))

    def _project_found(self, rec, entries):
        if self._closed:
            return
        self._rec, self._entries = rec, entries or []
        if not rec.get("sha256"):
            self._request_hash()
        if entries is None:
            self._not_readable()
        else:
            self._resolve_now()

    def _not_readable(self, instead: bool = False):
        self._start_new(quiet=True, instead=instead)
        self._say_broken()

    def _say_broken(self):
        self._broken_slot = self._slot if self._slot is not None and self._slot.pid else None
        self.notice.show_notice("broken", _("Die Projektdatei ist unlesbar und wurde nicht geladen."),
                                [("ignore", _("Neu beginnen"))])

    def _hash_event(self, result):
        if self._closed or self._rec is None:
            return
        kind = result.get("kind")
        if kind == "progress":
            total = max(1, int(result.get("total") or 1))
            self._hash_progress = int(100 * int(result.get("done") or 0) / total)
            return
        self._hash_progress = None
        if kind == "done":
            self._rec["sha256"] = result.get("sha256")
            if self._slot is not None and result.get("sha256"):
                with self._reg.lock:                              # the slot is found by the recording's hash too
                    self._slot.keys.add(result["sha256"])
                if self._slot.pid and self._autosave:             # a file written before the hash was known gets it
                    self._submit(view_event=False, force=True)
            if self._pstate == "verify":
                self._resolve_now()
        elif kind == "placeholder" and self._pstate == "verify":
            self.notice.show_notice("verify", _("Die Aufnahme liegt nur in der Cloud – die Prüfung würde sie ganz "
                                                "herunterladen."),
                                    [("new", _("Neu beginnen")), ("load_unverified", _("Ohne Prüfung laden")),
                                     ("hash_anyway", _("Prüfen"))])
        elif kind in ("error", "changed") and self._pstate == "verify":
            self.notice.show_notice("verify", _("Die Aufnahme konnte nicht geprüft werden."),
                                    [("new", _("Neu beginnen")), ("load_unverified", _("Ohne Prüfung laden")),
                                     ("rehash", _("Erneut prüfen"))])

    def _resolve_now(self):
        res = project.resolve(self._rec, self._entries)
        if res.kind in ("auto", "ambiguous_id", "ambiguous_recording"):
            unseen = self._unseen(res)
            if unseen:                                            # not the only one of this recording, or not all of them
                res = project.Resolution("ambiguous_recording", res.entries + unseen)
        self._resolution = res
        kind, entries = res.kind, res.entries
        if kind == "auto":
            self._load_entry(entries[0], manual=False)
        elif kind == "none":
            self._start_new()
        elif kind == "verify":
            self._pstate = "verify"
            self._lock_editing(True)
            self.notice.show_notice("verify", _("Gespeichertes Projekt gefunden – die Aufnahme wird geprüft."),
                                    [("new", _("Neu beginnen")), ("load_unverified", _("Ohne Prüfung laden"))])
        elif kind == "mismatch":
            self._start_new(quiet=True)
            self.notice.show_notice("mismatch", _("Die Aufnahme passt nicht zum gespeicherten Projekt (ihr Inhalt "
                                                  "ist anders). Es wurde nicht geladen."),
                                    [("ignore", _("Neu beginnen")), ("load_unverified", _("Trotzdem laden"))])
        elif kind == "unverified":
            self._start_new(quiet=True)
            self.notice.show_notice("unverified", _("Zu dieser Aufnahme gibt es ein Projekt, das nie vollständig "
                                                    "geprüft wurde. Anfang, Ende und Grösse stimmen; ob es die "
                                                    "ganze Aufnahme ist, kann Fog Scout nicht bestätigen."),
                                    [("ignore", _("Nicht laden")), ("load_unverified", _("Trotzdem laden"))])
        elif kind == "legacy":
            self._start_new(quiet=True)
            self.notice.show_notice("legacy", _("Projekt aus Fog Scout 1.17 oder älter gefunden (gleicher Name, "
                                                "gleiche Grösse)."),
                                    [("ignore", _("Ignorieren")), ("load_legacy", _("Laden"))])
        elif kind == "changed":
            self._start_new(quiet=True)
            self.notice.show_notice("changed", _("Es gibt ein Projekt zu einer gleichnamigen, aber veränderten "
                                                 "Aufnahme."),
                                    [("ignore", _("Ignorieren")), ("load_unverified", _("Trotzdem laden"))])
        elif kind in ("ambiguous_id", "ambiguous_recording"):
            self._start_new(quiet=True, choice=True)
            self._which(entries)
        self._offer_local()
        self._offer_interrupted()
        self._status_tick()

    def _which(self, entries):
        """The user is asked which of ``entries`` it is. Until then nothing is saved of what the preview handed over – it is
        shown, and still there for the project they choose (_choice_over: none of them)."""
        self._open_choice = self._open_choice or {"states": set(), "range": None}
        self._open_choice["asked"] = True
        menu = [(f"pick:{i}", f"{e.name} · {_when(e.saved)}") for i, e in enumerate(entries)]
        self.notice.show_notice("ambiguous", _("{n} Projektdateien passen zu dieser Aufnahme – keine wurde "
                                               "geöffnet.", n=len(entries)),
                                [("ignore", _("Keine öffnen")), ("pick", _("Eine wählen …"), menu)])

    def _unseen(self, res) -> list:
        """Projects of this recording that closed windows left and that are not in ``res``: the look through the folder missed
        them (a write puts the file aside for a moment), or their file is from before the recording's hash was known."""
        seen, out, sha = {e.id for e in self._entries}, [], (self._rec or {}).get("sha256")
        for s in self._known_before:
            job = s.latest
            if s.owner is not None or job is None or s.pid in {e.id for e in res.entries}:
                continue
            of = job.source.get("sha256")
            if (of == sha if of and sha else s.pid not in seen and {self._src_key(), sha} & (s.keys | s.left)) \
                    and (self._reg.newer(s) is not None or os.path.isfile(s.path)):
                data = project.to_dict2(job.content, s.pid, job.source, {"seq": job.seq}, job.view, job.checked)
                out.append(project.Entry(s.path, data, "", SimpleNamespace(st_size=0, st_mtime_ns=0)))
        return out

    def _edit_locked(self) -> bool:
        """While the recording is checked against a saved project, nothing may be edited (it would be replaced). The
        lookup before ("loading") takes milliseconds under the loading screen and locks nothing."""
        return self._pstate == "verify"

    def _project_awaited(self) -> bool:
        """FSC-0080: the clip is not known yet – its project is looked for or checked: no export, no still."""
        return self._pstate in ("loading", "verify")

    def _export_ready(self) -> bool:
        if self._project_awaited():
            self.status.setText(_("Erst wenn das Projekt geladen ist."))
            return False
        return True

    def save(self, *, purpose=None):
        if self._export_ready():
            super().save(purpose=purpose)

    def save_still(self, t, part=None):
        if self._export_ready():
            super().save_still(t, part)

    def _lock_editing(self, on: bool):
        for w in (self.tl_panel, self.inspector, self.name_edit):
            w.setEnabled(not on)
        self.project_btn.setEnabled(not on)
        self._inspector_refresh()

    def _read_entry(self, entry):
        try:
            with open(entry.path, "rb") as fh:
                raw = fh.read()
            return raw, json.loads(raw.decode("utf-8"))
        except (OSError, ValueError, UnicodeDecodeError, RecursionError):
            return None, None

    def _apply_data(self, data) -> dict | None:
        """Show project ``data`` (format 1 or 2, field by field – project.validate); its view, or None.
        1.57.70 (deep review STAB-06, reproduced): a number the parsers could not take (NaN, 10**400, a list) raised
        here – the editor stayed at "Projekt wird gesucht …", saved nothing and let the window close without a word.
        Now such a file is broken: None, ``_apply_failed`` set, the caller says so and keeps the file."""
        self._apply_failed = False
        try:
            got = project.validate(data, float(self.info.duration or 0), self.parts or [], durations=self._durations())
        except PROJECT_ERRORS as e:
            log.info("Projektdatei nicht anwendbar (%s)", type(e).__name__)
            self._apply_failed = True
            return None
        if got is None:
            return None
        state, extra, view, notes = got
        self._ploading, before = True, (self._state(), self._project_extra())
        try:
            self._apply_project_extra(extra)
            if state.crop_key == "content" and self.crop_box.findData("content") < 0:
                from .qt_clip import CONTENT_LABEL
                self.crop_box.insertItem(1, _(CONTENT_LABEL), "content")
            self.timeline.select(None)                            # FSC-0080: other clips
            self._apply(state)
            self.preview.last_time = []                           # FSC-0080: the boxes are the project's now
            self._keep.shows([])
            self._crop_chosen = True                              # a project's crop (or none) is the user's choice
            self.history = sequence.History(self._state())
            self._refresh_undo()
        except Exception:                                         # FSC-0080: as a file that cannot be read, and nothing half done
            log.exception("Projektdatei nicht anwendbar")
            self._apply_failed = True
            self._apply_project_extra(before[1])
            self._apply(before[0])
            return None
        finally:
            self._ploading = False
        if "parts" in notes:
            self.status.setText(_("Die Clips des Projekts waren unlesbar – der Standardclip wird gezeigt."))
        self._project_loaded, self._shown = True, data
        there, on, taken = self._boxes_there                      # one that was removed here does not come again with it
        there, on, self._boxes_early = self._boxes_early[0] + there, on or self._boxes_early[1], ([], False)
        self._boxes_there = [b for b in there if keptboxes.place(b) not in self._boxes_gone], on, taken
        self._boxes_unchecked, self._check_open = project.boxes_unchecked(data, state), None
        return view or {}

    def _same_project(self, entry, now, data) -> bool:
        """``now`` = what the file of ``entry`` holds since: still that project, of the same recording – and it says so as
        fully as when it was looked at (no hash: known from a closed window only)."""
        rec = self._rec or {}
        return now.ok and now.id == entry.id and all(
            now.source.get(k) == entry.source[k] if entry.source.get(k) and (entry.hash or now.source.get(k))
            else not now.source.get(k) or not rec.get(k) or now.source[k] == rec[k] for k in ("sha256", "qfp", "size"))

    @staticmethod
    def _other_file(slot, entry) -> bool:
        """``slot`` saves into another file of this id, which is there – or put aside by its write just now. Else ``entry`` is
        that file under a new name, and what the slot holds is its newest state."""
        if os.path.normcase(os.path.abspath(slot.path)) == os.path.normcase(os.path.abspath(entry.path)):
            return False
        with slot.cv:
            writes = slot.status != "missing" and slot.base_hash != entry.hash \
                and (slot.in_flight is not None or slot.pending is not None or slot.pending_tmp is not None)
        return writes or os.path.isfile(slot.path)

    def _load_entry(self, entry, manual: bool):
        raw, data = self._read_entry(entry)
        slots = [s for s in self._reg.known([entry.id]) if s.owner is None]
        copy = any(self._other_file(s, entry) for s in slots)
        if data is None and not copy and any(self._reg.newer(s) for s in slots):
            self._lock_editing(False)                             # put aside by the write that is running: from memory
            self.notice.clear()
            if self._bind(entry.id, entry.path, base=None) is not False:
                if self._pending_take_over is not None:
                    self._offer_take_over()
                self._take_sound()
                return
        if data is None:
            raw, data = self._read_entry(entry)                   # … which ended since: it is in the file
        if data is None:
            self._not_readable(instead=copy or not slots)
            return
        if projectsave.sha(raw) != entry.hash:                   # written since the folder was looked through
            now = project.Entry(entry.path, data, projectsave.sha(raw),
                                SimpleNamespace(st_size=len(raw), st_mtime_ns=entry.mtime_ns))
            if not self._same_project(entry, now, data):
                self._start_new(quiet=True)
                self.notice.show_notice("replaced", _("⚠ Projekt ausserhalb geändert"), [("ignore", _("Neu beginnen"))])
                return
            entry = now
        view = self._apply_data(data)
        if view is None:
            failed = self._apply_failed                           # (a closed window's state may be shown now)
            self._start_new(quiet=True, instead=copy or not slots)
            if failed:                                            # 1.57.70 (STAB-06): say it, as for an unreadable file
                self._say_broken()
            return
        newer = None
        self._lock_editing(False)
        self.notice.clear()
        self._saved_at = entry.saved or None
        content = project.content_dict(self._state(), self._project_extra())
        newer_version = int(data.get("version") or 1) > project.CURRENT
        if copy:                                                  # the other file of this id is still being saved: a project of its own
            self._unverified = True
            self._bind(None, "", base={"baseline_hash": project.content_hash(content)}, instead=True)
        elif entry.version >= project.VERSION2 and entry.id:
            base = {"base_hash": entry.hash, "content_hash": project.content_hash(content), "view": data.get("view"),
                    "baseline_hash": project.content_hash(content), "meta": projectsave.source_meta(entry.source),
                    "seq": (entry.rev or {}).get("seq")}                                  # CR-002
            newer = self._bind(entry.id, entry.path, base=base)
            if manual and self._slot is not None:
                self._reg.submit_fifo(self._slot, "vor-zuordnung", raw)
                self._unverified = True
                self._pdirty = True
        else:                                                    # format 1, carried on as a new format-2 project
            self._migrated_from = entry.name
            self._unverified = True
            self._bind(None, "", base={"baseline_hash": None}, instead=True)
            self._pdirty = True
        if newer_version and self._slot is not None:
            self._slot.status = "readonly"
        self._restore_view(newer or view)
        self.status.setText(_("Projekt geladen: {name}", name=self.name_edit.text() or entry.name))
        self._take_rescued()
        if self._pending_take_over is not None:
            self._offer_take_over()
        self._take_sound()
        if self._pdirty:
            self._changed()

    def _start_new(self, quiet: bool = False, instead: bool = True, choice: bool = False):
        """No project (yet): the state at opening is the baseline – a file is made only for a real change. ``instead``: of
        the one that was found, if any; False = that one could not be read, a closed window's state may still be there.
        ``choice``: the user is asked next which one it is (_which)."""
        self._lock_editing(False)
        self._boxes_unchecked, self._check_open = "", None
        if not quiet:
            self.notice.clear()
        content = project.content_dict(self._state(), self._project_extra())
        found = getattr(getattr(self, "_resolution", None), "kind", "none") != "none"
        shown = self._shown
        self._bind(None, "", base={"baseline_hash": project.content_hash(content)}, instead=instead and found)
        self._open_choice = {"states": {project.content_hash(content)}, "range": None} if choice else None
        self._take_sound(new=self._shown is shown)                # else a closed window's state is there
        self._choice_shows()
        if self._pending_take_over is not None:
            self._take_range(*self._pending_take_over)
        self._choice_shows()

    def _choice_shows(self):
        """What is shown now came from the preview, not from the user's work here."""
        if self._open_choice is not None:
            self._open_choice["states"].add(project.content_hash(project.content_dict(self._state(), self._project_extra())))

    def _choice_over(self):
        """None of them (or something else is asked now): what was handed over counts for a new project, from now on."""
        choice, self._open_choice = self._open_choice, None
        self._handed_over()
        if self._pending_take_over is not None:
            if self._pending_take_over == choice["range"]:        # shown already
                self._pending_take_over = None
            else:
                self._take_range(*self._pending_take_over)
        slot, content = self._slot, project.content_dict(self._state(), self._project_extra())
        if slot is not None and (slot.pid or project.content_hash(content) != slot.baseline_hash):
            self._changed()

    def _handed_over(self):
        """A project has the boxes and the sound of the preview now – a window that closes before leaves them to the next one."""
        if self._pstate != "bound" or self._open_choice is not None:
            return
        self._reg.boxes_waiting.pop(self._src_key(), None)
        if self._sound_there is not None and self._sound_there[3] is not None:
            self._sound_there[3]()
            self._sound_there = *self._sound_there[:3], None

    def _unbind(self):
        """Give up the current slot: released, and no longer found by this recording (a project loaded or started
        instead gets a slot of its own)."""
        slot, self._slot = self._slot, None
        self._rescue_offer = None                                 # that project's
        self.notice.clear("rescue")
        if slot is None:
            return
        with self._reg.lock:
            self._reg.part(slot, [self._src_key(), (self._rec or {}).get("sha256")])
        self._reg.release(slot, self._token)

    def _durations(self):
        """1.22: the length of each montage recording (project.validate) – None for a single recording."""
        return None

    def _bind_keys(self, pid) -> list:
        return [pid, self._src_key(), (self._rec or {}).get("sha256")]

    def _new_file_name(self, pid) -> str:
        return project.file_name2(self.path, pid)

    def _local_source_path(self) -> str:
        """What names this window's local copies before it has a project id (the recording; a montage: its own)."""
        return self.path

    def _bind(self, pid, path, base, instead=False) -> dict | None:
        """The slot of project ``pid`` (None = none yet; ``instead`` = and not the one a closed window had). A state newer
        than the one the window shows is shown – its view comes back. ``base`` None = only a slot that is there; else False."""
        self._unbind()
        self._forget_submitted()
        keys = self._bind_keys(pid)
        if pid or instead:
            self._reg.leave(keys)
        slot, memory = self._reg.claim(keys, self._token, path, pid, base=base, new=base is not None)
        if slot is None:
            return False
        base = base or {}
        if memory is False:                                       # another window holds this project
            self._slot = None
            self._pstate = "unbound"
            self.notice.show_notice("open_elsewhere", _("Dieses Projekt ist schon in einem anderen Fenster offen – "
                                                        "hier wird nichts gespeichert."), [("ok", _("Verstanden"))])
            return None
        self._slot = slot
        self._pstate = "bound"
        self._seen_written = slot.written_seq
        if memory is not None:                                    # a closing window's save is still running
            self._show_job(memory)
            return memory.view
        if slot.has_file and slot.base_hash != base.get("base_hash"):       # … or was finished after the file was read
            raw, data = self._read_entry(slot)
            writer = ((self._shown or {}).get("rev") or {}).get("writer")
            of = (slot.base_hash,) if writer in (None, "", self._reg.writer) else (slot.base_hash, base.get("base_hash"))
            if data is not None and projectsave.sha(raw) in of:   # another PC's stays shown: a save asks (conflict)
                view = self._apply_data(data)
                if view is not None:
                    self._restore_view(view)
                    return view
            held, read = slot.latest, projectsave._seq_of(base.get("seq"))
            if held is not None and held.content_hash == slot.disk_content_hash and held.seq > read \
                    and self._show_job(held):
                return held.view
            with slot.cv:                                         # what is shown is all a save may replace
                slot.base_hash, slot.disk_content_hash = base.get("base_hash"), base.get("content_hash")
                slot.next_seq = max(slot.next_seq, read + 1)
        return None

    def _show_job(self, job) -> bool:
        """Show a state the slot holds, with its view."""
        if self._apply_data(project.to_dict2(job.content, self._slot.pid or "", job.source, {}, job.view, job.checked)) is None:
            return False
        self._restore_view(job.view or {})
        return True

    def _forget_submitted(self):
        """1.57.173: what was handed over last counts for the project it went to only – bound to another one, or its
        file to be written anew, the same state is not "handed over already" (_submit)."""
        self._last_submitted = self._last_view = self._last_meta = None
        self._last_view_event = False

    def _restore_view(self, view):
        """F5: the saved playhead and visible span (seconds, so another window width shows the same stretch); a span
        that was "the whole sequence" stays automatic."""
        if not view:
            return
        try:
            span, offset, pos = float(view.get("span")), float(view.get("offset")), float(view.get("pos"))
        except (TypeError, ValueError):
            return
        from . import qt_timeline
        tl = self.timeline
        fit_span = max(1.0, tl.total() + qt_timeline.PAD_END_S)
        if span > 0 and abs(span - fit_span) > project.VIEW_SHARE * fit_span:
            tl.auto_fit = False
            tl.scale = min(qt_timeline.MAX_SCALE, max(qt_timeline.MIN_SCALE, tl._track_width() / span))
            tl.offset = max(0.0, offset)
            tl._clamp_offset()
            tl.viewed.emit()
            tl.update()
        self.goto(min(max(0.0, pos), tl.total()))

    def _view(self) -> dict:
        tl = self.timeline
        return {"pos": round(float(self.pos), 3), "span": round(tl._track_width() / max(tl.scale, 1e-6), 3),
                "offset": round(float(tl.offset), 3)}

    def _other_sources(self) -> bool:
        """A montage looks at the recordings of the state shown again (editormontage)."""
        return False

    def _take_rescued(self):
        """A rescue copy (4.3) newer than all the project's file and slot hold is taken over silently (it is the newer
        state of this project) – with every project loaded: the next save removes it. Only one that goes on from this very
        file: of a file changed elsewhere, or when the copy does not say, it is offered (_rescue_notice) and stays."""
        slot, chosen = self._slot, self._rescue_chosen
        self._rescue_offer = self._rescue_chosen = None
        if slot is None or not slot.pid:
            return
        have, newest, own, late = max(slot.written_seq, slot.latest_seq), None, set(), None
        for seq, art, path in projectsave.local_candidates(
                self._reg.local_folder(), projectsave.local_key(slot.pid, self._local_source_path())):
            if art != "rettung":
                continue
            if newest is not None and seq <= have and chosen is None:
                break
            data, base, at = projectsave.read_rescue(path)
            if data is None:
                if (path == chosen or chosen is None and newest is None and late is None and seq > have) and projectsave.locked(path):
                    late = path                                   # asked about: it can be read in a moment
                continue
            seq = projectsave._seq_of((data.get("rev") or {}).get("seq")) or seq       # the file's name may count further than its state
            if base is not None and base == slot.base_hash or chosen is not None and path <= chosen:
                own.add(path)
            if path == chosen or chosen is None and (newest is None or seq > newest[0]):
                newest = seq, path, data, base, at
        with slot.cv:
            slot.rescues.update(dict.fromkeys(own, slot.next_seq))        # gone with the next save, not with one under way
        self._rescue_offer = late
        if newest is None:
            return
        seq, path, data, base, at = newest
        later = at > float(self._saved_at or 0)                   # CR-002: an older one never rolls the file back
        if path != chosen:
            if path not in own:
                writer = ((self._shown or {}).get("rev") or {}).get("writer")
                if seq > have or later and writer not in (None, "", self._reg.writer):     # counted elsewhere: by time
                    self._rescue_offer = late or path
                    self._rescue_notice()
                return
            if seq <= have or not later:
                return
        view = self._apply_copy(data)
        if view is not None:
            self._restore_view(view)
            self.status.setText(_("Neuerer Stand aus der lokalen Rettungskopie geladen."))
            self._pdirty = True

    def _apply_copy(self, data):
        """_apply_data for a local copy. FSC-0068: „Verstanden“ is in it, but not in the project file: it goes with the next save."""
        asks = self._boxes_unchecked
        view = self._apply_data(data)
        if view is not None and asks and data.get("boxes_checked"):
            self._check_open = 0
        return view

    def _rescue_notice(self):
        """Asked when the bar has nothing else to say, and again after something else took its place – until it is
        answered."""
        if self._rescue_offer and self.notice.key is None:
            self.notice.show_notice("rescue", _("Ungespeicherte Änderungen von {when} gefunden.",
                                                when=_when(_mtime(self._rescue_offer))),
                                    [("ignore", _("Ignorieren")), ("restore_rescue", _("Wiederherstellen"))])

    def _offer_local(self):
        """Local copies (4.3/4.5) of a deleted project and unsaved states are offered (rescue copies: _take_rescued)."""
        folder = self._reg.local_folder()
        pid = self._slot.pid if self._slot is not None else None
        key = projectsave.local_key(pid, self._local_source_path())
        cands = projectsave.local_candidates(folder, key)
        if not pid and self._resolution.kind == "none":
            # 1.57.173: a first save that failed, or a project whose file is gone, left its copy under the project's
            # id – with no project file nothing knows that id any more: found by the recording it belongs to
            found = projectsave.local_of_recording(folder, self._rec or {}, self.path)
            if found is not None:
                cands = sorted(cands[:1] + [found], key=lambda c: _mtime(c[2]), reverse=True)
        if not cands:
            return
        seq, art, path = cands[0]
        if art == "fehlt" and pid and seq <= self._slot.written_seq:
            return                                                # the project was written again since then
        if art in ("fehlt", "wiederherstellung") or not pid:
            self._local_offer = path
            text = _("Ungespeicherte Änderungen von {when} gefunden.", when=_when(_mtime(path))) \
                if art != "fehlt" else _("Lokal gesicherter Stand eines fehlenden Projekts gefunden.")
            self.notice.show_notice("local", text, [("ignore", _("Ignorieren")), ("restore_local", _("Wiederherstellen"))])

    def _offer_interrupted(self):
        """1.57.193: no project for this recording, but a save of one was cut off (projectsave.interrupted: the old
        state in its backups, the new one only as our temp file) – offered in the bar, never taken by itself."""
        if self._resolution.kind != "none" or self.notice.key:
            return
        found = projectsave.interrupted(self._project_folder(), self._rec or {})
        if not found:
            return
        self._interrupted = found[0]
        self.notice.show_notice("interrupted", _("Ein Projektstand von {when} wurde beim Speichern unterbrochen und "
                                                 "nicht geöffnet. Der Stand davor liegt in den Sicherungen.",
                                                 when=_when(found[0][2].saved or _mtime(found[0][0]))),
                                [("ignore", _("Ignorieren")), ("restore_interrupted", _("Wiederherstellen"))])

    def _restore_interrupted(self):
        """Only on the user's choice: the cut-off state becomes the project file again (created exclusively –
        nothing there is replaced), the temp file a protected backup, then it is opened like any project."""
        tmp, main, _entry = getattr(self, "_interrupted", None) or (None, None, None)
        if not tmp:
            return
        try:
            projectsave.restore_copy(tmp, main)
        except FileExistsError:
            self.status.setText(_("Inzwischen liegt dort eine Projektdatei – nichts wiederhergestellt."))
            return
        except OSError as e:
            self.status.setText(_("Wiederherstellen fehlgeschlagen: {error}", error=home_masked(e)))
            return
        projectsave.adopt_leftovers(main, self._reg.key, self._reg.writer)
        entry = project.read_entry(main)
        if entry is not None:
            self._load_entry(entry, manual=False)

    # ---- the bar's answers
    def _notice_choice(self, key, ident):
        if ident in ("ignore", "ok", "keep", "nothing"):
            if key == "zoom_boxes":
                self._boxes_confirmed()
            elif key == "take_over":
                self._pending_take_over = None
                self.status.setText(_("Projekt geöffnet – der Bereich aus der Vorschau wurde nicht übernommen."))
            elif key == "rescue":
                self._rescue_offer = None
            elif key == "broken" and self._broken_slot is not None and self._broken_slot is self._slot:
                self._detach(_("Kein Projekt – Strg+S legt ein neues an."))
            elif key == "missing":
                self._detach(_("Kein Projekt – Strg+S legt ein neues an."))
            elif key == "ambiguous" and self._open_choice is not None:
                self._choice_over()
            elif key == "conflict" and self._slot is not None:
                self._notice_done = self._slot, self._slot.status
            return
        if ident == "new":
            self._lock_editing(False)
            self._start_new()
        elif ident == "load_unverified":
            entries = getattr(self._resolution, "entries", []) or []
            if entries:
                entries = entries + self._unseen(self._resolution)
            if len(entries) > 1:                                  # which one is not for the program to say
                if self._pstate == "verify":
                    self._start_new(quiet=True, choice=True)
                self._resolution = project.Resolution("ambiguous_recording", entries)
                self._which(entries)
            elif entries:
                self._load_entry(entries[0], manual=True)
        elif ident == "load_legacy":
            self._load_entry(self._resolution.entries[0], manual=True)
        elif ident.startswith("pick:"):
            i = int(ident.split(":")[1])
            entries = self._resolution.entries
            if 0 <= i < len(entries):
                self._open_choice = None
                self._load_entry(entries[i], manual=True)
        elif ident in ("hash_anyway", "rehash"):
            self._hash_progress = 0
            filehash.hasher().request(self.path, lambda r: self.bridge.hash.emit(r),
                                      on_progress=lambda d, t: self.bridge.hash.emit({"kind": "progress", "done": d,
                                                                                       "total": t}),
                                      allow_placeholder=(ident == "hash_anyway"))
        elif ident == "take":
            self._take_over_confirmed()
        elif ident == "restore_local":
            path = getattr(self, "_local_offer", None)
            try:
                with open(path, encoding="utf-8") as fh:
                    data = json.load(fh)
            except (OSError, ValueError, TypeError):
                return
            view = self._apply_copy(data)
            if view is not None:
                self._restore_view(view)
                self._take_sound()
                self._pdirty = True
                self._changed()
        elif ident == "restore_rescue":
            path = self._rescue_chosen = self._rescue_offer
            self._take_rescued()
            if self._other_sources():
                self._rescue_chosen = path                        # taken again with its recordings
            elif self._pdirty:
                self._take_sound()
                self._changed()
        elif ident == "restore_interrupted":
            self._restore_interrupted()
        elif ident == "restore_file" and self._slot is not None:
            slot = self._slot
            with slot.cv:
                slot.status, slot.reason, slot.base_hash = "saved", "", None
                slot.baseline_hash = None                         # written whatever the state is
            self._forget_submitted()
            self._submit(view_event=True, force=True, to_project=True)      # asked for: with Autosave off too
        elif ident == "as_new":
            self._detach(None)
            self._pdirty = True
            self._changed()
        elif ident == "close_anyway":
            self._closing_asked = True
            self.close()
        elif ident == "save_close":
            self._submit(view_event=True, force=True, to_project=True)
            self._closing_asked = True
            self.close()

    def _detach(self, message):
        """Leave the current project alone (deleted/foreign/ambiguous): the window goes on without one; the next
        save makes a new project with a new id (``message`` None: at once – the state is worth keeping)."""
        content = project.content_dict(self._state(), self._project_extra())
        self._bind(None, "", base={"baseline_hash": project.content_hash(content) if message else None}, instead=True)
        if message:
            self.status.setText(message)

    def _baseline_moved(self):
        """The window changed its state by itself (black borders found → their crop): no project file for that."""
        slot = self._slot
        if slot is not None and slot.pid is None and not self._pdirty and self._local_kept is None:     # nor a change so far
            slot.baseline_hash = project.content_hash(project.content_dict(self._state(), self._project_extra()))

    def _boxes_notice(self):
        """FSC-0039: what an older version showed in the wrong place is said when the bar has nothing else to say, and
        again after something else took its place – until „Verstanden“."""
        if self._boxes_unchecked and self.notice.key is None:
            text = _("Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. "
                     "Bitte prüfe jeden Kasten vor dem Export.")
            if self._boxes_unchecked == "shapes":                 # FSC-0045
                text = _("Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch "
                         "angezeigt. Bitte prüfe jede Zeichnung vor dem Export.")
            self.notice.show_notice("zoom_boxes", text, [("ok", _("Verstanden"))])

    def _boxes_confirmed(self):
        """„Verstanden“ goes into the project file, so it is asked once. Autosave off: only when nothing else would get into
        the file with it – otherwise it goes with the next Strg+S."""
        self._boxes_unchecked = ""
        slot = self._slot
        if slot is None or not slot.has_file or slot.status == "readonly":
            return
        self._check_open = 0
        content = project.content_dict(self._state(), self._project_extra())
        with slot.cv:                                    # never in the place of a save asked for: waiting, running, to be
            written = slot.written_seq >= slot.latest_seq                # tried again
        if self._autosave or (written and project.content_hash(content) == slot.disk_content_hash):
            self._submit(view_event=False, force=True, to_project=True)

    # ---- changes and saving (3.2/3.3)
    def _changed(self):
        if getattr(self, "_ploading", False) or getattr(self, "_applying", False) or self._closed:
            return
        self._pdirty = True
        if not hasattr(self, "_save_timer"):
            return
        self._save_timer.start()
        if not self._max_timer.isActive():
            self._max_timer.start()
        self._status_tick()

    def _gesture_active(self) -> bool:
        pv, tl = self.preview, self.timeline
        if pv.gesture_active() or tl.gesture_active():
            return True
        app = QApplication.instance()
        fw = app.focusWidget() if app is not None else None
        return hasattr(fw, "isSliderDown") and fw.isSliderDown()

    def _save_due(self):
        if self._gesture_active():
            self._save_after_gesture = True
            self._save_timer.start()
            return
        self._save_timer.stop()
        self._max_timer.stop()
        self._submit(view_event=False)

    def _safety_net(self):
        if self._pstate != "bound" or self._gesture_active():
            return
        content = project.content_dict(self._state(), self._project_extra())
        if project.content_hash(content) != self._last_submitted:
            self._submit(view_event=False)

    def _source(self) -> dict:
        rec = self._rec or {}
        src = {"sha256": rec.get("sha256"), "qfp": rec.get("qfp"), "size": rec.get("size"),
               "duration": rec.get("duration"), "file": os.path.basename(self.path), "t": rec.get("t"),
               "path": self.path}
        try:
            src["rel"] = os.path.relpath(self.path, os.path.dirname(self.clips_dir))
        except ValueError:
            src["rel"] = None
        if self._migrated_from:
            src["migrated_from"] = self._migrated_from
        if self._unverified:
            src["verified"] = "user"
            src["verified_at"] = time.time()
        return src

    def _submit(self, view_event: bool, force: bool = False, to_project: bool | None = None):
        """The window's state to its slot (Autosave on, or Strg+S) – or, Autosave off, as a local recovery state.
        „Verstanden“ (_boxes_confirmed) is written even when nothing else changed: with each save until it is in the file."""
        slot = self._slot
        if slot is None or self._pstate != "bound" or self._gesture_active() and not force:
            return
        content = project.content_dict(self._state(), self._project_extra())
        chash = project.content_hash(content)
        asked = to_project is True                                # by hand: written again, whatever was handed over
        if self._open_choice is not None and slot.pid is None and not asked and chash in self._open_choice["states"]:
            self._pdirty = False                                  # not a change of the user's
            return
        to_project = self._autosave if to_project is None else to_project
        if not to_project:
            # 1.57.173: one copy per state – the safety net (every 5 s) and each attempt to quit made another one of
            # the same state, and quitting waited for the newest copy for ever
            if chash == (slot.disk_content_hash if slot.has_file else slot.baseline_hash):
                self._local_kept = None                           # nothing changed (a new editor only looked at too)
            elif not self._kept_locally(slot, chash):
                # one counter with the project's own saving: an older local copy never answers for a newer state
                job = projectsave.Job(self._reg.next_seq(slot), content, self._view(), False, self._source(),
                                      checked=not self._boxes_unchecked)
                self._local_kept = (slot, chash, job.seq)
                self._reg.rescue(slot, job, "wiederherstellung")
            self._pdirty = False
            return
        if self._rescue_offer and not asked and slot.has_file and chash == slot.disk_content_hash:
            # 1.62.9: a rescue copy is on offer and nothing but the view or a hash changed – written, the file counted as
            # the newer one and the copy was never offered again. Once the question is answered, it is written
            self._pdirty = False
            return
        if slot.pid is None:
            if chash == slot.baseline_hash and not force:
                self._pdirty = False
                return
            pid = project.new_id()
            path = os.path.join(self._project_folder(), self._new_file_name(pid))
            self._reg.set_identity(slot, pid, path)
        view = self._view()
        if self._check_open and slot.written_seq >= self._check_open:
            self._check_open = None
        check_event = self._check_open is not None
        # handed over already: that save is tried again by itself – a new one each time kept quitting waiting for ever
        # – but by hand it is tried at once (FSC-0068), whatever the last one failed at
        due = check_event and (asked or self._check_open == 0) or asked and slot.written_seq < slot.latest_seq
        if not due and chash == self._last_submitted and not project.view_differs(view, self._last_view) \
                and source_meta(self._source()) == self._last_meta and (self._last_view_event or not view_event):
            self._pdirty = False                                  # handed over already (focus away twice, quit)
            return None
        seq = self._reg.submit(slot, self._token, content, view=view, view_event=view_event, source=self._source(),
                               checked=not self._boxes_unchecked, check_event=check_event)
        if check_event:
            self._check_open = seq or 0
        self._last_submitted, self._last_view, self._last_meta = chash, view, source_meta(self._source())
        self._last_view_event = bool(view_event)
        self._local_kept = None                                   # the project's own saving answers for it now
        self._pdirty = False
        self._save_after_gesture = False
        self._status_tick()
        return seq

    def _kept_locally(self, slot, chash) -> bool:
        """Autosave off: this state is in a local copy, or its copy is being written (a failed one is tried again)."""
        kept = self._local_kept
        return kept is not None and kept[0] is slot and kept[1] == chash \
            and (slot.rescued_seq >= kept[2] or self._reg.rescuing())

    def project_unsecured(self) -> bool:
        """Autosave off: the state handed over last did not reach its local copy (disk full, folder gone)."""
        kept = self._local_kept
        return kept is not None and kept[0] is self._slot and kept[0].rescued_seq < kept[2]

    def save_project(self):
        """Strg+S: the state now (Autosave off: this is the only way into the project file)."""
        if not self.info.ok or self._pstate != "bound":
            return
        self._notice_done = None                         # asked for by hand: the bar with „Als neues Projekt speichern“ comes again
        self._manual_seq = self._submit(view_event=True, force=True, to_project=True)
        if self._manual_seq:
            self.status.setText(_("Projekt wird gespeichert …"))
        elif self._slot is not None and self._slot.written_seq >= self._slot.latest_seq:
            self._save_through(self._slot)

    def _save_through(self, slot):
        """Strg+S is through: say where it went. FSC-0110: an untouched recording has no project file – then it says that."""
        if not slot.has_file:
            self.status.setText(_("Noch nichts geändert – das Projekt entsteht mit der ersten Änderung."))
            return
        self._saved_now()
        self.status.setText(_("Projekt gespeichert: {file}", file=os.path.basename(slot.path)))
        self.log(Told(_("Projekt gespeichert: {file}", file=slot.path), slot.path), "System")

    def project_flush(self):
        """Quit/close: the state now, with the view."""
        if self.playing:                                 # FSC-0068: the playhead would be another one with each round of saving
            self.toggle_play()
        if self._pstate == "bound" and self._slot is not None:
            self._submit(view_event=True, force=True)

    def set_autosave(self, on: bool):
        """The setting changed (App): on → a state not in the project yet is saved now."""
        self._autosave = bool(on)
        if self._autosave and self._pstate == "bound":
            self._changed()
        self._status_tick()

    # ---- status (3.9)
    def _status_tick(self):
        if not hasattr(self, "save_status"):
            return
        if self._open_choice is not None and self._open_choice.get("asked") and self.notice.key != "ambiguous":
            self._choice_over()                                   # another question took its place
        slot = self._slot
        if self._pstate == "loading":
            text = _("Projekt wird gesucht …")
        elif self._pstate == "verify":
            p = self._hash_progress
            text = _("Prüft Aufnahme … {p} %", p=p) if p is not None else _("Prüft Aufnahme …")
        elif slot is None:
            text = _("Kein Projekt")
        else:
            if slot.written_seq > self._seen_written:
                self._seen_written = slot.written_seq
                self._saved_at = time.time()
                self._library_flag()
            if self._manual_seq and slot.written_seq >= self._manual_seq and slot.status == "saved":
                self._manual_seq = None
                self._save_through(slot)
            elif self._manual_seq and slot.status not in ("saved",) and slot.rescued_seq >= self._manual_seq:
                self._manual_seq = None                           # Strg+S reached only the local copy
                self.status.setText(_("⚠ Nicht im Projekt gespeichert – lokal gesichert"))
            word = projectsave.status_of(slot, dirty=self._pdirty, gesture=self._gesture_active())
            if not self._autosave and word in ("saving", "saved", "new"):
                content = project.content_dict(self._state(), self._project_extra())
                kept = slot.disk_content_hash if slot.has_file else slot.baseline_hash
                if project.content_hash(content) != kept:
                    word = "changed"                              # only Strg+S puts it into the project
            text = {
                "readonly": _("Projekt aus neuerer Version – wird nicht überschrieben"),
                "ambiguous": _("⚠ Mehrere Projektdateien – Auswahl nötig"),
                "missing": _("⚠ Projektdatei fehlt – Änderungen nur lokal gesichert"),
                "conflict": _("⚠ Projekt ausserhalb geändert"),
                "error_rescued": _("⚠ Nicht im Projekt gespeichert – lokal gesichert"),
                "error": _("⚠ Nicht gespeichert – {why}", why=slot.reason or "?"),
                "hang": _("⚠ Speichern hängt"),
                "changed": _("● Änderungen"),
                "saving": _("Speichert …"),
                "saved": _("✓ Gespeichert {at}", at=time.strftime("%H:%M", time.localtime(self._saved_at or time.time()))),
                "new": _("Neues Projekt"),
            }.get(word, "")
            self._notice_from_slot(slot)
            if not self._autosave:
                text = _("Autosave aus") + " · " + text
            if self._unverified:
                text += " · " + _("Zuordnung nicht geprüft")
        self._rescue_notice()
        self._boxes_notice()
        if self.save_status.text() != text:
            self.save_status.setText(text)
            self._brand_room()

    def _library_flag(self):
        """The library's row of this recording shows its project once a file is written."""
        lib = getattr(self, "library", None)
        it = lib.item_for(self.path) if lib is not None else None
        if it is not None and not it.project and self._slot is not None and self._slot.has_file:
            it.project = True
            lib.view.viewport().update()

    def _notice_from_slot(self, slot):
        """What became of the project file, in the bar. A question about an export (QUESTIONS) or about closing stays there until it
        is answered: this waits behind it (_asked_over) and is said then. „Nichts tun“ counts until the slot is in another state or Strg+S is pressed."""
        asked = self.notice.key in (*QUESTIONS, "close")
        if self._notice_done != (slot, slot.status):
            self._notice_done = None
        if not asked:
            self._asked_over = None                      # its question is gone without an answer: said here again if still so
        said = self._asked_over[0] if self._asked_over else self.notice.key

        def say(*notice):
            if asked:
                self._asked_over = notice
            else:
                self.notice.show_notice(*notice)
        if slot.status == "missing" and said != "missing":
            if slot.reason == "renamed":
                text = _("Die Projektdatei wurde umbenannt. Dein Stand ist lokal gesichert.")
            else:
                text = _("Die Projektdatei wurde ausserhalb von Fog Scout gelöscht oder verschoben. Dein Stand ist "
                         "lokal gesichert.")
            say("missing", text, [("ignore", _("Nicht wiederherstellen")), ("restore_file", _("Projekt wiederherstellen")),
                                  ("as_new", _("Als neues Projekt speichern"))])
        elif slot.status in ("conflict", "ambiguous") and said != "conflict" and self._notice_done is None:
            say("conflict", _("Das Projekt wurde ausserhalb geändert oder liegt doppelt vor. "
                              "Deine Fassung liegt unter Sicherungen und lokal."),
                [("nothing", _("Nichts tun")), ("as_new", _("Als neues Projekt speichern"))])

    # ---- the hand-over from the compact editor (F1, 6.2)
    def take_over(self, start: float, end: float, pos: float, sound=None, boxes=None):
        """The preview's range, its ``sound`` (sound_over) and ``boxes`` (boxes_over) – all once the project is known."""
        if not self.info.ok:
            return
        waits = self._pstate in ("loading", "verify")
        if sound is not None:
            on, vol, chosen, taken = sound
            self._sound_set -= chosen
            if self._sound_there is not None and (waits or not self._project_loaded):      # for the project that is loaded later
                on0, vol0, chosen0, _taken = self._sound_there
                on, vol = {**on, **{k: on0[k] for k in chosen0 - chosen}}, {**vol, **{k: vol0[k] for k in chosen0 - chosen if k in vol0}}
                chosen = chosen | chosen0
            self._sound_there = on, vol, chosen, taken
        if boxes is not None:
            self._boxes_come(boxes, waits)
        if waits:
            self._pending_take_over = (start, end, pos)
            return
        own = self._open_choice is not None and project.content_hash(
            project.content_dict(self._state(), self._project_extra())) not in self._open_choice["states"]
        for take in (self._take_sound, lambda: self._take_range(start, end, pos)):
            take()
            if not own:
                self._choice_shows()

    def _take_range(self, start, end, pos):
        """The range of the preview: at once, or asked where it would replace a saved project's clips or an edited cut."""
        saved = self._project_loaded or (self._slot is not None and self._slot.pid)
        self._pending_take_over = (start, end, pos)
        if self._differs(start, end) and (saved or self.parts != self._parts_given):
            if self._open_choice is None:                         # one question at a time
                self._offer_take_over()
            return
        if self._open_choice is None:
            self._pending_take_over = None
        else:
            self._open_choice["range"] = self._pending_take_over  # … the project that is chosen is asked about it again
        self._apply_take_over(start, end, pos)

    def _boxes_come(self, boxes, waits: bool):
        there, on, _taken = self._boxes_there
        if not waits:
            if not self._project_loaded:
                self._boxes_early = [*self._boxes_early[0], *there], on or self._boxes_early[1]
            there, on = (), False
        self._boxes_there = [*there, *boxes[0]], on or boxes[1], boxes[2]
        came = [keptboxes.place(b) for b in boxes[0]]
        self._boxes_gone = [p for p in self._boxes_gone if p not in came]
        if (waits or self._open_choice is not None) and any(boxes[:2]):  # this window may close before: the next one has them
            had = self._reg.boxes_waiting.get(self._src_key())
            there, on = had or ((), False)
            self._reg.boxes_waiting[self._src_key()] = now = [*there, *boxes[0]], on or boxes[1]
            if not waits and had is self._boxes_had:              # those before are here already, the new ones in _boxes_there
                self._boxes_had = now

    def boxes_from(self, seen):
        """FSC-0080: this window comes to the front, or the preview ``seen`` of its recording goes: what was made there
        meanwhile is here too."""
        boxes = seen.boxes_over()
        if self._montage or not self.info.ok or not (boxes[0] or boxes[1]):
            return
        waits = self._pstate in ("loading", "verify")
        self._boxes_come(boxes, waits)
        if not waits:
            self._take_boxes()

    def _boxes_changed(self):
        before = self._boxes_seen
        super()._boxes_changed()
        self._boxes_follow(before, True)

    def _boxes_went(self, before, back: bool):
        super()._boxes_went(before, back)
        self._boxes_follow(before, not back)                      # (undone is what put it there, not the box)

    def _boxes_follow(self, before, removed: bool):
        """What came from the preview is where the user has it now: a box that was moved comes at its new place with a project
        that is loaded later, one that was ``removed`` does not come – unless it is back."""
        was, lie = [keptboxes.place(b) for b in before], [keptboxes.place(b) for b in self.preview.boxes]
        if len(was) == len(lie):
            def now(b):
                p = keptboxes.place(b)
                return next((list(new[:4]) + list(b[4:]) for old, at, new in zip(was, lie, self.preview.boxes) if old == p != at), b)
            self._boxes_there = [now(b) for b in self._boxes_there[0]], *self._boxes_there[1:]
            self._boxes_early = [now(b) for b in self._boxes_early[0]], self._boxes_early[1]
        elif removed and len(lie) < len(was):
            self._boxes_gone += [p for p in was if p not in lie]
        self._boxes_gone = [p for p in self._boxes_gone if p not in lie]

    def _take_boxes(self):
        """FSC-0080: the boxes made in the preview are here too, whatever the project has; one that lies there already is not
        put there twice."""
        waiting = self._reg.boxes_waiting
        came = waiting.get(self._src_key())
        there, held = came if came is not None and came is not self._boxes_had else ((), False)      # each only once
        self._boxes_had = came
        boxes, on, taken = [*there, *self._boxes_there[0]], held or self._boxes_there[1], self._boxes_there[2]
        have, new = [keptboxes.place(b) for b in self.preview.boxes if clipedit.box_window(b) is None], []
        for b in boxes:
            if keptboxes.place(b) not in have:
                new.append(b)
                have.append(keptboxes.place(b))
        if new or on and not self.censor_box.isChecked():
            self._boxes_add(new, on)                              # FSC-0080: all of it one step back
        if taken is not None:
            taken()
        self._boxes_there = boxes, on, None
        if self._pstate == "bound" and self._open_choice is None:  # a project has them now
            waiting.pop(self._src_key(), None)
        if new:
            self.status.setText(_("Zensur-Kästen aus der Vorschau übernommen: {n}.", n=len(new)))
        self._inspector_refresh()

    def _take_sound(self, new=False):
        """FSC-0080: the sound of the preview, for the state shown now – after its baseline is known: a change of it, to be saved.
        Without a project (``new``) all of it; a project keeps its own but for what was chosen in the preview, and what is off
        there is off. What was chosen in this window since stays."""
        self._take_boxes()
        if self._sound_there is None or self._montage:            # by now it has other recordings too
            return
        self._handed_over()
        on, vol, chosen, _taken = self._sound_there
        before = dict(self._mix_on), dict(self._mix_vol), self._muted
        keys = {"clip"} if self._one_track() else {*self._sources, *(("clip",) if self._plays_quiet() else ())}
        for key in keys - self._sound_set:
            whole = new or key in chosen
            if key == "clip":
                self._muted = not on[key] or self._muted and not whole
                continue
            self._mix_on[key] = on[key] and (self._is_on(key) or whole)
            if whole:
                self._mix_vol[key] = vol[key]
        if before == (self._mix_on, self._mix_vol, self._muted):
            return
        self._mix_fill()
        self._show_size()
        self._changed()
        if self.playing and self._sound_wanted():
            self._heard_anew()

    def _differs(self, start, end) -> bool:
        """Another range than the one clip there is – as exact as a project keeps it (milliseconds)."""
        end = min(self.info.duration, end)
        return not (len(self.parts) == 1 and abs(self.parts[0].start - start) < 0.00051
                    and abs(self.parts[0].end - end) < 0.00051)

    def _offer_take_over(self):
        start, end, _pos = self._pending_take_over
        if not self._differs(start, end):
            self._pending_take_over = None
            return
        from . import clipedit
        a, b, n = clipedit.fmt_pos(start), clipedit.fmt_pos(end), len(self.parts)
        if self._project_loaded or (self._slot is not None and self._slot.pid):
            text, keep = _("Für diese Aufnahme gibt es ein gespeichertes Projekt ({n} Clips). Den Bereich aus der Vorschau "
                           "({a}–{b}) übernehmen ersetzt seine Clips.", n=n, a=a, b=b), _("Projekt behalten")
        else:
            text, keep = _("Dieser Schnitt ist bearbeitet ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen "
                           "ersetzt ihn.", n=n, a=a, b=b), _("Schnitt behalten")
        self.notice.show_notice("take_over", text, [("keep", keep), ("take", _("Bereich übernehmen"))])

    def _take_over_confirmed(self):
        if self._pending_take_over is None:
            return
        start, end, pos = self._pending_take_over
        self._pending_take_over = None
        slot = self._slot
        if slot is not None and slot.path and os.path.exists(slot.path):
            try:
                with open(slot.path, "rb") as fh:
                    self._reg.submit_fifo(slot, "vor-uebergabe", fh.read())
            except OSError:
                pass
        self._apply_take_over(start, end, pos)
        self.status.setText(_("Bereich übernommen – Strg+Z stellt das Projekt wieder her."))

    # ---- closing (5.2)
    def _project_close_ok(self) -> bool:
        """True when the window may close now; else the bar asks (and the close is ignored)."""
        if self._closing_asked or self._pstate != "bound" or self._slot is None:
            return True
        slot = self._slot
        content = project.content_dict(self._state(), self._project_extra())
        unsaved = project.content_hash(content) != (slot.disk_content_hash if slot.has_file else slot.baseline_hash)
        if not self._autosave and unsaved:
            self.notice.show_notice("close", _("Ungespeicherte Änderungen."),
                                    [("save_close", _("Speichern und schliessen")),
                                     ("close_anyway", _("Verwerfen und schliessen")), ("ignore", _("Abbrechen"))])
            return False
        self.project_flush()
        if slot.status == "error" and slot.rescued_seq < slot.latest_seq and "norescue" in (slot.reason or ""):
            self.notice.show_notice("close", _("Projekt nicht gespeichert und keine Rettungskopie möglich: {why}",
                                               why=slot.reason),
                                    [("ignore", _("Nicht schliessen")), ("close_anyway", _("Trotzdem schliessen"))])
            return False
        return True

    def _project_release(self):
        for t in ("_save_timer", "_max_timer", "_safety", "_status_timer"):
            timer = getattr(self, t, None)
            if timer is not None:
                timer.stop()
        asked, self._hash_asked = getattr(self, "_hash_asked", None), None
        if asked is not None:                         # 1.57.174: a closed editor's recording (GB) was read to its end
            filehash.hasher().cancel(*asked)
        if self._slot is not None:
            self._reg.release(self._slot, self._token)
            self._slot = None
