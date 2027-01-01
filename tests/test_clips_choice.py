"""FSC-0133: the row "Ordner für Clips" of the settings – what a choice stores, what is refused, and that the page stays whole."""
import os

import pytest

from fogscout import config, i18n, qt_theme, recroots
import test_farming_choice
import test_own_recording_choice
import test_settings_page

app_root, qapp, keep = test_farming_choice.app_root, test_farming_choice.qapp, test_farming_choice.keep
start, asked = test_own_recording_choice.start, test_farming_choice.asked
KEYS = recroots.CLIP_KEYS
_told, _shown = test_farming_choice._told, test_farming_choice._shown


def _stored(app):
    return {k: app.settings.get(k) for k in (*KEYS, *recroots.FARMS, "rec_folder", "rec_rel", "rec_volume")}


def _same(a, b):
    return os.path.normcase(a) == os.path.normcase(b)


def test_without_a_choice_nothing_is_stored(asked):
    assert {k: asked.settings.get(k) for k in KEYS} == {k: config.DEFAULTS[k] for k in KEYS}
    assert asked.rec_clips_folder_var.get() == "" and not _shown(asked, "rec_clips_back")[0] and not _told(asked).clips.place


def test_a_chosen_folder_counts_at_once_and_the_way_back_too(asked):
    asked._rec_clips_chosen(asked.at("Farm"))
    clips = recroots.farming(asked.settings, KEYS)
    assert _same(clips.folder, asked.at("Farm")) and _told(asked).clips.place == clips.place
    assert _same(asked.rec_clips_folder_var.get().replace("\u200b", ""), os.path.join(asked.at("Farm"), "Clips"))     # where they really lie
    assert _shown(asked, "rec_clips_back")[0] and not recroots.farming(asked.settings).place
    asked._qt_reg["st.more.rec_clips_back"].invoke()
    assert not _told(asked).clips.place and [s.place for s in _told(asked).clips_former] == [clips.place]               # they stay listed
    assert asked.rec_clips_folder_var.get() == "" and not _shown(asked, "rec_clips_back")[0] and asked.said == []
    assert asked.logged == ["Ordner für Clips gewählt.", "Clips kommen wieder in den Aufnahmeordner."]                  # no path


def test_a_folder_called_clips_is_taken_as_it_is(asked):
    os.makedirs(asked.at("Farm/Clips"))
    asked._rec_clips_chosen(asked.at("Farm/Clips"))
    assert _same(recroots.farming(asked.settings, KEYS).folder, asked.at("Farm"))


@pytest.mark.parametrize("name", ["rec", "rec/Clips"])
def test_the_recording_folder_or_its_clips_is_no_folder_of_its_own(asked, name):
    asked._rec_clips_chosen(asked.at("Farm"))
    asked._rec_clips_chosen(asked.at(name))
    assert not recroots.farming(asked.settings, KEYS).place
    assert len(asked.said) == 1 and "schon der normale Ort" in asked.said[0] and os.path.join(asked.at("rec"), "Clips") in os.path.normpath(asked.said[0])


def test_the_folder_for_farming_rounds_may_be_the_same(asked):
    asked._rec_farming_chosen(asked.at("Farm"))
    asked._rec_clips_chosen(asked.at("Farm"))
    assert recroots.farming(asked.settings, KEYS).place == recroots.farming(asked.settings).place != "" and asked.said == []


@pytest.mark.parametrize("name", ["rec/Farming", "rec/Clips/x"])
def test_one_elsewhere_in_the_recording_folder_is_refused_and_said(asked, name):
    asked._rec_clips_chosen(asked.at("Farm"))
    before, log = _stored(asked), list(asked.logged)
    asked._rec_clips_chosen(asked.at(name))
    assert _stored(asked) == before and asked.logged == log and len(asked.said) == 1


def test_farming_rounds_are_never_put_where_clips_are_listed(asked):
    for name in ("Farm/Clips", "Farm/Clips/in"):
        os.makedirs(asked.at(name), exist_ok=True)
    asked._rec_clips_chosen(asked.at("Farm"))
    before = _stored(asked)
    asked._rec_farming_chosen(asked.at("Farm/Clips"))
    asked._rec_farming_chosen(asked.at("Farm/Clips/in"))
    asked._rec_folder_chosen(asked.at("Farm/Clips"))
    assert _stored(asked) == before and asked.said == [asked.CLIPS_NESTED] * 3
    asked._rec_clips_set(None)
    asked._rec_farming_chosen(asked.at("Farm/Clips"))                                 # the other way round
    before = _stored(asked)
    asked._rec_clips_chosen(asked.at("Farm"))
    assert _stored(asked) == before and len(asked.said) == 4


def test_the_recording_folder_moved_onto_the_one_for_clips(asked):
    asked._rec_clips_chosen(asked.at("Farm"))
    asked._rec_folder_chosen(asked.at("Farm"))
    assert _same(asked.settings["rec_folder"], asked.at("Farm")) and not _told(asked).clips.place and asked.said == []


def test_the_recording_folder_is_not_put_around_it(asked):
    os.makedirs(asked.at("Farm/in"))
    asked._rec_clips_chosen(asked.at("Farm/in"))
    before = _stored(asked)
    asked._rec_folder_chosen(asked.at("Farm"))
    assert _stored(asked) == before and asked.said == [asked.CLIPS_NESTED]


@pytest.mark.parametrize("path", ["", None, "gone"])
def test_no_folder_changes_nothing(asked, path):
    before = _stored(asked)
    asked._rec_clips_chosen(path and asked.at(path))
    assert _stored(asked) == before and asked.said == asked.logged == []


@pytest.mark.parametrize("language", i18n.CODES)
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_row_is_whole_at_every_width(qapp, keep, zoom, language):
    from PySide6.QtCore import QPoint, QRect
    from fogscout import qt_common
    old, spoken = (qt_theme.current_dark(), qt_theme.current_zoom()), i18n.current()
    i18n.set_language(language)
    qt_theme.set_dark(True, zoom)
    try:
        page = test_settings_page._page(keep)
        page.setStyleSheet(qt_theme.stylesheet(True, zoom))
        qt_common.rezoom(page, zoom)
        page.show()
        pick, back, line = (page.controls["st.more.rec_clips_" + k][1] for k in ("pick", "back", "folder"))
        page.areas.show_states({"st.more.rec_clips_back": {"text": i18n._("Zurück zum Aufnahmeordner"), "enabled": True},
                                "st.more.rec_clips_pick": {"text": i18n._("Ordner für Clips wählen …"), "enabled": True},
                                "st.more.rec_clips_folder": {"text": qt_common.soft_wrap("E:\\Aufnahmen\\" + "SehrLangerOrdnername" * 4 + "\\Clips")}})
        page.areas.tabs.setCurrentWidget(page.areas.bodies["st.tab.rec"])
        for width in (560, 900, 1280, 1366, 1708, 1920, 3440):
            page.resize(round(width * (zoom if width < 700 else 1)), 900)
            for _i in range(3):
                qapp.processEvents()
            page.areas.scroll.ensureWidgetVisible(pick, 0, 200)
            qapp.processEvents()
            for w in (pick, back):
                assert w.isVisibleTo(page) and w.text() and w.width() >= w.sizeHint().width(), (width, w.text())
            boxes = [QRect(w.mapTo(page, QPoint(0, 0)), w.size()) for w in (pick, back, line)]
            assert all(0 <= b.left() and b.right() < page.width() for b in boxes) and not any(a.intersects(b) for i, a in enumerate(boxes) for b in boxes[i + 1:]), width
            assert line.isVisibleTo(page) and line.height() >= line.heightForWidth(line.width()), width
    finally:
        i18n.set_language(spoken)
        qt_theme.set_dark(*old)
