"""FSC-0132: the row "Ordner für Farming-Runden" of the settings – what a choice stores, what is refused, and that the page stays whole."""
import os

import pytest

from fogscout import config, fsops, i18n, qt_theme, recroots
import test_own_recording_choice
import test_settings_page
import test_uimodel

app_root, qapp, keep = test_uimodel.app_root, test_settings_page.qapp, test_settings_page.keep
start = test_own_recording_choice.start
KEYS = ("rec_farming_volume", "rec_farming_rel", "rec_farming_folder", "rec_farming_was")


@pytest.fixture
def asked(start, app_root, monkeypatch):
    """The program with a recording folder, what it said, and a folder "Farm" beside it."""
    app = start()
    app.said, app.logged = [], []
    monkeypatch.setattr(app, "_inform", lambda title, text: app.said.append(text))
    monkeypatch.setattr(app, "_log", lambda text, *a: app.logged.append(text))
    monkeypatch.setattr(fsops, "biggest_file", lambda _p: 0)
    for name in ("Farm", "Farm2", "rec/Farming", "rec/Clips", "rec/Clips/x"):
        os.makedirs(app_root / name, exist_ok=True)
    app.at = lambda name: str(app_root / name)
    return app


def _stored(app):
    return {k: app.settings.get(k) for k in KEYS}


def _told(app):
    """What the recorder works with once its thread has seen the choice."""
    test_own_recording_choice._work(app.recorder)
    return app.recorder.cfg


def _shown(app, key):
    w = app._qt_reg["st.more." + key]
    return bool(w.winfo_manager()), str(w.cget("state"))


def test_without_a_choice_the_subfolder_is_said_and_nothing_is_stored(asked):
    assert _stored(asked) == {k: config.DEFAULTS[k] for k in KEYS}
    assert asked.rec_farming_folder_var.get() == "" and not _shown(asked, "rec_farming_back")[0]
    assert not _told(asked).farming.place and "Unterordner" in asked._qt_reg["st.more.rec_farming"]._dbdms_tip()


def test_a_chosen_folder_counts_at_once_and_the_way_back_too(asked):
    asked._rec_farming_chosen(asked.at("Farm"))
    farm = recroots.farming(asked.settings)
    assert os.path.normcase(farm.folder) == os.path.normcase(asked.at("Farm")) and _told(asked).farming.place == farm.place
    assert asked.rec_farming_folder_var.get().replace("\u200b", "") == farm.folder and _shown(asked, "rec_farming_back")[0]
    assert "Unterordner" not in asked._qt_reg["st.more.rec_farming"]._dbdms_tip()
    asked._qt_reg["st.more.rec_farming_back"].invoke()
    assert not _told(asked).farming.place and [s.place for s in _told(asked).former] == [farm.place]     # its rounds stay listed
    assert asked.rec_farming_folder_var.get() == "" and not _shown(asked, "rec_farming_back")[0] and asked.said == []


def test_the_path_is_never_logged(asked):
    asked._rec_farming_chosen(asked.at("Farm"))
    asked._rec_farming_set(None)
    assert asked.logged == ["Ordner für Farming-Runden gewählt.", "Farming-Runden kommen wieder in den Unterordner."]


@pytest.mark.parametrize("name", ["rec", "rec/Farming"])
def test_the_recording_folder_or_its_subfolder_is_no_folder_of_its_own(asked, name):
    asked._rec_farming_chosen(asked.at("Farm"))
    asked._rec_farming_chosen(asked.at(name))
    assert not recroots.farming(asked.settings).place
    assert len(asked.said) == 1 and "schon der normale Ort" in asked.said[0] and os.path.join(asked.at("rec"), "Farming") in os.path.normpath(asked.said[0])


@pytest.mark.parametrize("name", ["rec/Clips", "rec/Clips/x", "."])
def test_one_within_the_other_is_refused_and_said(asked, name):
    asked._rec_farming_chosen(asked.at("Farm"))
    before, log = _stored(asked), list(asked.logged)
    asked._rec_farming_chosen(asked.at(name))
    assert _stored(asked) == before and asked.logged == log and asked.said == [asked.REC_NESTED]


@pytest.mark.parametrize("path", ["", None, "gone"])
def test_no_folder_changes_nothing(asked, path):
    before = _stored(asked)
    asked._rec_farming_chosen(path and asked.at(path))
    assert _stored(asked) == before and asked.said == asked.logged == []


def test_a_drive_that_takes_no_big_files_is_said(asked, monkeypatch):
    monkeypatch.setattr(fsops, "biggest_file", lambda p: 4 * 1024 ** 3 - 1 if p == asked.at("Farm") else 0)
    asked._rec_farming_chosen(asked.at("Farm"))
    assert recroots.farming(asked.settings).place and len(asked.said) == 1 and "FAT32" in asked.said[0]
    asked._rec_farming_chosen(asked.at("Farm2"))
    assert len(asked.said) == 1


def test_the_recording_folder_moved_onto_the_one_for_farming_rounds(asked):
    asked._rec_farming_chosen(asked.at("Farm"))
    asked._rec_folder_chosen(asked.at("Farm"))
    assert os.path.normcase(asked.settings["rec_folder"]) == os.path.normcase(asked.at("Farm"))
    assert not recroots.farming(asked.settings).place and len(asked.said) == 1 and "alle Runden" in asked.said[0]
    assert os.path.normcase(_told(asked).folder) == os.path.normcase(asked.at("Farm")) and not _told(asked).farming.place


@pytest.mark.parametrize("name", ["Farm/in", "."])
def test_the_recording_folder_is_not_put_in_or_around_it(asked, name):
    os.makedirs(asked.at("Farm/in"))
    asked._rec_farming_chosen(asked.at("Farm"))
    before = {k: asked.settings.get(k) for k in ("rec_folder", "rec_rel", "rec_volume", *KEYS)}
    asked._rec_folder_chosen(asked.at(name))
    assert {k: asked.settings.get(k) for k in before} == before and asked.said == [asked.REC_NESTED]


def test_a_former_folder_without_recordings_is_forgotten(asked):
    for name in ("Farm", "Farm2"):
        asked._rec_farming_chosen(asked.at(name))
    asked._rec_farming_set(None)
    farm2, farm = _told(asked).former
    asked._rec_event("others", {"empty": [farm2.place]})
    assert [s.place for s in _told(asked).former] == [farm.place] == [s.place for s in recroots.former(asked.settings)]


def test_the_choice_is_grey_while_they_are_not_kept_apart(asked):
    asked._rec_farming_chosen(asked.at("Farm"))
    asked.rec_farming_var.set(False)
    asked._rec_setting()
    assert _shown(asked, "rec_farming_pick")[1] == _shown(asked, "rec_farming_back")[1] == "disabled"
    assert recroots.farming(asked.settings).place                                 # it is kept for the next time
    asked.rec_farming_var.set(True)
    asked._rec_setting()
    assert _shown(asked, "rec_farming_pick")[1] == "normal"


@pytest.mark.parametrize("language", i18n.CODES)
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_row_is_whole_at_every_width(qapp, keep, zoom, language):
    from PySide6.QtCore import QPoint, QRect
    from PySide6.QtWidgets import QPushButton
    from fogscout import qt_common
    old, spoken = (qt_theme.current_dark(), qt_theme.current_zoom()), i18n.current()
    i18n.set_language(language)
    qt_theme.set_dark(True, zoom)
    try:
        page = test_settings_page._page(keep)
        page.setStyleSheet(qt_theme.stylesheet(True, zoom))
        qt_common.rezoom(page, zoom)
        page.show()
        pick, back, line = (page.controls["st.more.rec_farming_" + k][1] for k in ("pick", "back", "folder"))
        page.areas.show_states({"st.more.rec_farming_back": {"text": i18n._("Zurück zum Unterordner"), "enabled": True},
                                "st.more.rec_farming_pick": {"text": i18n._("Ordner für Farming-Runden wählen …"), "enabled": True},
                                "st.more.rec_farming_folder": {"text": qt_common.soft_wrap("E:\\Aufnahmen\\" + "SehrLangerOrdnername" * 4)}})
        page.areas.tabs.setCurrentWidget(page.areas.bodies["st.tab.rec"])
        for width in (560, 900, 1280, 1366, 1708, 1920, 3440):
            page.resize(round(width * (zoom if width < 700 else 1)), 900)
            for _i in range(3):
                qapp.processEvents()
            page.areas.scroll.ensureWidgetVisible(pick, 0, 200)
            qapp.processEvents()
            for w in (pick, back):
                assert isinstance(w, QPushButton) and w.isVisibleTo(page) and w.text() and w.width() >= w.sizeHint().width(), (width, w.text())
            boxes = [QRect(w.mapTo(page, QPoint(0, 0)), w.size()) for w in (pick, back, line)]
            assert all(0 <= b.left() and b.right() < page.width() for b in boxes) and not any(a.intersects(b) for i, a in enumerate(boxes) for b in boxes[i + 1:]), width
            assert line.isVisibleTo(page) and line.height() >= line.heightForWidth(line.width()), width
    finally:
        i18n.set_language(spoken)
        qt_theme.set_dark(*old)


# ------------------------------------------------------------------ the recording folder of before: parts of an own recording may be left there
def _was(app):
    return [os.path.normcase(row[2]) for row in app.settings.get("rec_own_was")]


def test_the_recording_folder_of_before_is_remembered_only_for_an_own_recording(asked):
    asked.settings.set("rec_own_told", False)
    asked._rec_folder_chosen(asked.at("Farm"))
    assert _was(asked) == [] and _told(asked).own_was == ()
    asked.settings.set("rec_own_told", True)
    asked._rec_folder_chosen(asked.at("Farm2"))
    farm = recroots.spot(asked.at("Farm"))
    assert _was(asked) == [os.path.normcase(farm.folder)] and [s.place for s in _told(asked).own_was] == [farm.place]
    asked._rec_folder_chosen(asked.at("Farm"))                                    # back again: it is the one of now
    assert _was(asked) == [os.path.normcase(asked.at("Farm2"))]


def test_of_many_recording_folders_the_last_ones_are_remembered(asked):
    asked.settings.set("rec_own_told", True)
    names = [f"Rec{i}" for i in range(asked.REC_WAS_KEPT + 3)]
    for name in names:
        os.makedirs(asked.at(name))
        asked._rec_folder_chosen(asked.at(name))
    assert _was(asked) == [os.path.normcase(asked.at(n)) for n in names[-2:-2 - asked.REC_WAS_KEPT:-1]]
