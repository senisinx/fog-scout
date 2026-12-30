"""1.27 (user: Claude in the clip editor, "Befehle in Worten"): the editor's section „Mit Claude bearbeiten“ –
mixed into qt_editor.EditorWindow.

The user writes what should happen („erste 10 s weg, ab 0:40 doppelt so schnell, als Short“); a thread sends the
wish and the edit as numbers (editcommands.content – no picture, no path, no map, no killer) to Claude
(askai.request); the answer comes back over the bridge, ``editcommands.apply`` turns it into a checked copy of
the state, the section lists what would happen and what was skipped. „Übernehmen“ shows it as one undo step,
„Verwerfen“ forgets it. A proposal made for an older state of the cut is not applied (the user changed the cut
meanwhile). The key and the user's permission come from the App (``claude_key``: a callable, "" = off).
1.43.1: Claude may ask back (``editcommands.question``); the next text in the field is the answer, sent with the
talk so far (only in memory, at most ``editcommands.MAX_ROUNDS`` requests, dropped with „Verwerfen“ or a changed
cut)."""
from __future__ import annotations

import dataclasses
import json
import logging
import os
import threading
import typing

from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout

from . import askai, clipedit, editcommands, highlights, i18n, imageedit, keptboxes, moments, sequence, textfind
from .diagnose import home_masked
from .i18n import N_, _
from .qt_common import PlainLabel, plain_tip
from .qt_views import ElideButton
from .qt_layouts import FlowRow, forget_items

log = logging.getLogger(__name__)

ERROR_WORDS = {**askai.ERRORS,                                           # 1.38.3: the one table
               "covered": N_("Der Schnitt hat sich inzwischen geändert – bitte noch einmal."),
               "still": N_("Das Standbild liess sich nicht lesen – nichts gesendet.")}


WISH_HINT = N_("z. B. erste 10 s weg, ab 0:40 doppelt so schnell, als Short")
CHECK_WORDS = {"name": N_("Name lesbar"), "chat": N_("Chat lesbar"), "other": N_("Auffällig")}   # 1.42


def highlights_thumbnail(img, title: str):
    """1.43: ``img`` (RGB) with ``title`` drawn centred in its lower part (shorts.text_picture: Inter Bold, white,
    dark outline); without a title the picture as it is."""
    if not title:
        return img
    from . import shorts
    text = shorts.text_picture(title, max(12, int(img.height * highlights.THUMB_TITLE_SHARE)), int(img.width * 0.9))
    if text is None:
        return img
    out = img.convert("RGB").copy()
    x = (out.width - text.width) // 2
    y = max(0, out.height - text.height - int(out.height * 0.06))
    out.paste(text, (x, y), text)
    return out


def _why(op) -> str:
    """1.43.1: Claude's short reason of one step, as plain text behind it ("" without one)."""
    why = editcommands.plain(op.get("why"), editcommands.MAX_WHY) if isinstance(op, dict) else ""
    return f" – {why}" if why else ""


class _NoStill(Exception):
    """1.35: ffmpeg gave no picture at the play head – then nothing is sent."""


def _same_picture(base, now) -> bool:
    """The clips, the crop and the recordings are those of ``base`` – a title or a box more changes nothing in them."""
    return (now.parts, now.crop, now.sources) == (base.parts, base.crop, base.sources)


def _nothing_uncovered(base, now) -> bool:
    """``_same_picture``, and every box that hid something from the check still does, with the same look."""
    return (_same_picture(base, now) and all(b in now.boxes for b in base.boxes)
            and (now.censor_on or not base.censor_on)
            and (not base.boxes or now.censor_style == base.censor_style))


def export_shows(base, now) -> str:
    """FSC-0028 (owner): „Export prüfen“ looked at ``base`` with every censor box hidden – in what the export of ``now``
    shows all the same, or "". Local; nothing of it is sent."""
    if base.boxes and not now.censor_on:
        return _("Achtung: „Beim Speichern anwenden“ ist aus – geprüft wurde mit den Zensur-Kästen, der Export verdeckt sie "
                 "nicht.")
    n = len(clipedit.boxes_partly(base.boxes, now.parts))
    return _("Achtung: {n} Zensur-Kasten/Kästen gelten nicht den ganzen Schnitt lang – geprüft wurde durchgehend verdeckt, im Export "
             "ist die Stelle ausserhalb ihrer Zeit zu sehen.", n=n) if n else ""


class _Still(typing.NamedTuple):
    """FSC-0037: a still that „Export prüfen“ really sent: its output second, the clip (index), the recording and its second,
    the crop and where the recording lies in a montage's picture (``clipedit.fitted``; None: it is the picture)."""
    at: float
    clip: int
    path: str
    src_t: float
    crop: tuple | None
    spot: tuple | None


class ClaudeMixin:
    def _claude_init(self):
        self.claude_key = lambda: ""         # set by the App: the key while the user allows Claude in the editor
        self._claude_seq = 0                 # number of the last wish sent (older answers are dropped)
        self._claude_prop = self._claude_rows = None     # FSC-0028 (8): askai.Shown – the proposal; the results above it
        self._claude_busy = False            # 1.28 (audit F3): a wish is on its way – no second (paid) request
        self.claude_frame = lambda: False    # 1.35: set by the App – a still may go along („Standbilder an Claude“)
        self._claude_talk = None             # 1.43.1: (base, mode, picture, messages, rounds) while Claude asks back
        self._claude_talk_with = ()          # FSC-0022: askai.mark of the key it is held with – it goes to no other
        self._claude_permit = None           # FSC-0022: askai.Permit of the question on its way
        self._claude_line = "cl_status"      # … and where the window says how it goes
        self._claude_base = None             # FSC-0040: … and what its pictures show (None: it has none)
        self._claude_wished = False          # … and whether it is the text of the field
        self._claude_resume = None           # … the answer in this talk (_claude_talk), which goes on when it is stopped
        self.templates_from = lambda: []     # 1.44: set by the App – the stored cut templates (settings)
        self._tpl_source = None              # 1.44: (state, ops, mode) of the last proposal taken – may become one

    # ---- the inspector section
    def _section_claude(self, sec, mode):
        self.bridge.claude.connect(self._claude_answer)
        self.cl_field = QLineEdit()
        self.cl_field.setPlaceholderText(_(WISH_HINT))
        self.cl_field.setMaxLength(editcommands.MAX_REQUEST)
        self.cl_field.returnPressed.connect(self.claude_ask)
        self.cl_field.textEdited.connect(self._claude_typed)
        sec.body.addWidget(self.cl_field)
        row = FlowRow(spacing=6)
        self.cl_ask_btn = QPushButton(_("Vorschlagen"))
        self.cl_ask_btn.setToolTip(_("Schickt deine Bitte und den Schnitt als Zahlen (Zeiten, Tempo, Blenden – kein "
                                     "Bild, kein Dateiname) an {ki}; nichts wird geändert, bevor du übernimmst."))
        self.cl_ask_btn.clicked.connect(self.claude_ask)
        row.addWidget(self.cl_ask_btn)
        self.cl_frame_box = QCheckBox(_("Standbild mitsenden"))   # 1.35: per wish, off by default
        self.cl_frame_box.setToolTip(_("Schickt zusätzlich das Bild an der Abspielposition (verkleinert, bereits "
                                       "zensierte Bereiche bleiben zensiert) – damit kann {ki} z. B. Namen "
                                       "zensieren. Das Bild kann Spielernamen zeigen."))
        row.addWidget(self.cl_frame_box)
        sec.body.addLayout(row)
        self.cl_hl_btn = QPushButton(_("Highlights finden"))      # 1.37: only with stills allowed
        self.cl_hl_btn.setToolTip(_("Schickt kleine Standbilder des Schnitts (gleichmässig verteilt und an den "
                                    "F8-Marken, bereits zensierte Bereiche zensiert) an {ki}; {ki} nennt bis zu "
                                    "drei Stellen für einen Short. Die Bilder können Spielernamen zeigen."))
        self.cl_hl_btn.clicked.connect(self.claude_highlights)
        self.cl_short_btn = QPushButton(_("Short vorschlagen"))  # 1.39.2: the whole short at once
        self.cl_short_btn.setToolTip(_("Schickt Standbilder an den gefundenen Momenten (aus Tasten, Spielton und "
                                       "F8-Marken, nur als Zahlen) und den Schnitt an {ki}; {ki} schlägt einen "
                                       "ganzen Short vor – Ausschnitt, Zeitlupe, Titel, Untertitel. Erst "
                                       "„Übernehmen“ ändert den Schnitt. Die Bilder können Spielernamen zeigen."))
        self.cl_short_btn.clicked.connect(self.claude_short)
        self.cl_check_btn = QPushButton(_("Export prüfen"))      # 1.42: the finished cut checked before sharing
        self.cl_check_btn.setToolTip(_("Schickt acht Standbilder des fertigen Schnitts (Bildausschnitt wie im Export, "
                                       "bereits zensierte Bereiche zensiert) an {ki}; {ki} meldet noch lesbare "
                                       "Namen oder Chat und anderes, das so nicht geteilt werden sollte. Ein Klick auf "
                                       "einen Fund springt hin und schlägt einen Zensurkasten vor."))
        self.cl_check_btn.clicked.connect(self.claude_check)
        self.cl_thumb_btn = QPushButton(_("Titel & Vorschaubild").replace("&", "&&"))   # 1.43: proposed, saved only on a click
        self.cl_thumb_btn.setToolTip(_("Schickt dieselben acht Standbilder wie „Export prüfen“ an {ki}; {ki} wählt "
                                       "das beste Vorschaubild und schlägt einen Titel vor. Den Titel übernimmst du "
                                       "selbst, das Vorschaubild wird nur als Bild in „Clips“ gespeichert – nichts "
                                       "wird hochgeladen."))
        self.cl_thumb_btn.clicked.connect(self.claude_thumb)
        hl_row = FlowRow(spacing=6)
        hl_row.addWidget(self.cl_hl_btn)
        hl_row.addWidget(self.cl_short_btn)
        hl_row.addWidget(self.cl_check_btn)
        hl_row.addWidget(self.cl_thumb_btn)
        sec.body.addLayout(hl_row)
        self.cl_hl_rows = QVBoxLayout()                           # one button per highlight Claude named
        self.cl_hl_rows.setSpacing(4)
        sec.body.addLayout(self.cl_hl_rows)
        self._hl_found = []
        self._check_found = []                             # 1.42: the export check's findings
        self._check_suggest = None                         # … and the suggestion of the one that was clicked (askai.Shown)
        self._thumb = None                                 # 1.43: (title, job of the still or None, base)
        self.cl_status = PlainLabel("", "dim")             # 1.28: Claude's summary – plain text, long runs broken
        sec.body.addWidget(self.cl_status)
        self.cl_list = PlainLabel("")                      # … and the steps (a short title comes from Claude)
        self.cl_list.hide()
        sec.body.addWidget(self.cl_list)
        row2 = QHBoxLayout()
        row2.setSpacing(6)
        self.cl_take_btn = QPushButton(_("Übernehmen"))
        self.cl_take_btn.setObjectName("primary")
        self.cl_take_btn.setToolTip(_("Führt die vorgeschlagenen Schritte aus – ein Schritt zum Rückgängigmachen (Strg+Z)."))
        self.cl_take_btn.clicked.connect(self.claude_take)
        self.cl_drop_btn = QPushButton(_("Verwerfen"))
        self.cl_drop_btn.setToolTip(_("Vergisst den Vorschlag; der Schnitt bleibt, wie er ist."))
        self.cl_drop_btn.clicked.connect(self.claude_drop)
        row2.addWidget(self.cl_take_btn)
        row2.addWidget(self.cl_drop_btn)
        row2.addStretch()
        sec.body.addLayout(row2)
        self._section_templates(sec)
        self._claude_buttons(False)
        self._claude_refresh()

    # ---- 1.44: cut templates – local, no request
    def _section_templates(self, sec):
        save = QHBoxLayout()
        save.setSpacing(6)
        self.tpl_name = QLineEdit()
        self.tpl_name.setPlaceholderText(_("Name der Vorlage"))
        self.tpl_name.setMaxLength(editcommands.MAX_NAME)
        self.tpl_name.returnPressed.connect(self.template_save)
        self.tpl_save_btn = QPushButton(_("Als Vorlage speichern"))
        self.tpl_save_btn.setToolTip(_("Merkt sich die eben übernommenen Schritte (ohne Zensurkästen) als Vorlage – "
                                       "Zeiten vom Anfang bzw. vom Ende aus, damit sie auch bei anderen Längen passen."))
        self.tpl_save_btn.clicked.connect(self.template_save)
        save.addWidget(self.tpl_name, 1)
        save.addWidget(self.tpl_save_btn)
        sec.body.addLayout(save)
        self.tpl_box = self._choice()                 # no focus, no wheel – like every box of the editor
        sec.body.addWidget(self.tpl_box)
        use = FlowRow(spacing=6)
        self.tpl_apply_btn = QPushButton(_("Vorlage anwenden"))
        self.tpl_apply_btn.setToolTip(_("Schlägt die Schritte der Vorlage für diesen Schnitt vor – ohne {ki}, "
                                        "kostenlos; erst „Übernehmen“ ändert den Schnitt."))
        self.tpl_apply_btn.clicked.connect(self.template_apply)
        self.tpl_del_btn = QPushButton(_("Vorlage löschen"))
        self.tpl_del_btn.setToolTip(_("Entfernt die gewählte Vorlage."))
        self.tpl_del_btn.clicked.connect(self.template_delete)
        use.addWidget(self.tpl_apply_btn)
        use.addWidget(self.tpl_del_btn)
        sec.body.addLayout(use)
        self._tpl_widgets = (self.tpl_box, self.tpl_apply_btn, self.tpl_del_btn)
        self._templates_refresh()

    def _templates(self) -> list:
        try:
            return editcommands.templates(self.templates_from())
        except Exception:                                # a broken store never breaks the editor
            return []

    def _templates_refresh(self):
        if getattr(self, "tpl_box", None) is None:
            return
        found = self._templates()
        picked = self.tpl_box.currentText()
        self.tpl_box.blockSignals(True)
        self.tpl_box.clear()
        for t in found:
            self.tpl_box.addItem(t["name"])
        if picked:
            self.tpl_box.setCurrentIndex(max(0, self.tpl_box.findText(picked)))
        self.tpl_box.blockSignals(False)
        for w in self._tpl_widgets:
            w.setVisible(bool(found))
        for w in (self.tpl_name, self.tpl_save_btn):
            w.setVisible(self._tpl_source is not None)

    def template_save(self):
        source, name = self._tpl_source, self.tpl_name.text()
        if source is None:
            return
        state, ops, mode = source
        tpl = editcommands.to_template(state, ops, mode, name)
        if tpl is None:
            self.cl_status.setText(_("Bitte einen Namen für die Vorlage eingeben.")
                                   if not editcommands.plain(name, editcommands.MAX_NAME)
                                   else _("Nichts, was als Vorlage taugt (Zensurkästen gehören nicht dazu)."))
            return
        self._setting("edit_templates", editcommands.with_template(self.templates_from(), tpl))
        self._tpl_source = None
        self.tpl_name.clear()
        self.tpl_box.setCurrentIndex(-1)
        self._templates_refresh()
        self.tpl_box.setCurrentIndex(max(0, self.tpl_box.findText(tpl["name"])))
        self.cl_status.setText(_("Vorlage „{name}“ gespeichert.", name=tpl["name"]))

    def _template_picked(self):
        found = self._templates()
        i = self.tpl_box.currentIndex()
        return found[i] if 0 <= i < len(found) else None

    def template_apply(self):
        tpl = self._template_picked()
        if tpl is None or self.history is None or self._claude_busy:
            return
        base = self._state()
        mode = str(self.mode_box.currentData() or "copy")
        ops = editcommands.from_template(base, tpl, mode)
        self._claude_show(base, mode, {"summary": _("Vorlage „{name}“", name=tpl["name"]), "ops": ops}, None)

    def template_delete(self):
        tpl = self._template_picked()
        if tpl is None:
            return
        self._setting("edit_templates", [t for t in self._templates() if t["name"] != tpl["name"]])
        self._templates_refresh()
        self.cl_status.setText(_("Vorlage „{name}“ gelöscht.", name=tpl["name"]))

    # ---- FSC-0022 (F04): a question belongs to the service, the key and the permission it was asked with
    def _claude_ask_with(self, pictures: bool, line: str = "cl_status", wish: bool = False):
        """The permit of the next question, bound to what is allowed now (None = not allowed). FSC-0040: the asking thread
        takes the key from it right before the request (``need``) and asks between its pictures (``check``)."""
        if pictures and not self.claude_frame():
            return None
        permit = self._claude_permit = askai.Permit(self.claude_key, self.claude_frame if pictures else None)
        self._claude_line, self._claude_wished, self._claude_resume = line, wish, None
        self._claude_base = self._claude_seen() if pictures else None
        return permit if permit.key() else None

    def _claude_seen(self, state=None) -> tuple:
        """FSC-0040: all that decides what a picture of the cut shows: the places hidden, and – as ``_same_picture`` – the
        clips, the crop and the recordings. ``state`` None: as it is now, also in the middle of a change."""
        boxes, style, parts, crop, sources = (
            (self.preview.boxes, self._censor_style, self.parts, self._crop_now(), self.sources if self._montage else [])
            if state is None else (state.boxes, state.censor_style, state.parts, state.crop, state.sources))
        return (imageedit.censored(boxes, style),
                ([dataclasses.replace(p) for p in parts], tuple(crop) if crop else None, list(sources)))

    def _claude_cover(self, state=None):
        """FSC-0040: the cut shows or hides something else than at the click (``state``: what comes now), and the pictures of
        the question are made without that. The ones that did not go out yet do not go any more; the thread says so. Called
        before anything else is done with the change: until then they may go."""
        if self._claude_base is None:
            return
        (hidden, cut), (hides, now) = self._claude_base, self._claude_seen(state)
        if cut != now or imageedit.censor_changed(hidden, hides):
            self._claude_permit.withdraw("covered")

    def _claude_leave(self):
        """The window closes: what did not go out yet does not go any more (FSC-0040)."""
        if self._claude_permit is not None:
            self._claude_permit.withdraw("closed")

    def _claude_lapsed(self) -> bool:
        """The question on its way is no longer what the user allows (another service or key, pictures switched off):
        its answer is dropped and the window is free again. A proposal shown beside it has a permit of its own."""
        if not self._claude_busy or self._claude_permit is None or self._claude_permit.holds():
            return False
        self._claude_free("changed")
        return True

    def _claude_free(self, why: str):
        """Nobody waits for the answer to the question on its way any more."""
        self._claude_seq += 1
        self._claude_busy = False
        label = getattr(self, self._claude_line)
        if label.owner is self._claude_permit:           # FSC-0028 (Codex 09): never over what another one says there
            label.setText(_(ERROR_WORDS[why]))
        self._censor_hint()

    def _claude_stop(self) -> bool:
        """FSC-0040: the user is done with the question on its way, as in the search: what did not go out yet does not go any
        more, and an answer is only counted. False = there was none."""
        if not self._claude_busy or self._claude_permit is None:
            return False
        self._claude_permit.withdraw("closed")
        self._claude_free("closed")
        if self._claude_resume is not None:              # the question asked back still waits for its answer
            self._claude_talk, self._claude_resume = self._claude_resume, None
            self.cl_field.setPlaceholderText(_("Deine Antwort …"))
            self.cl_drop_btn.show()
        self._claude_refresh()
        return True

    def _claude_typed(self, _text):
        """Other words than the ones that were asked – a question of another button is not about them."""
        if self._claude_wished:
            self._claude_stop()

    # ---- FSC-0028 (8): what an answer left in the window goes with its permit, and is hidden while the cut is another
    @property
    def _claude_result(self):
        """(new state, new mode or None) of the proposal on display – nothing else is ever taken."""
        p = self._claude_prop
        return p.result if p is not None and p.on else None

    def _claude_outdated(self):
        """Another service or key, or a permission taken back: the proposal, the results and the suggested boxes that came
        with it are gone for good – never those of a template or of „Text finden“."""
        words = _("KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – das Ergebnis gilt nicht mehr. Bitte noch "
                  "einmal fragen.")
        for shown, drop in ((self._claude_prop, self._claude_prop_drop), (self._claude_rows, self._highlights_clear)):
            if shown is not None and shown.over():
                drop()
                if self.cl_status.owner is shown:
                    self.cl_status.setText(words)
        boxes = self.preview.suggest_of
        if boxes is not None and boxes.over():
            self._claude_boxes_drop(words)

    def _claude_boxes_drop(self, words: str):
        """The suggested boxes of an answer go, and what the status said with them."""
        shown = self.preview.suggest_of
        if self.status.owner is shown:
            self.status.setText(words)
        self.preview.set_suggest([] if shown.on else shown.lines, src=self.preview.suggest_src)
        self._censor_hint()

    def _text_spot(self):
        """The recording and its second of the picture on display."""
        i, src_t = sequence.source_at(self.parts, self.pos)
        return (self._src_path(self.parts[i]), round(src_t, 3)) if i is not None else None

    def _names_follow(self):
        """FSC-0028 (Codex 02): what was said about the finds in one picture is shown with that picture only; at another one
        the user's own finds are there again (``lines``)."""
        shown = self.preview.suggest_of
        if shown is None or shown.spot is None or (self._text_spot() == shown.spot) == shown.on:
            return
        shown.on = not shown.on
        self.preview.set_suggest(shown.result if shown.on else shown.lines, shown, self.preview.suggest_src)
        if self.status.owner is shown:
            self.status.setText(shown.said if shown.on else _(
                "Hier steht ein anderes Bild: Die Antwort von {ki} gilt nur für das, nach dem du gefragt hast."), shown)
        self._censor_hint()

    def _claude_follow(self):
        """Hides what was said about another cut and shows it again when the cut is that one again (undo)."""
        rows, prop, boxes = self._claude_rows, self._claude_prop, self.preview.suggest_of
        if self.history is None or (rows is None and prop is None and boxes is None):
            return
        now, again = self._state(), _("Der Schnitt hat sich inzwischen geändert – bitte noch einmal.")
        if rows is not None and rows.follow(now, self.cl_status, again):
            self._claude_rows_show()
        if prop is not None and prop.follow(now, self.cl_status, _("Der Schnitt hat sich inzwischen geändert – bitte neu "
                                                                   "vorschlagen.")):
            self._claude_prop_show()
        if boxes is not None and not boxes.fits(now):        # for good: the finding or the search is a click away
            self._claude_boxes_drop(again)
        self._names_follow()

    def _claude_prop_show(self):
        """The proposal as it is – its steps and the buttons that take or drop it, or nothing."""
        p = self._claude_prop
        self.cl_list.setText("\n".join(p.lines) if p is not None else "")
        self.cl_list.setVisible(p is not None and p.on and bool(p.lines))
        self._claude_buttons(self._claude_result is not None)

    def _claude_prop_drop(self):
        self._claude_prop = None
        self._claude_prop_show()

    def _claude_rows_show(self):
        """The results: hidden for another cut, no click while a question is on its way (its answer comes over it)."""
        for i in range(self.cl_hl_rows.count()):
            w = self.cl_hl_rows.itemAt(i).widget()
            w.setVisible(self._claude_rows is not None and self._claude_rows.on)
            w.setEnabled(not self._claude_busy)
        forget_items(self.cl_hl_rows)

    def _claude_rows_hold(self) -> bool:
        """Whether the results above the status may still be used – asked at every click on one."""
        self._claude_outdated()
        self._claude_follow()
        return self._claude_rows is not None and self._claude_rows.on and not self._claude_busy

    def _claude_talk_check(self) -> bool:
        """A talk ends with its service or key; without the permission for pictures it goes on without them. False = it
        has just ended: what the user typed was the answer to it."""
        if self._claude_talk is None:
            return True
        if askai.mark(self.claude_key()) != self._claude_talk_with:
            self.claude_drop()
            self.cl_status.setText(_(ERROR_WORDS["changed"]))
            return False
        base, mode, picture, messages, rounds = self._claude_talk
        if picture and not (self.claude_frame() and self.cl_frame_box.isChecked()):
            self._claude_talk = (base, mode, False, editcommands.without_pictures(messages), rounds)
        return True

    def _claude_talk_over(self):
        """FSC-0022 (4): another of the buttons asks something else – the question asked back is over: the next wish carries
        nothing of it, and the field, the status and „Verwerfen“ no longer show it."""
        if self._claude_talk is not None:
            self.claude_drop()

    def _claude_buttons(self, shown: bool):
        for b in (self.cl_take_btn, self.cl_drop_btn):
            b.setVisible(shown)

    def _claude_refresh(self):
        """Field and button follow the permission (the App may switch it while the window is open)."""
        if getattr(self, "cl_field", None) is None:
            return
        self._claude_lapsed()
        self._claude_cover()
        self._claude_outdated()
        on = bool(self.claude_key())
        frame_ok = on and bool(self.claude_frame())
        self.cl_frame_box.setVisible(frame_ok)
        if not frame_ok:
            self.cl_frame_box.setChecked(False)
        self.cl_frame_box.setEnabled(not self._claude_busy)      # FSC-0022 (4): it decided about the request under way
        self._claude_talk_check()
        if self._claude_talk is None:
            self.cl_field.setPlaceholderText(_(WISH_HINT))
        self.cl_hl_btn.setVisible(frame_ok)
        self.cl_hl_btn.setEnabled(frame_ok and self.history is not None and not self._claude_busy)
        self.cl_short_btn.setVisible(frame_ok)                                   # 1.39.2
        self.cl_short_btn.setEnabled(frame_ok and self.history is not None and not self._claude_busy)
        self.cl_check_btn.setVisible(frame_ok)                                   # 1.42
        self.cl_check_btn.setEnabled(frame_ok and self.history is not None and not self._claude_busy)
        self.cl_thumb_btn.setVisible(frame_ok)                                   # 1.43
        self.cl_thumb_btn.setEnabled(frame_ok and self.history is not None and not self._claude_busy)
        self.cl_field.setEnabled(on)
        self.cl_ask_btn.setEnabled(on and self.history is not None and not self._claude_busy)
        if not on and self._claude_prop is None:
            self.cl_status.setText(_("Aus – in Einstellungen → Verbindungen → {ki} „Im Clip-Editor {ki} "
                                     "nutzen“ einschalten und einen API-Key eintragen."))
            self._claude_off_shown = True
        elif on and getattr(self, "_claude_off_shown", False):
            self._claude_off_shown = False
            self.cl_status.setText("")
        self._claude_follow()
        self._claude_rows_show()

    # ---- asking
    def _claude_marks(self) -> list:
        out = []
        for src, m in self._mark_rows():
            out += sequence.occurrences(self.parts, m, src if getattr(self, "_montage", False) else None)
        return out

    def claude_ask(self):
        if self._claude_busy:                            # 1.28: Enter again while waiting – nothing is sent
            return
        if not self._claude_talk_check():
            return
        talk, still = self._claude_talk, None
        if talk is not None and talk[0] != self._state():
            talk = None
        with_still = self.cl_frame_box.isChecked() and bool(self.claude_frame())
        permit = self._claude_ask_with(with_still, wish=True)      # a talk keeps its picture only while the box is ticked
        wish = self.cl_field.text().strip()
        if permit is None or not wish or self.history is None:
            self._claude_refresh()
            return
        self._claude_talk, self._claude_resume = None, talk
        self._claude_seq += 1
        seq = self._claude_seq
        if talk is not None:                                       # 1.43.1: the answer to Claude's question
            base, mode, picture, history, rounds = talk
            if with_still and not picture:                         # FSC-0022 (4): ticked since – the still goes now
                still = self._claude_still_job(base)
            text = editcommands.follow_up(wish, rounds, picture=still is not None)
        else:
            base = self._state()
            mode = str(self.mode_box.currentData() or "copy")
            still = self._claude_still_job(base) if with_still else None
            text = editcommands.content(wish, base, mode, self._claude_marks(), picture=still is not None)
            picture, history = False, []
        self.cl_field.setPlaceholderText(_(WISH_HINT))
        self._claude_prop_drop()
        self._claude_busy = True
        self._claude_refresh()           # CR-017: the other Claude buttons wait too (a second request at once)
        self.cl_ask_btn.setEnabled(False)
        self.cl_status.setText(_("{ki} denkt nach …"), self._claude_permit)
        emit = self.bridge.claude.emit

        def work():
            try:
                images = [] if still is None else [still()]
                seen = picture or images != []
                sent = history + [{"role": "user", "content": images + [{"type": "text", "text": text}]
                                   if images else text}]
                emit((seq, base, mode, askai.request(permit.need(), editcommands.SYSTEM, text, editcommands.SCHEMA,
                                                         images=images, history=history), seen, sent))
            except askai.AskError as e:
                emit((seq, base, mode, None, e.kind))
            except _NoStill:
                emit((seq, base, mode, None, "still"))
            except Exception as e:               # 1.34.2 (review W1): only the kind – never request or key
                log.warning("Claude im Editor: unerwarteter Fehler %s", e.__class__.__name__)
                emit((seq, base, mode, None, "bad"))
        threading.Thread(target=work, name="claude-edit", daemon=True).start()

    def _claude_still_job(self, state):
        """1.35: a function the asking thread calls – the recording's picture at the play head as an image block,
        the censor boxes already hidden (fractions of the source picture, like the export's censor_graph)."""
        i, src_t = sequence.source_at(state.parts, self.pos)
        part = state.parts[i] if i is not None else None
        path, info, ffmpeg = self._src_path(part), self._src_info(part), self.ffmpeg
        boxes, style = keptboxes.on_picture(state.boxes, self.info, info), state.censor_style

        def make():
            img = clipedit.frame_at(path, src_t, min(int(getattr(info, "height", 0) or 1080), 1440), info, ffmpeg)
            if img is None:
                raise _NoStill()
            for b in boxes:                       # always hidden in what is sent – also while „anwenden“ is off
                img = imageedit.censor_area(img, b, style if style in imageedit.CENSOR_STYLES else "pixel")
            return askai.image_block(img)
        return make

    def _claude_answer(self, item):
        seq = item[1] if item and isinstance(item[0], str) else item[0] if item else None
        if self._closed or seq != self._claude_seq:
            return                                       # an older wish (the window was busy with a newer one)
        if self._claude_lapsed():
            self._claude_refresh()
            return
        if item[0] != "tx" and self.page != "ai":        # FSC-0080: an answer never changes the page, it is only said
            told, said = self.status.text(), _("Ergebnis der Anfrage an {ki}: unter „Mehr“ → „KI und Vorlagen“.")
            self.status.setText(f"{told} · {said}" if told and told == self._save_failed else said)      # an export that failed stays
        if item and item[0] == "hl":                     # 1.37: the highlight search's answer
            self._highlights_answer(*item[1:])
            return
        if item and item[0] == "th":                     # 1.43: title and thumbnail
            self._thumb_answer(*item[1:])
            return
        if item and item[0] == "ck":                     # 1.42: the export check's findings
            self._check_answer(*item[1:])
            return
        if item and item[0] == "tx":                     # 1.41.1: which text boxes show names
            self._text_names_answer(*item[1:])
            return
        seq, base, mode, data, error, *sent = item       # 1.43.1: a wish also carries the messages it sent
        picture = error is True                          # 1.35: the slot carries "a still went along" on success
        error = None if isinstance(error, bool) else error
        self._claude_busy = False                        # 1.28: whatever comes next, asking works again
        try:
            self._claude_show(base, mode, data, error, picture, sent[0] if sent else None, self._claude_permit)
        except Exception:                                # never left on „Claude denkt nach …“
            self._claude_prop_drop()
            self.cl_status.setText(_(ERROR_WORDS["bad"]))
        finally:
            self._claude_refresh()

    def _claude_show(self, base, mode, data, error, picture=False, sent=None, permit=None):
        self._claude_talk = None
        self._claude_prop_drop()                         # nothing of the proposal shown before stays beside this one
        self.cl_field.setPlaceholderText(_(WISH_HINT))
        if error is not None:
            self.cl_status.setText(_(ERROR_WORDS.get(error, ERROR_WORDS["net"])))
            return
        if self._state() != base:
            self.cl_status.setText(_("Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen."))
            return
        try:
            new, new_mode, done, skipped = editcommands.apply(base, data.get("ops"), mode, picture)
        except ValueError:                               # "ops" not a list: an answer it cannot read
            self.cl_status.setText(_(ERROR_WORDS["bad"]))
            return
        summary = editcommands.plain(data.get("summary"), 300)
        asked = editcommands.question(data)
        rounds = sum(1 for m in sent or () if m.get("role") == "user")
        if asked and sent is not None and rounds < editcommands.MAX_ROUNDS:    # 1.43.1: Claude asks back
            said = {"summary": editcommands.plain(data.get("summary"), 300), "ops": [], "question": asked}
            reply = {"role": "assistant", "content": json.dumps(said, ensure_ascii=False)}
            self._claude_talk = (base, mode, picture, list(sent) + [reply], rounds)
            self._claude_talk_with = self._claude_permit.mark if self._claude_permit is not None else ()
            self.cl_status.setText(_("{ki} fragt: {question}", question=asked))
            self.cl_field.clear()
            self.cl_field.setPlaceholderText(_("Deine Antwort …"))
            self.cl_field.setFocus()
            self.cl_drop_btn.show()
            return
        lines = ["• " + _(w, **kw) + _why(op) for op, (w, kw) in done]
        lines += ["– " + _("übersprungen: {why}", why=_(w, **kw)) for _op, (w, kw) in skipped]
        said = summary if done else summary or asked or _("{ki} hat keinen passenden Schritt gefunden.")
        self._claude_prop = askai.Shown(base, permit, said, result=(new, new_mode) if done else None, lines=lines,
                                        ops=[op for op, _w in done], mode=mode)      # 1.44: ops – for a template
        self.cl_status.setText(said, self._claude_prop)
        self._claude_prop_show()

    # ---- taking it over
    # ---- 1.37: highlights
    def claude_highlights(self):
        """„Highlights finden“: small stills of the edit (highlights.still_times) go to Claude in a thread – the
        censor boxes hidden in each, like the single still of a wish. Nothing changes before a picked range is taken."""
        if self._claude_busy or self.history is None:
            return
        permit = self._claude_ask_with(pictures=True)
        if permit is None:
            self._claude_refresh()
            return
        base = self._state()
        mode = str(self.mode_box.currentData() or "copy")
        length = sequence.duration(base.parts)
        marks = self._claude_marks()
        jobs = []
        for t in highlights.still_times(length, marks):
            i, src_t = sequence.source_at(base.parts, t)
            part = base.parts[i] if i is not None else None
            jobs.append((t, self._src_path(part), self._src_info(part), src_t))
        if not jobs:
            return
        boxes, first = [list(b) for b in base.boxes], self.info
        style = base.censor_style if base.censor_style in imageedit.CENSOR_STYLES else "pixel"
        language = i18n.language_name()
        ffmpeg = self.ffmpeg
        self._claude_talk_over()
        self._claude_seq += 1
        seq = self._claude_seq
        self._claude_busy = True
        self._claude_prop_drop()
        self._highlights_clear()
        self.cl_status.setText(_("{ki} sieht sich {n} Standbilder an …", n=len(jobs)), self._claude_permit)
        self._claude_refresh()
        emit = self.bridge.claude.emit

        def work():
            try:
                stills = []
                for t, path, info, src_t in jobs:
                    permit.check()
                    img = clipedit.frame_at(path, src_t, highlights.STILL_H, info, ffmpeg)
                    if img is None:
                        continue
                    for b in keptboxes.on_picture(boxes, first, info):    # always hidden in what is sent – also while „anwenden“ is off
                        img = imageedit.censor_area(img, b, style)
                    stills.append((t, askai.image_block(img, highlights.STILL_SIDE)))
                if not stills:
                    raise _NoStill()
                data = askai.request(permit.need(), highlights.SYSTEM,
                                         highlights.blocks(length, marks, stills, language), highlights.SCHEMA)
                emit(("hl", seq, base, mode, data, None))
            except askai.AskError as e:
                emit(("hl", seq, base, mode, None, e.kind))
            except _NoStill:
                emit(("hl", seq, base, mode, None, "still"))
            except Exception as e:               # only the kind – never a picture or the key
                log.warning("Claude-Highlights: unerwarteter Fehler %s", e.__class__.__name__)
                emit(("hl", seq, base, mode, None, "bad"))
        threading.Thread(target=work, name="claude-highlights", daemon=True).start()

    # ---- 1.42: „Export prüfen“ – stills of the finished cut (the export's crop), every censor box hidden
    def _cut_jobs(self, base) -> list:
        """[(output second, recording path, info, source second)] of the check stills (highlights.check_times)."""
        jobs = []
        for t in highlights.check_times(sequence.duration(base.parts)):
            i, src_t = sequence.source_at(base.parts, t)
            part = base.parts[i] if i is not None else None
            if part is not None:
                jobs.append((t, self._src_path(part), self._src_info(part), src_t))
        return jobs

    def _cut_picture(self, base):
        """A function (path, info, source second, height) → the picture cut to the export's crop, or None – with every censor
        box hidden, also while „anwenden“ is off and outside a box's time (safer to send): there the export shows more, and
        ``export_shows`` says so. FSC-0037: in a montage first fitted into the first recording's picture, as edit_graph does
        it. Safe in a thread."""
        boxes = [list(b) for b in base.boxes]
        style = base.censor_style if base.censor_style in imageedit.CENSOR_STYLES else "pixel"
        crop = tuple(base.crop) if base.crop else None
        ffmpeg, own = self.ffmpeg, self.info
        first = own if any(p.src for p in base.parts) else None              # a montage (clipedit.Edit.montage)

        def picture(path, info, src_t, height):
            img = clipedit.frame_at(path, src_t, height, info, ffmpeg)
            if img is None:
                return None
            for b in keptboxes.on_picture(boxes, own, info):     # always hidden in what is sent – also while „anwenden“ is off
                img = imageedit.censor_area(img, b, style)
            if first is not None:
                from PIL import Image
                spot = clipedit.fitted(info, first, ffmpeg)
                if spot is None:
                    return None
                whole = Image.new("RGB", clipedit.scaled(first, height))
                x0, y0, x1, y1 = imageedit.box_px(spot, whole.size)
                whole.paste(img.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
                img = whole.crop(imageedit.box_px(clipedit.crop_shown(crop, first), whole.size))
            elif crop:                           # the part the export shows
                img = img.crop(imageedit.box_px(crop, img.size))
            return img
        return picture

    @staticmethod
    def _found_at(base, sent, at, box) -> tuple:
        """FSC-0037: a finding (output second, box on the still) → (second, box on the recording's own picture or None). It
        belongs to the nearest of the stills that were ``sent``: with another clip at ``at``, or so far from it that the box
        would not hide what the still shows (round 3: 4), it is where that still is. Only sums, this is the window's
        thread."""
        still = min(sent, key=lambda s: abs(s.at - at))
        clip, src_t = sequence.source_at(base.parts, at)
        if clip != still.clip or abs(src_t - still.src_t) > highlights.CHECK_WINDOW_S:
            at = still.at
        if box is not None:
            box = highlights.uncrop(box, still.crop)
            if still.spot is not None:
                box = highlights.unfit(box, still.spot)
        return at, box

    def claude_check(self):
        if self._claude_busy or self.history is None:
            return
        permit = self._claude_ask_with(pictures=True)
        if permit is None:
            self._claude_refresh()
            return
        base = self._state()
        length = sequence.duration(base.parts)
        jobs = self._cut_jobs(base)
        if not jobs:
            return
        picture = self._cut_picture(base)
        first, ffmpeg = self.info if any(p.src for p in base.parts) else None, self.ffmpeg          # as _cut_picture
        crop = clipedit.crop_shown(base.crop, first) if first is not None else base.crop
        language = i18n.language_name()
        self._claude_talk_over()
        self._claude_seq += 1
        seq = self._claude_seq
        self._claude_busy = True
        self._claude_prop_drop()
        self._highlights_clear()
        self.cl_status.setText(_("{ki} prüft {n} Standbilder des fertigen Schnitts …", n=len(jobs)), self._claude_permit)
        self._claude_refresh()
        emit = self.bridge.claude.emit

        def work():
            try:
                stills, sent = [], []
                for t, path, info, src_t in jobs:
                    permit.check()
                    img = picture(path, info, src_t, highlights.CHECK_H)
                    if img is not None:
                        stills.append((t, askai.image_block(img, highlights.CHECK_SIDE)))
                        spot = clipedit.fitted(info, first, ffmpeg) if first is not None else None      # known by now
                        sent.append(_Still(t, sequence.source_at(base.parts, t)[0], path, src_t, crop, spot))
                if not stills:
                    raise _NoStill()
                data = askai.request(permit.need(), highlights.CHECK_SYSTEM,
                                         highlights.check_blocks(length, stills, language), highlights.CHECK_SCHEMA)
                emit(("ck", seq, base, sent, len(jobs), data, None))
            except askai.AskError as e:
                emit(("ck", seq, base, [], 0, None, e.kind))
            except _NoStill:
                emit(("ck", seq, base, [], 0, None, "still"))
            except Exception as e:               # only the kind – never a picture or the key
                log.warning("Claude-Prüfung: unerwarteter Fehler %s", e.__class__.__name__)
                emit(("ck", seq, base, [], 0, None, "bad"))
        threading.Thread(target=work, name="claude-check", daemon=True).start()

    # ---- 1.43: „Titel & Vorschaubild“ – the check stills; Claude picks one and proposes a title, nothing uploaded
    def claude_thumb(self):
        if self._claude_busy or self.history is None:
            return
        permit = self._claude_ask_with(pictures=True)
        if permit is None:
            self._claude_refresh()
            return
        base = self._state()
        length = sequence.duration(base.parts)
        jobs = self._cut_jobs(base)
        if not jobs:
            return
        picture = self._cut_picture(base)
        language = i18n.language_name()
        self._claude_talk_over()
        self._claude_seq += 1
        seq = self._claude_seq
        self._claude_busy = True
        self._claude_prop_drop()
        self._highlights_clear()
        self.cl_status.setText(_("{ki} sucht unter {n} Standbildern ein Vorschaubild …", n=len(jobs)), self._claude_permit)
        self._claude_refresh()
        emit = self.bridge.claude.emit

        def work():
            try:
                stills, sent = [], []
                for job in jobs:
                    permit.check()
                    img = picture(job[1], job[2], job[3], highlights.CHECK_H)
                    if img is not None:
                        stills.append((job[0], askai.image_block(img, highlights.CHECK_SIDE)))
                        sent.append(job)
                if not stills:
                    raise _NoStill()
                data = askai.request(permit.need(), highlights.THUMB_SYSTEM,
                                         highlights.thumb_blocks(length, stills, language), highlights.THUMB_SCHEMA)
                emit(("th", seq, base, sent, data, None))
            except askai.AskError as e:
                emit(("th", seq, base, [], None, e.kind))
            except _NoStill:
                emit(("th", seq, base, [], None, "still"))
            except Exception as e:               # only the kind – never a picture or the key
                log.warning("Claude-Vorschaubild: unerwarteter Fehler %s", e.__class__.__name__)
                emit(("th", seq, base, [], None, "bad"))
        threading.Thread(target=work, name="claude-thumb", daemon=True).start()

    def _thumb_answer(self, seq, base, sent, data, error):
        self._claude_busy = False
        try:
            if error is not None:
                self.cl_status.setText(_(ERROR_WORDS.get(error, ERROR_WORDS["net"])))
                return
            try:
                summary, title, index = highlights.thumb_parse(data, len(sent))
            except ValueError:
                self.cl_status.setText(_(ERROR_WORDS["bad"]))
                return
            job = sent[index] if index >= 0 else None
            self._thumb = (title, job, base)
            self._claude_rows = askai.Shown(base, self._claude_permit, summary, lambda now: _same_picture(base, now),
                                            result=title or job)
            self.cl_status.setText(summary, self._claude_rows)
            if title:
                btn = ElideButton()
                btn.set_full_text(_("Als Short-Titel: „{title}“", title=title))
                btn.setToolTip(_("Übernimmt den Titel als Titel des Shorts (ein Schritt zum Rückgängigmachen). Für "
                                 "YouTube kopierst du ihn selbst."))
                btn.clicked.connect(self.thumb_take_title)
                self.cl_hl_rows.addWidget(btn)
            if job is not None:
                btn = ElideButton()
                btn.set_full_text(_("Vorschaubild bei {at} speichern", at=clipedit.fmt_pos(job[0])))
                btn.setToolTip(_("Speichert dieses Standbild in voller Grösse als PNG in „Clips“ – zensiert wie im "
                                 "Export, mit dem Titel. Hochgeladen wird nichts."))
                btn.clicked.connect(self.thumb_save)
                self.cl_hl_rows.addWidget(btn)
                if self._claude_rows_hold():             # the time is one of the cut it was asked for
                    self.goto(job[0])
        except Exception:                                # never left on „Claude sucht …“
            self.cl_status.setText(_(ERROR_WORDS["bad"]))
        finally:
            self._claude_refresh()

    def thumb_take_title(self):
        """1.43: Claude's title becomes the short's title – one undo step (the short's own way)."""
        if not self._claude_rows_hold() or not self._thumb or not self._thumb[0]:
            return
        from . import shorts
        spec = self._short_spec()
        spec.title = shorts.clean_text(self._thumb[0])
        self._short_set(spec)
        self.status.setText(_("Short-Titel übernommen."))

    def thumb_save(self):
        """1.43: the picked still in full size as a PNG next to the clips – every censor box hidden and cut like the
        export, the proposed title drawn in the lower part (shorts.text_picture). Saved like a still (_SaveJob,
        the clips list); nothing is uploaded."""
        if not self._claude_rows_hold() or not self._thumb or self._thumb[1] is None or self._box_in_hand():
            return
        title, job, base = self._thumb
        _t, path, info, src_t = job
        # CR-017 (code review): the censor boxes drawn since the proposal count too – every box of either state
        now = self._state()
        boxes = list(base.boxes) + [b for b in now.boxes if b not in base.boxes]
        picture = self._cut_picture(dataclasses.replace(base, boxes=boxes))   # the proposal's crop and look
        try:
            os.makedirs(self.clips_dir, exist_ok=True)
        except OSError as e:
            self.status.setText(_("Clips-Ordner nicht anlegbar: {error}", error=home_masked(e)))
            return
        name = clipedit.NAME_CHARS.sub("", "{} – {}".format(os.path.splitext(os.path.basename(path))[0],
                                                         _("Vorschaubild")))
        out = clipedit.unique_path(self.clips_dir, name, ".png")
        shown = self.info if any(p.src for p in base.parts) else info       # FSC-0037: a montage has the first one's size
        b, height = self.bridge, min(int(getattr(shown, "height", 0) or 1080), 2160)
        from .qt_clip import _SAVES, _SaveJob
        save = _SaveJob(self, out)

        def work():
            ok = False
            try:
                img = picture(path, info, src_t, height)
                if img is not None:
                    import io
                    from . import fsops
                    img = highlights_thumbnail(img, title)
                    buf = io.BytesIO()
                    img.save(buf, "PNG")
                    save.begins()
                    fsops.write_new(out, buf.getvalue())     # CR-017: whole or not at all, never over a file
                    save.done()
                    ok = True
            except Exception:                    # OSError, PIL: a result in any case
                log.exception("Vorschaubild speichern")
            b.still.emit(ok, out)
        save.thread = threading.Thread(target=work, name="clip-thumb", daemon=True)
        _SAVES.append(save)
        save.thread.start()

    def _check_answer(self, seq, base, sent, planned, data, error):
        self._claude_busy = False
        try:
            if error is not None:
                self.cl_status.setText(_(ERROR_WORDS.get(error, ERROR_WORDS["net"])))
                return
            try:
                summary, found = highlights.check_parse(data, sequence.duration(base.parts))
            except ValueError:
                self.cl_status.setText(_(ERROR_WORDS["bad"]))
                return
            said = summary or (_("{ki} hat nichts gefunden, das so nicht geteilt werden sollte.") if not found else "")
            if len(sent) < planned:                      # never as if the whole cut had been looked at
                said = (_("{n} von {m} Standbildern geprüft.", n=len(sent), m=planned) + " " + said).strip()
            spots = [self._found_at(base, sent, at, box) for at, _kind, _why, box in found]
            found = [(at, kind, why, box) for (_at, kind, why, _box), (at, box) in zip(found, spots)]
            self._check_found = [(at, kind, why, box, base) for at, kind, why, box in found]
            self._claude_rows = askai.Shown(base, self._claude_permit, said, lambda now: _nothing_uncovered(base, now),
                                            result=found, note=lambda now: export_shows(base, now))
            self.cl_status.setText(self._claude_rows.words(self._state()), self._claude_rows)
            for i, (at, kind, why, box) in enumerate(found):
                btn = ElideButton()
                text = f"{clipedit.fmt_pos(at)} · {_(CHECK_WORDS[kind])}" + (f" – {why}" if why else "")
                btn.set_full_text(text)
                btn.setToolTip(plain_tip(text + "\n" + (
                    _("Springt hin und schlägt einen Zensurkasten für diese Stelle vor.") if box else _("Springt hin."))))
                btn.setProperty("finding", i)        # a bound method, never a lambda holding the window
                btn.clicked.connect(self._finding_clicked)
                self.cl_hl_rows.addWidget(btn)
        except Exception:                                # never left on „Claude prüft …“
            self.cl_status.setText(_(ERROR_WORDS["bad"]))
        finally:
            self._claude_refresh()

    def _finding_clicked(self):
        n = self.sender().property("finding") if self.sender() is not None else None
        if isinstance(n, int):
            self.finding_pick(n)

    def _found_shown(self) -> bool:
        """Whether the suggested box is a finding's (not one of „Text finden“)."""
        return self.preview.suggest_of is not None and self.preview.suggest_of is self._check_suggest

    def finding_pick(self, n: int):
        """A finding → the playhead there; a name/chat box → a suggested censor box (whole recording picture, for
        CHECK_WINDOW_S around the moment of the recording), taken with „Vorschläge übernehmen“ (one undo step)."""
        found = getattr(self, "_check_found", []) if self._claude_rows_hold() else []
        if not 0 <= n < len(found):
            return
        at, _kind, _why, box, base = found[n]
        self.goto(at)
        if box is None:                                  # another finding's suggestion is not this one's; the user's stay
            if self._found_shown():
                self._claude_boxes_drop("")
            return
        i, src_t = sequence.source_at(base.parts, at)
        if i is None or src_t is None:
            return
        w = highlights.CHECK_WINDOW_S
        self._check_suggest = askai.Shown(base, self._claude_rows.permit, fits=lambda now: _same_picture(base, now))
        self.preview.set_suggest([box + [round(max(0.0, src_t - w), 2), round(src_t + w, 2)]], self._check_suggest,
                                 self._src_path(base.parts[i]))
        if self.mode != "censor":
            self._set_mode("censor")
        self.set_page("censor", back="ai")               # where it is taken, and back to the other findings
        self.status.setText(_("Vorschlag bei {at} – „Vorschläge übernehmen“ verdeckt die Stelle.",
                              at=clipedit.fmt_pos(at)), self.preview.suggest_of)
        self._censor_hint()

    # ---- 1.41.1: „Claude: nur Namen“ – the still with the numbered text boxes, the answer only numbers
    def claude_text_names(self):
        said = self.preview.suggest_of                   # asked again over an answer: about all of the user's own finds, as
        hits = [list(b) for b in (self.preview.suggest if said is None else said.lines)]     # before it (FSC-0040)
        if self._claude_busy or not self.preview.suggest or self._found_shown():     # a finding's is no text box (round 3: 5)
            return
        permit = self._claude_ask_with(pictures=True, line="status")
        if permit is None:
            self._censor_hint()
            return
        i, src_t = sequence.source_at(self.parts, self.pos)
        part = self.parts[i] if i is not None else None
        if part is None:
            return
        path, info, ffmpeg = self._src_path(part), self._src_info(part), self.ffmpeg
        if self.preview.suggest_src not in (None, path):            # FSC-0039: found in another recording's picture
            return
        base = self._state()
        boxes = keptboxes.on_picture(self.preview.boxes, self.info, info)
        style = self._censor_style if self._censor_style in imageedit.CENSOR_STYLES else "pixel"
        self.preview.set_suggest(hits, src=self.preview.suggest_src)
        asked, spot = self.preview.suggest, self._text_spot()     # this list itself: a later search finds a new one
        self._claude_talk_over()
        self._claude_seq += 1
        seq = self._claude_seq
        self._claude_busy = True
        self._claude_refresh()
        self.status.setText(_("{ki} sieht sich {n} Fundstellen an …", n=len(hits)), self._claude_permit)
        self._censor_hint()
        emit = self.bridge.claude.emit

        def work():
            try:
                img = clipedit.frame_at(path, src_t, min(int(getattr(info, "height", 0) or 1080), 1440), info, ffmpeg,
                                        held=part.hold > 0)
                if img is None:
                    raise _NoStill()
                for b in boxes:                  # always hidden in what is sent – also while „anwenden“ is off
                    img = imageedit.censor_area(img, b, style)
                block = askai.image_block(textfind.numbered(img, hits))
                data = askai.request(permit.need(), textfind.SYSTEM, textfind.blocks(len(hits), block), textfind.SCHEMA)
                emit(("tx", seq, asked, base, spot, data, None))
            except askai.AskError as e:
                emit(("tx", seq, asked, base, spot, None, e.kind))
            except _NoStill:
                emit(("tx", seq, asked, base, spot, None, "still"))
            except Exception as e:               # only the kind – never a picture or the key
                log.warning("Claude-Namen: unerwarteter Fehler %s", e.__class__.__name__)
                emit(("tx", seq, asked, base, spot, None, "bad"))
        threading.Thread(target=work, name="claude-names", daemon=True).start()

    def _names_over(self):
        """FSC-0069: the finds go or are taken – a question about them that did not go out yet does not go any more."""
        if self._claude_busy and self._claude_line == "status" and self._claude_permit is not None:
            self._claude_permit.withdraw("closed")

    def _text_names_answer(self, seq, hits, base, spot, data, error):
        self._claude_busy = False
        try:
            if self.preview.suggest is not hits:         # found again, dropped or taken meanwhile: the answer is stale, and
                if self.status.owner is self._claude_permit:                     # only its own waiting goes (Codex 07)
                    self.status.setText("")
                return
            if error is not None:
                self.status.setText(_(ERROR_WORDS.get(error, ERROR_WORDS["net"])))
                return
            if not _same_picture(base, self._state()):   # the user's own finds stay
                self.status.setText(_("Der Schnitt hat sich inzwischen geändert – bitte noch einmal."))
                return
            try:
                keep = textfind.parse(data, len(hits))
            except ValueError:
                self.status.setText(_(ERROR_WORDS["bad"]))
                return
            shown = askai.Shown(base, self._claude_permit, _("{ki} hält keine Fundstelle für einen Namen oder Chat.")
                                if not keep else _("{n} Fundstellen zeigen laut {ki} Namen oder Chat.", n=len(keep)),
                                lambda now: _same_picture(base, now), result=[hits[k] for k in keep], lines=hits)
            shown.spot = spot
            self.preview.set_suggest(shown.result, shown, self.preview.suggest_src)
            self.status.setText(shown.said, shown)
            self._names_follow()
        except Exception:                                # never left on „Claude sieht sich … an“
            self.status.setText(_(ERROR_WORDS["bad"]))
        finally:
            self._claude_refresh()
            self._censor_hint()

    # ---- 1.39.2: „Short vorschlagen“
    def claude_short(self):
        """Stills at the local moments (and marks, and spread over the cut) + the cut and the moments as numbers →
        Claude proposes a whole short as editcommands operations; shown like a wish, taken on „Übernehmen“."""
        if self._claude_busy or self.history is None:
            return
        permit = self._claude_ask_with(pictures=True)
        if permit is None:
            self._claude_refresh()
            return
        base = self._state()
        mode = str(self.mode_box.currentData() or "copy")
        length = sequence.duration(base.parts)
        marks = self._claude_marks()
        found = self._moments_now()
        peaks = [(x + y) / 2 for x, y, *_r in sorted(found, key=lambda m: -m[2])]
        jobs = []
        for t in highlights.still_times(length, marks, peaks):
            i, src_t = sequence.source_at(base.parts, t)
            part = base.parts[i] if i is not None else None
            jobs.append((t, self._src_path(part), self._src_info(part), src_t))
        if not jobs:
            return
        boxes, first = [list(b) for b in base.boxes], self.info
        style = base.censor_style if base.censor_style in imageedit.CENSOR_STYLES else "pixel"
        language = i18n.language_name()
        from . import shorts
        wish = highlights.SHORT_WISH.format(limit=int(min(60, shorts.MAX_S)), language=language)
        text = (editcommands.content(wish, base, mode, marks, stills=True) + "\n\n"
                + moments.facts([(x, y, s, k) for x, y, s, k, *_r in found], length, marks))
        ffmpeg = self.ffmpeg
        self._claude_talk_over()
        self._claude_seq += 1
        seq = self._claude_seq
        self._claude_busy = True
        self._claude_prop_drop()
        self._highlights_clear()
        self.cl_status.setText(_("{ki} baut einen Short aus {n} Standbildern …", n=len(jobs)), self._claude_permit)
        self._claude_refresh()
        emit = self.bridge.claude.emit

        def work():
            try:
                content = [{"type": "text", "text": text}]
                for t, path, info, src_t in jobs:
                    permit.check()
                    img = clipedit.frame_at(path, src_t, highlights.STILL_H, info, ffmpeg)
                    if img is None:
                        continue
                    for b in keptboxes.on_picture(boxes, first, info):    # always hidden in what is sent
                        img = imageedit.censor_area(img, b, style)
                    content += [{"type": "text", "text": f"Still at {round(t, 1):g} s:"},
                                askai.image_block(img, highlights.STILL_SIDE)]
                if len(content) == 1:
                    raise _NoStill()
                emit((seq, base, mode, askai.request(permit.need(), editcommands.SYSTEM, content,
                                                     editcommands.SCHEMA), False))
            except askai.AskError as e:
                emit((seq, base, mode, None, e.kind))
            except _NoStill:
                emit((seq, base, mode, None, "still"))
            except Exception as e:               # only the kind – never a picture or the key
                log.warning("Claude-Short: unerwarteter Fehler %s", e.__class__.__name__)
                emit((seq, base, mode, None, "bad"))
        threading.Thread(target=work, name="claude-short", daemon=True).start()

    def _highlights_clear(self):
        self._hl_found, self._check_found, self._thumb, self._claude_rows = [], [], None, None
        while self.cl_hl_rows.count():
            w = self.cl_hl_rows.takeAt(0).widget()
            if w is not None:
                w.deleteLater()

    def _highlights_answer(self, seq, base, mode, data, error):
        self._claude_busy = False
        try:
            if error is not None:
                self.cl_status.setText(_(ERROR_WORDS.get(error, ERROR_WORDS["net"])))
                return
            length = sequence.duration(base.parts)
            try:
                summary, found = highlights.parse(data, length)
            except ValueError:
                self.cl_status.setText(_(ERROR_WORDS["bad"]))
                return
            said = summary or (_("{ki} hat keine Stelle gefunden, die heraussticht.") if not found else "")
            self._hl_found = [(a, b, why, base, mode) for a, b, why in found]
            self._claude_rows = askai.Shown(base, self._claude_permit, said, result=found)
            self.cl_status.setText(said, self._claude_rows)
            for i, (a, b, why) in enumerate(found):
                btn = ElideButton()                  # a long reason ends in "…" – the inspector keeps its width
                text = f"{clipedit.fmt_pos(a)}–{clipedit.fmt_pos(b)}" + (f" · {why}" if why else "")
                btn.set_full_text(text)
                btn.setToolTip(plain_tip(text + "\n" + _("Schlägt vor, nur diesen Teil zu behalten – erst "
                                                          "„Übernehmen“ ändert den Schnitt.")))
                btn.setProperty("highlight", i)      # a bound method, never a lambda holding the window
                btn.clicked.connect(self._highlight_clicked)
                self.cl_hl_rows.addWidget(btn)
        except Exception:                                # never left on „Claude sieht sich … an“
            self.cl_status.setText(_(ERROR_WORDS["bad"]))
        finally:
            self._claude_refresh()

    def _highlight_clicked(self):
        n = self.sender().property("highlight") if self.sender() is not None else None
        if isinstance(n, int):
            self.highlight_pick(n)

    def highlight_pick(self, n: int):
        """A highlight → the proposal keep(from, to), checked by editcommands.apply like any wish; „Übernehmen“
        takes it as one undo step. A cut changed since the search is not touched."""
        if not self._claude_rows_hold() or not 0 <= n < len(self._hl_found):
            return
        a, b, why, base, mode = self._hl_found[n]
        self._claude_show(base, mode, {"summary": why, "ops": [{"op": "keep", "from": a, "to": b}]}, None,
                          permit=self._claude_rows.permit)

    def claude_take(self):
        self._claude_outdated()
        shown = self._claude_prop
        if shown is None or shown.result is None:
            return
        if self._edit_locked() or self._gesture_active():
            self.cl_status.setText(_("Gerade nicht möglich – erst die laufende Bearbeitung beenden, dann übernehmen."))
            return
        if not shown.on or self._state() != shown.base:
            self.claude_drop()
            self.cl_status.setText(_("Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen."))
            return
        (new, new_mode), old_mode = shown.result, self.mode_box.currentData()
        self._claude_prop_drop()
        if new_mode is not None and new_mode != self.mode_box.currentData():   # 1.28: only an explicit mode step
            self.mode_box.setCurrentIndex(max(0, self.mode_box.findData(new_mode)))
        self._apply(new)
        now = self.mode_box.currentData()
        self._commit(modes=(old_mode, now) if now != old_mode else ())       # one step back with Ctrl+Z, the format too
        self._tpl_source = (shown.base, shown.ops, shown.mode)
        self._templates_refresh()
        self.cl_status.setText(_("Übernommen – Strg+Z macht es rückgängig."))

    def claude_drop(self):
        self._claude_talk = None                         # 1.43.1: a question back is forgotten as well
        self.cl_field.setPlaceholderText(_(WISH_HINT))
        self._claude_prop_drop()
        self.cl_status.setText("")
