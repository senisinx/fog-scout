"""FSC-0080: „Schnell teilen“ – the strip under the player of the clips and recordings tiles, and in place of the two cards
beside the tables: names hidden or not, which sounds, what for. It has no state of its own: the switches are the window's
(qt_clip.ClipWindow), so what plays and what is exported come from one place. Nothing is sent, the file is written."""
from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from . import obsrec
from .i18n import _
from .qt_common import TitleRow
from .qt_layouts import FlowRow


class ShareStrip(QFrame):
    def __init__(self, win):
        """Built after the window's save card: the sound switches show what its own ones say."""
        super().__init__()
        self.win, self.purpose = win, None                   # what was to be exported when the question came up
        self.setProperty("class", "card")
        self.lay = lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 12)
        lay.setSpacing(8)
        lay.addWidget(TitleRow(_("Schnell teilen")))
        row = FlowRow()
        self.range = QLabel("")
        row.addWidget(self.range)
        win._btn(row, _("Start setzen"), win.set_start, _("Der Clip beginnt am Abspielkopf (Taste I)."))
        win._btn(row, _("Ende setzen"), win.set_end, _("Der Clip endet am Abspielkopf (Taste O)."))
        win._btn(row, _("▶ Clip ansehen"), win.watch_clip,
                 _("Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück."))
        lay.addLayout(row)
        row = FlowRow(spacing=14)
        self.censor = self._check(row, _("Namen zensieren"),
                                  _("Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. "
                                    "Im Bild: ziehen verschiebt, die Ecke unten rechts ändert die Grösse, Entf entfernt."))
        self.censor.setChecked(win._censor_on)
        self.censor.toggled.connect(win.share_censor)
        self.sources = {}
        for key in obsrec.SOURCES:
            box = self.sources[key] = self._check(row, "", "")
            box.toggled.connect(win.mix_boxes[key].setChecked)
        self.sound = self._check(row, _("Ton"), _("Aus = der Clip hat keinen Ton."))
        self.sound.setChecked(True)
        self.sound.toggled.connect(lambda _on: win.sound_changed())
        lay.addLayout(row)
        self.hint = QLabel(_("Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen)."))
        self.hint.setProperty("class", "dim")
        self.hint.setWordWrap(True)
        lay.addWidget(self.hint)
        self.question = QWidget()
        ask = QVBoxLayout(self.question)
        ask.setContentsMargins(0, 0, 0, 0)
        text = QLabel(_("„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert."))
        text.setWordWrap(True)
        ask.addWidget(text)
        row = FlowRow()
        win._btn(row, _("Kasten auf die Namen setzen"), win.share_names_box)
        win._btn(row, _("Ohne Zensur exportieren"), self._uncensored)
        ask.addLayout(row)
        self.question.hide()
        lay.addWidget(self.question)
        row = self.last = QHBoxLayout()
        self.export_btn = win._btn(row, _("Exportieren") + " ▾", win._export_menu,
                                   _("Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts."))
        self.export_btn.setObjectName("primary")
        self.show_btn = win._btn(row, _("Im Explorer zeigen"), win._show_saved, _("Zeigt den zuletzt gespeicherten Clip im Explorer."))
        self.show_btn.setEnabled(False)
        lay.addLayout(row)
        self.sync()

    @staticmethod
    def _check(row, text, tip):
        box = QCheckBox(text)
        box.setFocusPolicy(Qt.NoFocus)
        box.setToolTip(tip)
        row.addWidget(box)
        return box

    def sync(self):
        """The switches as the window has them. „Hintergrund“ only when the recording has a sound there."""
        win = self.win
        for key, box in self.sources.items():
            theirs = win.mix_boxes[key]
            quiet = QSignalBlocker(box)
            box.setChecked(theirs.isChecked())
            quiet.unblock()
            box.setText(theirs.text())
            box.setToolTip(theirs.toolTip())
            box.setEnabled(theirs.isEnabled())
            box.setVisible(bool(win._sources) and (key != "other" or key in win._sources and key not in win._silent
                                                   and key not in win._absent))
        one = not win._sources and win.info.audio_tracks > 0
        self.sound.setVisible(one)
        self.hint.setVisible(one)

    def ask(self, purpose):
        self.purpose = purpose
        self.question.show()

    def answered(self):
        self.purpose = None
        self.question.hide()

    def _uncensored(self):
        """The user's own yes: the switch goes off with it, so that the picture shows what is exported."""
        purpose = self.purpose
        self.censor.setChecked(False)
        if purpose is not None:
            self.win.export_for(purpose)
