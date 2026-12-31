"""FSC-0080: „Schnell teilen“ – the strip under the player of the clips and recordings tiles, and in place of the two cards
beside the tables: names hidden or not, which sounds, what for. It has no state of its own: the switches are the window's
(qt_clip.ClipWindow), so what plays and what is exported come from one place. The strip writes a file and sends nothing; what
the YouTube upload takes by itself afterwards, when the user has switched it on, is said here (_uploads)."""
from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QVBoxLayout, QWidget

from . import obsrec
from .i18n import N_, _
from .qt_common import TitleRow, _label, drop_sign
from .qt_layouts import FlowRow


COVERS_UPLOADS = N_("Gilt auch für YouTube-Uploads: Survivor-Liste, Name oben in der Mitte und deine Kästen.")      # FSC-0126
ONE_TRACK = N_("Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen).")


class ShareStrip(QFrame):
    def __init__(self, win):
        """Built after the window's save card: the sound switches show what its own ones say."""
        super().__init__()
        self.win, self.again = win, None                     # what was to be done when the question came up
        self.as_card = False                                 # it opened for a question from the card: the same sources as there
        self.setProperty("class", "card")
        self.lay = lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 12)
        lay.setSpacing(8)
        lay.addWidget(TitleRow(_("Schnell teilen")))
        row = FlowRow()
        self.range = _label()
        row.addWidget(self.range)
        win._btn(row, _("Start setzen"), win.set_start, _("Der Clip beginnt am Abspielkopf (Taste I)."))
        win._btn(row, _("Ende setzen"), win.set_end, _("Der Clip endet am Abspielkopf (Taste O)."))
        win._btn(row, _("▶ Clip ansehen"), win.watch_clip,
                 _("Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück."))
        lay.addLayout(row)
        row = FlowRow(spacing=14)
        self.censor = self._check(row, _("Namen zensieren"),
                                  _("Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. "
                                    "Im Bild: ziehen verschiebt, am Rand ziehen ändert die Grösse, Entf entfernt.") + " " + _(COVERS_UPLOADS))
        self.censor.setChecked(win._censor_on)
        self.censor.toggled.connect(win.share_censor)
        self.sources = {}
        for key in obsrec.EVERY_SOURCE:
            box = self.sources[key] = self._check(row, "", "")
            box.toggled.connect(lambda on, k=key: win.mix_boxes[k].setChecked(on))
        self.sound = self._check(row, win.clip_sound.text(), win.clip_sound.toolTip())
        self.sound.toggled.connect(win.clip_sound.setChecked)
        lay.addLayout(row)
        self.hint = _label(_(ONE_TRACK), "dim", True)
        lay.addWidget(self.hint)
        self.question = QWidget()
        ask = QVBoxLayout(self.question)
        ask.setContentsMargins(0, 0, 0, 0)
        ask.addWidget(_label(_("„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert. „Ohne Zensur exportieren“ schaltet es aus, auch für YouTube-Uploads."), wrap=True))
        row = FlowRow()
        win._btn(row, _("Kasten auf die Namen setzen"), win.share_names_box)
        win._btn(row, _("Ohne Zensur exportieren"), self._uncensored)
        ask.addLayout(row)
        self.question.hide()
        lay.addWidget(self.question)
        self.still = QWidget()                               # FSC-0076: what is off may be heard all the same
        ask = QVBoxLayout(self.still)
        ask.setContentsMargins(0, 0, 0, 0)
        self.still_text = _label("", wrap=True)
        ask.addWidget(self.still_text)
        row = FlowRow()
        self.still_btn = win._btn(row, _("Trotzdem exportieren"), self._heard_yes)
        win._btn(row, _("Abbrechen"), self.answered)
        ask.addLayout(row)
        self.still.hide()
        lay.addWidget(self.still)
        self.uploads = _label(_("Der YouTube-Upload ist an: Exporte für YouTube, als Short oder als Datei („Schnell“, „Genau“) "
                                "werden danach hochgeladen. Exporte für Discord und GIFs nicht."), wrap=True)
        lay.addWidget(self.uploads)
        row = self.last = QHBoxLayout()
        self.export_btn = win._btn(row, _("Exportieren"), win._export_menu, "")
        self.export_btn.setObjectName("primary")
        drop_sign(self.export_btn, primary=True)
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

    def offers(self, key: str) -> bool:
        """There is a switch for the source: „Hintergrund“ only when the recording has a sound there (or the card's choice, which
        has one for it all the same, is to be kept: as_card)."""
        win = self.win
        return win.offered(key) and (key != "other" or key in win._sources
                                       and (self.as_card or key not in win._silent and key not in win._absent))

    def _uploads(self):
        on = self.win.uploads_now is not None and bool(self.win.uploads_now())
        self.uploads.setVisible(on)
        self.export_btn.setToolTip(_("Wofür ist der Clip? Die Wahl bestimmt Format und Grösse.") if on else
                                   _("Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts."))

    def showEvent(self, e):
        super().showEvent(e)
        self._uploads()                                      # the page was left, for the settings say

    def sync(self):
        """The switches as the window has them."""
        win = self.win
        for key, box in self.sources.items():
            theirs = win.mix_boxes.get(key)
            if theirs is None:                               # FSC-0099: the PC's sound: no recording here has one
                box.setVisible(False)
                continue
            quiet = QSignalBlocker(box)
            box.setChecked(theirs.isChecked())
            quiet.unblock()
            box.setText(theirs.text())
            box.setToolTip(theirs.toolTip())
            box.setEnabled(theirs.isEnabled())
            box.setVisible(self.offers(key))
        quiet = QSignalBlocker(self.sound)
        self.sound.setChecked(win.clip_sound.isChecked())
        quiet.unblock()
        self.sound.setVisible(win._one_track() or win._muted)
        notes = win.sound_notes()
        self.hint.setText("\n".join(notes) or win.one_track_text())
        self.hint.setVisible(win._one_track() or bool(notes))
        self._uploads()

    def ask(self, again):
        self.answered()
        self.again = again
        self.question.show()

    def ask_heard(self, text, again, yes, tip=""):
        self.answered()
        self.again = again
        self.still_text.setText(text)
        self.still_btn.setText(yes)
        self.still_btn.setToolTip(tip)
        self.still.show()

    def answered(self, *_a):
        self.again = None
        self.question.hide()
        self.still.hide()

    def sound_changed(self):
        """The question about the sound was about another one."""
        if not self.still.isHidden():
            self.answered()

    def _heard_yes(self):
        again = self.again
        self.answered()
        if again is not None and self.win._as_asked():
            again()

    def _uncensored(self):
        """The user's own yes: the switch goes off with it, so that the picture shows what is exported."""
        again = self.again
        if again is not None and not self.win._as_asked():
            self.answered()
            return
        self.censor.setChecked(False)
        if again is not None:
            again()
