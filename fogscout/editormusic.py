"""1.21 (user: "eigene Tonspur" – eine Spur A2, Spielton automatisch leiser unter der Musik mit Regler, Ausblenden
am Ende; nur eigene Dateien): the editor's side of the own audio track – mixed into qt_editor.EditorWindow.

* the track (``musictrack.MusicSpec``) is part of the editor's state: undo/redo, the project (format 5), the export;
* adding: „Musik hinzufügen …“ (Qt's non-modal file dialog) or a file dropped on A2 – the file's length is read in
  a thread (ffprobe through ffmpeg), the clip lands at the playhead / the drop, at most to the end of the cut;
* the timeline's A2 lane moves and trims the clips, the inspector's sound section sets the levels, the ducking and
  the fades, and the selected clip's own level;
* the preview's sound mixes the track with the same chain as the export (``_play_music`` → ``sound_wav(music=)``).

Only files the user picks are read; nothing is recorded, nothing comes from Spotify or YouTube."""
from __future__ import annotations

import os
import threading
from dataclasses import replace

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QGridLayout, QLabel, QSlider, QVBoxLayout, QWidget

from . import launch, musictrack
from .editorparts import grid
from .i18n import N_, _
from .qt_common import guard_wheel
from .qt_layouts import FlowRow

DUCK_LABELS = {"off": N_("aus"), "light": N_("leicht"), "medium": N_("mittel"), "strong": N_("stark")}
FADES = (0.0, 0.5, 1.0, 2.0, 3.0, 5.0)
FILTER = "*.mp3 *.wav *.m4a *.aac *.ogg *.opus *.flac *.wma *.mp4 *.mkv *.mov *.webm"


class MusicMixin:
    def _music_init(self):
        self._music = None               # musictrack.MusicSpec of this cut (None = no track, game sound as recorded)
        self._music_lengths = {}         # {path: seconds of the file's sound}
        self._music_dialog = None
        self._music_probing = set()

    # ---- the inspector (called from _section_sound)
    def _slider(self, text, lo, hi, value, tip, slot):
        """A line of the grid of the sound (qt_clip._mix_row): the word, the slider, its value – all three, or none, are seen."""
        g, n = self.music_grid, self.music_grid.rowCount()
        lab = QLabel(text)
        sl = guard_wheel(QSlider(Qt.Horizontal))
        sl.setRange(lo, hi)
        sl.setValue(value)
        sl.setToolTip(tip)
        sl.setAccessibleName(text)
        sl.setFocusPolicy(Qt.NoFocus)
        val = QLabel(f"{value} %")
        val.setProperty("class", "dim")
        val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        for col, w in enumerate((lab, sl, val)):
            g.addWidget(w, n, col)
        g.setRowMinimumHeight(n, 0)
        sl.name_label, sl.value_label = lab, val
        sl.valueChanged.connect(slot)
        sl.valueChanged.connect(lambda v: val.setText(f"{v} %"))
        return sl

    @staticmethod
    def _slider_seen(sl, on: bool):
        for w in (sl.name_label, sl, sl.value_label):
            w.setVisible(on)

    def _mix_fill(self):
        super()._mix_fill()
        if getattr(self, "music_clip_vol", None) is not None:
            self._sound_seen()

    def _sound_seen(self):
        """The slider of the game's sound: with music, where the recording has none of its own, and where it is not as recorded."""
        spec = self._music_spec()
        self._slider_seen(self.music_vol, bool(spec.clips))
        self._slider_seen(self.game_vol, not spec.empty() or not self._sources)
        self._sound_align()

    def _sound_align(self):
        """The two grids of the page have the same columns: every slider begins and ends at the same place."""
        grids = (self.mix_grid, self.music_grid)
        names = [w for w in (*self.mix_boxes.values(), *(sl.name_label for sl in (self.game_vol, self.music_vol, self.music_clip_vol)))
                 if not w.isHidden()]
        for w in names:
            w.ensurePolished()
        wide = max((w.sizeHint().width() for w in names), default=0)
        value = self.game_vol.value_label.fontMetrics().horizontalAdvance("150 %") + 4
        for g in grids:
            g.setColumnMinimumWidth(0, wide)
            g.setColumnMinimumWidth(2, value)

    def _section_music(self, sec, mode):
        self.bridge.music.connect(self._music_probed)
        self._group(sec, _("Eigene Musik (Spur A2)"))
        row = grid(2)
        self.music_add_btn = self._wide(row, "music", _("Musik hinzufügen …"), lambda: self._music_add_dialog(),
                                        _("Eine eigene Ton- oder Videodatei (Musik, Kommentar) am Abspielkopf auf die "
                                          "Spur A2 legen – oder die Datei direkt auf A2 ziehen."))
        self.music_lib_btn = self._wide(row, "external", _("Audiomediathek"), self._music_library,
                                        _("Öffnet YouTubes Audiomediathek im Browser: kostenlose Musik und Effekte, "
                                          "für Videos freigegeben (keine Content-ID-Ansprüche). Heruntergeladene "
                                          "MP3s erscheinen hier darunter."))
        sec.body.addLayout(row)
        self.music_recent_label = QLabel(_("Neu im Download-Ordner – Klick legt sie am Abspielkopf auf A2:"))
        self.music_recent_label.setProperty("class", "dim")
        self.music_recent_label.setWordWrap(True)
        sec.body.addWidget(self.music_recent_label)
        self.music_recent_row = FlowRow(spacing=6)
        sec.body.addLayout(self.music_recent_row)
        self.music_recent_btns = []
        self._music_recent_fill()
        g = self.music_grid = QGridLayout()
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(8)
        g.setColumnStretch(1, 1)
        top = round(musictrack.VOL_MAX * 100)
        self.game_vol = self._slider(_("Spielton"), 0, top, 100, _("Lautstärke des Spieltons im fertigen Clip."), self._music_levels)
        self.music_vol = self._slider(_("Musik"), 0, top, 80, _("Lautstärke der ganzen Spur A2."), self._music_levels)
        self.music_clip_vol = self._slider(_("Dieser Ton-Clip"), 0, top, 100, _("Lautstärke nur dieses Ton-Clips."), self._music_clip_level)
        sec.body.addLayout(g)
        self.music_clip_label = QLabel("")
        self.music_clip_label.setProperty("class", "dim")
        self.music_clip_label.setWordWrap(True)
        sec.body.addWidget(self.music_clip_label)
        row = grid(2)
        self.music_here_btn = self._wide(row, "to_start", _("Ab hier"), self._music_here,
                                         _("Der markierte Ton-Clip beginnt am Abspielkopf."), name=_("Beginnt am Abspielkopf"))
        self.music_del_btn = self._wide(row, "trash", _("Entfernen"), lambda: self._music_remove(),
                                        _("Nimmt den markierten Ton-Clip von der Spur A2 – die Datei bleibt."), name=_("Ton-Clip entfernen"))
        sec.body.addLayout(row)
        self.music_more = QWidget()                              # FSC-0110: only while there is music
        more = QVBoxLayout(self.music_more)
        more.setContentsMargins(0, 0, 0, 0)
        more.setSpacing(8)
        self.duck_box = self._combo(None, [(k, _(DUCK_LABELS[k])) for k in musictrack.DUCK_ORDER], "medium",
                                    _("Der Spielton wird von selbst leiser, solange Musik läuft – „stark“ drückt "
                                      "ihn am meisten. Aus: beide gleich laut wie eingestellt."), self._music_duck)
        fades = [(f, _("aus") if f == 0 else f"{f:g} s") for f in FADES]
        self.music_in_box = self._combo(None, fades, 0.0, _("Die Musik wird am Anfang des Clips lauter."),
                                        self._music_fades)
        self.music_out_box = self._combo(None, fades, 2.0, _("Die Musik wird zum Ende des Clips leiser."),
                                         self._music_fades)
        for text, box in ((_("Spielton unter Musik"), self.duck_box), (_("Musik ein"), self.music_in_box),
                          (_("Musik aus"), self.music_out_box)):
            more.addLayout(sec.form_row(text, box))
        sec.body.addWidget(self.music_more)
        self.music_hint = QLabel(_("Die Vorschau spielt die Musik mit – Standbilder sind in der Vorschau still, im "
                                   "Export läuft die Musik weiter."))
        self.music_hint.setProperty("class", "dim")
        self.music_hint.setWordWrap(True)
        sec.body.addWidget(self.music_hint)

    def _music_wire(self, tl):
        """The timeline's A2 (built after the inspector)."""
        tl.music_edited.connect(self._music_edited)
        tl.music_selected.connect(lambda _k: self._music_show())
        tl.music_dropped.connect(self._music_add)
        self._music_show()

    # ---- 1.22.1: YouTube's audio library and the newest sound files of the download folder
    def _music_library(self):
        launch.open_url(musictrack.AUDIO_LIBRARY_URL)
        self.status.setText(_("Audiomediathek im Browser geöffnet – heruntergeladene Titel erscheinen im Abschnitt "
                              "Ton, sobald du zurück im Editor bist."))

    def _music_recent_fill(self):
        """The newest sound files of the download folder as buttons (called on building and when the window comes
        to the front again – after a download in the browser)."""
        from . import official
        files = musictrack.recent_files(official.downloads_dir())
        self.music_recent_label.setVisible(bool(files))
        if [b.property("path") for b in self.music_recent_btns] == files:
            return
        for b in self.music_recent_btns:
            self.music_recent_row.removeWidget(b)
            b.deleteLater()
        self.music_recent_btns = []
        for path in files:
            name = os.path.basename(path)
            b = self._btn(self.music_recent_row, "♪ " + (name if len(name) <= 32 else name[:31] + "…"),
                          lambda _c=False, p=path: self._music_add(p, self.pos), path)
            b.setProperty("path", path)
            self.music_recent_btns.append(b)

    # ---- the state
    def _music_spec(self) -> musictrack.MusicSpec:
        return self._music.copy() if self._music is not None else musictrack.MusicSpec()

    def _music_state(self):
        return self._music.copy() if self._music is not None else None

    def _music_apply(self, spec):
        """A state's track (undo/redo, a loaded project) – without writing history."""
        self._music = spec.copy() if spec is not None else None
        for c in self._music.clips if self._music else ():
            self._music_learn(c.path)
        self._music_show()

    def _music_set(self, spec, key=None, select=None):
        """The track changed: one undo step (``key`` merges a slider's drag), the timeline and section follow."""
        spec.clips = musictrack.clean(spec.clips)
        self._music = None if spec.empty() else spec
        if select is not None:
            self.timeline.music_sel = None
        self._music_show(select)
        self._commit(key)

    def _music_show(self, select=None):
        """The timeline's A2 and the section show the track (without firing the handlers)."""
        if getattr(self, "game_vol", None) is None or getattr(self, "timeline", None) is None:
            return
        spec = self._music_spec()
        self.timeline.set_music(spec.clips, self._music_lengths)
        if select is not None:
            self.timeline.select(None)
            self.timeline.select_music(select)
        for sl, v in ((self.game_vol, spec.game_vol), (self.music_vol, spec.music_vol)):
            if sl.isSliderDown():
                continue
            sl.blockSignals(True)
            sl.setValue(round(v * 100))
            sl.blockSignals(False)
            sl.value_label.setText(f"{sl.value()} %")
        for box, value in ((self.duck_box, spec.duck), (self.music_in_box, spec.fade_in),
                           (self.music_out_box, spec.fade_out)):
            box.blockSignals(True)
            idx = box.findData(value)
            if idx < 0 and isinstance(value, float):          # a fade from a project between the steps
                idx = min(range(box.count()), key=lambda i: abs(float(box.itemData(i)) - value))
            box.setCurrentIndex(max(0, idx))
            box.blockSignals(False)
        k = self.timeline.music_sel
        clip = spec.clips[k] if k is not None and k < len(spec.clips) else None
        has = bool(spec.clips)
        self._slider_seen(self.music_clip_vol, clip is not None)
        self.music_more.setVisible(has)
        self.music_clip_label.setVisible(has)
        self._sound_seen()
        self.music_here_btn.setVisible(clip is not None)
        self.music_del_btn.setVisible(clip is not None)
        self.music_hint.setVisible(has)
        if clip is None:
            self.music_clip_label.setText(_("{n} Ton-Clip(s) auf A2.", n=len(spec.clips)) if has else
                                          _("Noch keine Musik – Spielton wie aufgenommen."))
        else:
            missing = "" if os.path.isfile(clip.path) else "  " + _("(Datei fehlt – wird nicht exportiert)")
            self.music_clip_label.setText(_("{file}: {start} – {end} der Datei, im Clip ab {at}",
                                            file=os.path.basename(clip.path), start=_fmt(clip.start),
                                            end=_fmt(clip.end), at=_fmt(clip.at)) + missing)
            sl = self.music_clip_vol
            if not sl.isSliderDown():
                sl.blockSignals(True)
                sl.setValue(round(clip.volume * 100))
                sl.blockSignals(False)
                sl.value_label.setText(f"{sl.value()} %")

    # ---- the controls
    def _music_levels(self, _v=None):
        if self._applying:
            return
        spec = self._music_spec()
        spec.game_vol, spec.music_vol = self.game_vol.value() / 100, self.music_vol.value() / 100
        self._music_set(spec, key=("music", "levels"))

    def _music_duck(self, _i=None):
        if self._applying:
            return
        spec = self._music_spec()
        spec.duck = self.duck_box.currentData() or "medium"
        self._music_set(spec)

    def _music_fades(self, _i=None):
        if self._applying:
            return
        spec = self._music_spec()
        spec.fade_in = float(self.music_in_box.currentData() or 0.0)
        spec.fade_out = float(self.music_out_box.currentData() or 0.0)
        self._music_set(spec)

    def _music_clip_level(self, v):
        k = self.timeline.music_sel
        spec = self._music_spec()
        if self._applying or k is None or k >= len(spec.clips):
            return
        spec.clips[k] = replace(spec.clips[k], volume=v / 100)
        self._music_set(spec, key=("music", "clip", k), select=k)

    def _music_here(self):
        self._music_move(self.timeline.music_sel, self.pos)

    def _music_move(self, k, at):
        spec = self._music_spec()
        if k is None or k >= len(spec.clips):
            return
        moved = replace(spec.clips[k], at=round(max(0.0, at), 3))
        others = spec.clips[:k] + spec.clips[k + 1:]
        spec.clips = musictrack.clean(others + [moved])
        self._music_set(spec, select=_index_of(spec.clips, moved))

    def _music_remove(self, k=None):
        k = self.timeline.music_sel if k is None else k
        spec = self._music_spec()
        if k is None or k >= len(spec.clips):
            return False
        name = os.path.basename(spec.clips[k].path)
        del spec.clips[k]
        self.timeline.music_sel = None
        self._music_set(spec)
        self.status.setText(_("Ton-Clip {file} entfernt – die Datei bleibt.", file=name))
        return True

    def _music_edited(self, clips):
        """A drag on A2 (move, trim) ended."""
        k = self.timeline.music_sel
        moved = clips[k] if k is not None and k < len(clips) else None
        spec = self._music_spec()
        spec.clips = musictrack.clean(clips)
        self._music_set(spec, select=_index_of(spec.clips, moved) if moved is not None else None)

    def _music_pick(self, ident, t, k) -> bool:
        """The timeline's right-click menu on A2 (True when it was one of these)."""
        if ident == "m_add":
            self._music_add_dialog(t)
        elif ident == "m_remove":
            self._music_remove(k)
        elif ident == "m_here":
            self._music_move(k, t)
        elif ident == "m_volume" and k is not None:
            spec = self._music_spec()
            if k < len(spec.clips):
                spec.clips[k] = replace(spec.clips[k], volume=float(t))
                self._music_set(spec, select=k)
        else:
            return False
        return True

    # ---- adding a file
    def _music_add_dialog(self, at=None):
        """Qt's own non-modal file dialog (no second message loop, like the library's import)."""
        at = self.pos if at is None else at
        start = os.path.dirname(self._music.clips[-1].path) if self._music and self._music.clips else \
            os.path.join(os.path.expanduser("~"), "Music")
        if not os.path.isdir(start):
            start = os.path.expanduser("~")
        dlg = QFileDialog(self, _("Musik hinzufügen"), start, _("Ton und Video") + f" ({FILTER});;* (*.*)")
        dlg.setOption(QFileDialog.DontUseNativeDialog, True)
        dlg.setFileMode(QFileDialog.ExistingFile)
        dlg.fileSelected.connect(lambda path: self._music_add(path, at))
        dlg.open()
        self._music_dialog = dlg

    def _music_add(self, path, at):
        """A file for A2 at output second ``at``: its length is read in a thread, ``_music_probed`` places it."""
        if not path or not os.path.isfile(path) or not musictrack.is_audio(path):
            self.status.setText(_("Keine Ton- oder Videodatei: {file}", file=os.path.basename(path or "")))
            return
        self.status.setText(_("Lese {file} …", file=os.path.basename(path)))
        self._music_probe(path, max(0.0, float(at)))

    def _music_probe(self, path, at=None):
        ffmpeg, b = self.ffmpeg, self.bridge

        def run():
            b.music.emit(path, at, musictrack.file_seconds(path, ffmpeg))
        threading.Thread(target=run, name="clip-music", daemon=True).start()

    def _music_learn(self, path):
        """A clip from undo or a project: its file's length for trimming (once, in a thread)."""
        if path in self._music_lengths or path in self._music_probing or not os.path.isfile(path):
            return
        self._music_probing.add(path)
        self._music_probe(path)

    def _music_probed(self, path, at, seconds):
        self._music_probing.discard(path)
        if seconds > 0:
            self._music_lengths[path] = seconds
            self.timeline.music_lengths = dict(self._music_lengths)
        if at is None or self._closed:
            return
        name = os.path.basename(path)
        if seconds <= 0:
            self.status.setText(_("Kein Ton in {file}.", file=name))
            return
        spec = self._music_spec()
        if len(spec.clips) >= musictrack.MAX_CLIPS:
            self.status.setText(_("Höchstens {n} Ton-Clips.", n=musictrack.MAX_CLIPS))
            return
        room = self.timeline.total() - at
        length = min(seconds, room) if room >= 1.0 else seconds    # to the end of the cut; drag it longer
        clip = musictrack.AudioClip(path, round(at, 3), 0.0, round(length, 3))
        cleaned = musictrack.clean(spec.clips + [clip])
        if _index_of(cleaned, clip) is None:        # CR-017: too short to keep (clean drops it) – no IndexError
            self.status.setText(_("Kein Ton in {file}.", file=name))
            return
        spec.clips = cleaned
        self._music_set(spec, select=_index_of(spec.clips, clip))
        self.status.setText(_("{file} liegt auf A2 ab {at} – der Spielton wird darunter leiser.", file=name,
                              at=_fmt(spec.clips[_index_of(spec.clips, clip) or 0].at)))

    def _play_music(self, seg):
        """The preview's sound for a stretch: (spec, its output start, its output length, the cut's length)."""
        if self._music is None:
            return None
        start, end, speed, out0 = seg[:4]
        return (self._music.copy(), float(out0), (end - start) / max(speed, 1e-6), self.timeline.total())


def _index_of(clips, clip):
    """Where ``clip`` (the same file part) landed after ``musictrack.clean`` – None when it dropped out."""
    found = [k for k, c in enumerate(clips) if (c.path, c.start, c.end) == (clip.path, round(clip.start, 3),
                                                                             round(clip.end, 3))]
    if not found:
        return None
    return min(found, key=lambda k: abs(clips[k].at - clip.at))


def _fmt(t: float) -> str:
    from .clipedit import fmt_pos
    return fmt_pos(t)
