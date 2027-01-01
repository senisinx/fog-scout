"""FSC-0118: the page "Einstellungen" – eight areas, rows, "auf Standard" per row, "n geändert" and the board."""
import time

import pytest

import test_qt
import test_uimodel
from fogscout import config, i18n, qt_theme, recindex, settingspec, settingstate

keep, qapp, app_root = test_qt.keep, test_qt.qapp, test_uimodel.app_root       # their fixtures

# every key the page showed before it was made anew: none of them may get lost
BEFORE = {
    "det.lang.": """
        de en es es-MX fr it ja ko pl pt-BR ru tr zh-Hans zh-Hant""",
    "": """
        det.lang_auto st.about st.autostart st.autostart_info st.banner_missed_notify st.bp_cap_notify st.card_hint st.card_reset st.contact
        st.contact.copy st.contact.discord st.contact.github st.contact.said st.contact.text st.dark st.dark.label st.det_auto st.det_hide
        st.det_hide_hint st.det_hud st.det_hud_hint st.det_menu st.det_menu_hint st.det_rate st.det_score st.det_score_hint st.det_tech st.det_wgc
        st.det_wgc_hint st.detect st.hk_defaults st.hk_status st.hotkeys st.lang st.lang.label st.lang_note st.langs st.link.claude st.link.claude.go
        st.link.obs st.link.obs.go st.link.spotify st.link.spotify.go st.link.youtube st.link.youtube.go st.links st.lobby_notify st.lobby_remind
        st.look st.notify st.notify_background_only st.notify_test st.notify_text st.official_remind st.own_files st.rec.cleanup st.rec.clips st.rec.picture
        st.rec.sound st.rec.when st.rec.with_obs st.rec.with_own st.session_notify st.setup_again st.start st.swatches st.tab.about st.tab.data
        st.tab.detect st.tab.general st.tab.hotkeys st.tab.links st.tab.rec st.table st.tray st.upd_apply st.upd_btn st.upd_status st.update
        st.update_mode st.update_mode.label st.update_note st.updates st.version st.zoom st.zoom.label""",
    "st.hk.": """
        bigger bigger.label chase_reset chase_reset.label chase_swap chase_swap.label chase_toggle chase_toggle.label edit_position
        edit_position.label mark_clip mark_clip.label next_floor next_floor.label next_map next_map.label next_variant next_variant.label prev_map
        prev_map.label record_pause record_pause.label record_toggle record_toggle.label reject_map reject_map.label rotate_map rotate_map.label
        scan_now scan_now.label smaller smaller.label streak_loss streak_loss.label streak_win streak_win.label timer_1 timer_1.label timer_2
        timer_2.label timer_3 timer_3.label timer_4 timer_4.label timer_clear timer_clear.label toggle_overlay toggle_overlay.label""",
    "st.more.": """
        aliases aliases_clear archive backup backup_hint cl_billing cl_clear cl_cost cl_editor cl_frame cl_image cl_key cl_key.label cl_keys cl_model
        cl_model.label cl_needs cl_newer cl_on cl_privacy cl_service cl_service.hint cl_service.label cl_stats cl_status cl_test cl_text claude
        clear_hist dir export farm_cross farm_opp farm_region farm_region.label farm_text farming import maps_dir obs obs_status off_check
        off_check.label off_notify off_open off_sum off_text official own rec rec_audio rec_audio_dbd rec_audio_desktop rec_audio_discord
        rec_audio_mic rec_autosave rec_buffer rec_clip rec_clip_dbd rec_clip_discord rec_clip_mic rec_clip_notify rec_clip_other rec_clip_src.label
        rec_dir rec_early rec_farming rec_farming_days rec_farming_days.label rec_ffmpeg rec_folder rec_instant rec_limit rec_limit.label
        rec_link_hint rec_merge rec_obs_start rec_on rec_ov_charts rec_ov_duel rec_ov_hint rec_ov_hud rec_ov_loadouts rec_ov_map rec_ov_music
        rec_ov_text rec_ov_timers rec_ov_today rec_overlay rec_own_clip_pc rec_own_discord rec_own_hint rec_own_mic rec_own_pc rec_own_picture
        rec_port rec_port.label rec_pre rec_pw rec_pw.label rec_scene_lobby rec_scene_lobby.label rec_scene_match rec_scene_match.label rec_scenes
        rec_scenes_hint rec_source rec_source.label rec_source_hint rec_status rec_tail rec_tail.label rec_test rec_text rec_tracks rec_tracks_hint
        rec_window resave reset_all restore script selftest selftest_state sp_dash sp_id sp_id.label sp_login sp_logout sp_on sp_status sp_text
        spotify structure youtube yt_console yt_elsewhere yt_file yt_id yt_id.label yt_login yt_logout yt_on yt_pl_clip yt_pl_clip.label yt_pl_load
        yt_pl_on yt_pl_round yt_pl_round.label yt_privacy yt_privacy.label yt_secret yt_secret.label yt_sound yt_status yt_text yt_voices""",
}

SETS = ("check", "combo", "slider", "entry", "button", "hotkey", "swatches")


def _page(keep, posted=None):                         
    from fogscout import qt_window
    return keep(qt_window.FormPage(lambda a, arg=None: posted.append((a, arg)) if posted is not None else None, "Einstellungen",
                                   qt_window.SPECS["settings"], "settings"))


# ---------------------------------------------------------------- nothing is lost
def test_every_setting_of_before_is_on_the_page():
    from fogscout import qt_window
    before = {p + k for p, keys in BEFORE.items() for k in keys.split()}
    assert len(before) == 304
    assert before - qt_window.page_keys("settings") == set()


def test_every_setting_is_two_clicks_away(qapp, keep):
    """One click for the area, at most one for what is folded below a row."""
    from fogscout import qt_window
    page = _page(keep)
    kinds = {k: c[0] for k, c in page.controls.items()}
    far = {k: len(qt_window._folds_of(c[1])) for k, c in page.controls.items() if c[0] in SETS and len(qt_window._folds_of(c[1])) > 1}
    assert far == {} and sum(kind in SETS for kind in kinds.values()) > 130
    lost = [k for k, c in page.controls.items() if c[0] in SETS and not qt_window._tab_of(c[1])]
    assert lost == []


def test_a_row_has_one_id_and_every_default_belongs_to_a_row():
    ids = [settingspec.row_id(item) for _area, item in settingspec.rows(settingspec.SPEC)]
    assert len(ids) == len(set(ids))
    shown = set(settingspec.keys([g for _f, _t, groups in settingspec.SPEC[0][1] for g in groups]))
    assert set(settingstate.CHECKS) <= shown and set(settingstate.COMBOS) <= shown
    assert all(set(ticks) <= shown for _own, ticks in settingstate.TOGETHER.values())
    assert {n for n in settingstate.CHECKS.values() if n} | {n for n, _l in settingstate.COMBOS.values()} <= set(config.DEFAULTS)


# ---------------------------------------------------------------- never a password
def test_no_secret_folder_or_consent_can_be_changed_back():
    names = {n for n in settingstate.CHECKS.values() if n} | {n for n, _l in settingstate.COMBOS.values()}
    assert not names & set(config.SECRET_KEYS)
    never = ("rec_folder", "rec_port", "rec_pw", "rec_password", "spotify_client_id", "youtube_client_id", "youtube_on", "claude_on", "claude_stats",
             "claude_editor", "claude_frame", "claude_image", "rec_own_told", "rec_voices_told", "rec_scene_lobby", "rec_scene_match")
    assert not names & set(never)
    entries = {c[1] for _a, item in settingspec.rows(settingspec.SPEC) for c in item[3]["c"] if c[0] == "entry"}
    assert not entries & (set(settingstate.CHECKS) | set(settingstate.COMBOS))


# ---------------------------------------------------------------- how it stands, worked out
def test_the_last_recording_is_told_from_the_index_alone():
    assert settingstate.last_recording([]) is None
    old = recindex.Recording(t=1000.0, file="a.mkv", label="Coal Tower", end=1300.0, size=5)
    new = recindex.Recording(t=2000.0, file="b.mkv", label="Ormond Lake Mine", end=2640.0, pre_s=12.0, size=2 * 1024 ** 3,
                             marks=[4.0, 400.0, 99999.0, "x"], extra={"tracks": 0b1111})
    last = settingstate.last_recording([new, old])
    assert last["name"] == "Ormond Lake Mine" and last["seconds"] == 652 and last["marks"] == (4.0, 400.0) and last["pre"] == 12
    assert last["tracks"] and all(isinstance(t, str) for t in last["tracks"])
    assert settingstate.last_recording([recindex.Recording(t=1.0, file="c.mkv", label="", end=0.0)])["seconds"] == 0
    odd = settingstate.last_recording([recindex.Recording(t=1.0, file="c.mkv", label="", end=9.0, extra={"tracks": "odd"})])
    assert odd["tracks"] == ()                                  # nothing made up


def test_sizes_and_days_read_alike():
    g = 1024 ** 3
    assert [settingstate.size_words(n) for n in (1.9 * g, 188 * g, 0.5 * g, 1100 * g)] == ["2 GB", "188 GB", "512 MB", "1.07 TB"]
    now = time.mktime((2026, 12, 31, 12, 0, 0, 0, 0, -1))
    assert settingstate.day_words(now - 3600, now=now) == "heute, 11:00"
    assert settingstate.day_words(now - 86400, now=now) == "gestern, 12:00"
    assert settingstate.day_words(now - 10 * 86400, clock=False, now=now) == "21.12."


def test_the_hotkeys_are_counted():
    keys = dict.fromkeys(config.DEFAULTS["hotkeys"], "")
    first, second, third = list(keys)[:3]
    f = settingstate.hotkey_facts({**keys, first: "f8", second: "f8", third: "ctrl+alt+m"})
    assert (f["used"], f["free"], f["double"]) == (3, f["total"] - 3, 1) and f["combos"] == ("ctrl+alt+m", "f8") and f["front"] == 2


# ---------------------------------------------------------------- the page
def _facts(**more):
    return {"words": {}, "last": {}, "areas": {}, "changed": [], "disk": None, "board": {}, **more}


def test_back_to_the_default_sends_what_a_click_sends(qapp, keep):
    posted = []
    page = _page(keep, posted)
    page.show_states({"st.tray": {"text": "Beim Minimieren in den Infobereich", "value": True, "visible": True}})
    page.controls["st.tray"][1].click()
    clicked = posted[-1]
    page.areas.show_facts(_facts(changed=[settingstate.Change("st.tray", "st.tab.general", "x", "Aus", "Ein", (("act", ("st.tray", False)),)),
                                          settingstate.Change("st.zoom", "st.tab.general", "y", "100%", "150%", ())]))
    row = page.areas.rows["st.tray"]
    assert row.back.isVisibleTo(row) and "Aus" in row.back.toolTip()
    row.back.click()
    assert posted[-1] == clicked == ("act", ("st.tray", False))
    n = len(posted)
    page.areas.reset("st.zoom")                                 # cannot be set right now: nothing is sent
    page.areas.reset("st.more.rec_on")                          # nor for one that is as at the start
    assert len(posted) == n
    page.areas.show_facts(_facts())
    assert not row.back.isVisibleTo(row)


def test_its_own_search_shows_the_rows_that_fit_and_what_leads_elsewhere_ends_it(qapp, keep):
    page = _page(keep)
    page.resize(1300, 900)
    page.show()
    areas = page.areas
    page.show_states({"st.more.rec_audio_mic": {"text": "Mikrofon", "value": False, "visible": True}})
    seen = lambda: {k for k, r in areas.rows.items() if r.isVisibleTo(areas)}        # noqa: E731
    all_there = seen()
    areas.find.setText("overlay video")
    found = seen()
    assert "st.more.rec_overlay" in found and len(found) < 5 and "st.tray" not in found
    areas.find.setText("mikrofon")                              # only what is folded below says it: opened
    assert areas.rows["st.more.rec_audio"].opened and page.controls["st.more.rec_audio_mic"][1].isVisibleTo(areas)
    areas.find.setText("gibt es nicht")
    assert seen() == set()
    areas.reach(page.controls["st.tray"][1])                    # the window's search leads there
    areas.tabs.setCurrentWidget(areas.bodies["st.tab.general"])
    qapp.processEvents()
    assert areas.find.text() == "" and seen() == all_there and not areas.rows["st.more.rec_audio"].opened
    areas.show_facts(_facts(changed=[settingstate.Change("st.tray", "st.tab.general", "x", "Aus", "Ein", (("act", ("st.tray", False)),))]))
    areas.changed_btn.click()
    assert seen() == {"st.tray"} and "1" in areas.changed_btn.text()
    areas.changed_btn.click()
    assert seen() == all_there


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_board_stands_only_where_there_is_room(qapp, keep, zoom):
    """Only beside "Aufnahmen" and "Hotkeys"; the rows keep their full width, at every width of the window."""
    from fogscout import qt_common, qt_settings, qt_window
    old = qt_theme.current_dark(), qt_theme.current_zoom()
    qt_theme.set_dark(True, zoom)
    try:
        page = _page(keep)
        page.setStyleSheet(qt_theme.stylesheet(True, zoom))
        qt_common.rezoom(page, zoom)
        page.show()
        areas = page.areas
        areas.show_facts(_facts(board={"st.tab.rec": {"last": None, "rows": ()}, "st.tab.hotkeys": {"combos": ("f8",), "rows": (("Belegt", "1"),)}}))
        had = set()
        for i in range(areas.tabs.count()):
            areas.tabs.setCurrentIndex(i)
            for width in range(560, 3300, 137):
                page.resize(width, 900)
                qapp.processEvents()
                board = areas.board_scroll
                on = board.isVisibleTo(areas)
                assert not on or areas.area() in settingspec.PANEL_AREAS
                if on:
                    had.add(areas.area())
                    assert board.geometry().right() < areas.width() + 1 and areas.scroll.geometry().right() < board.geometry().left() + 1
                    assert areas.scroll.width() >= qt_settings.BOARD_FROM * zoom - 1 and board.widget().minimumSizeHint().width() <= board.width()
        assert had == set(settingspec.PANEL_AREAS)
        page.resize(3300, 900)
        page.resize(1000, 900)
        qapp.processEvents()
        assert not areas.board_scroll.isVisibleTo(areas)
    finally:
        qt_theme.set_dark(*old)
        assert qt_window.PAGES


@pytest.mark.parametrize("language", i18n.CODES)
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_heading_is_whole_beside_the_search_field(qapp, keep, zoom, language):
    from PySide6.QtCore import QPoint, QRect
    from fogscout import qt_common, qt_rows
    old, spoken = (qt_theme.current_dark(), qt_theme.current_zoom()), i18n.current()
    i18n.set_language(language)
    qt_theme.set_dark(True, zoom)
    try:
        page = _page(keep)
        page.setStyleSheet(qt_theme.stylesheet(True, zoom))
        qt_common.rezoom(page, zoom)
        page.show()
        areas = page.areas
        areas.show_facts(_facts(changed=[settingstate.Change(rid, "st.tab.general", "x", "Aus", "Ein", ()) for rid in list(areas.rows)[:12]]))
        for i in range(areas.tabs.count()):
            areas.tabs.setCurrentIndex(i)
            for width in (560, 673, 900, 1070, 1130, 1280, 1500, 1708, 3440):
                page.resize(round(width * (zoom if width < 700 else 1)), 900)
                qapp.processEvents()
                head = areas.head2 if areas.head2.isVisible() else areas.head
                assert head.title.width() >= head.title.sizeHint().width(), (areas.area(), width)
                assert not areas.find.isVisible() or areas.find.width() >= 110 * zoom
                if head.small:
                    continue
                # a title as wide as its column (another font): the search field and the button stand below it, over nothing
                short = head.title.text()
                while head.title.sizeHint().width() < head.width() - 2 * qt_rows.px(qt_rows.EDGE) - 20 * zoom:
                    head.title.setText(head.title.text() + "i")
                areas._place_heads()
                qapp.processEvents()
                title = QRect(head.title.mapTo(areas, QPoint(0, 0)), head.title.size())
                words = QRect(head.words.mapTo(areas, QPoint(0, 0)), head.words.size())
                tools = [w for w in (areas.find, areas.changed_btn) if w.isVisible()]
                for w in tools:
                    at = QRect(w.mapTo(areas, QPoint(0, 0)), w.size())
                    assert not at.intersects(title) and not at.intersects(words), (areas.area(), width)
                    assert at.bottom() < areas.scroll.mapTo(areas, QPoint(0, 0)).y() and w.width() >= 110 * zoom or w is areas.changed_btn
                assert head.title.width() >= head.title.sizeHint().width(), (areas.area(), width)
                head.title.setText(short)
                areas._place_heads()
    finally:
        i18n.set_language(spoken)
        qt_theme.set_dark(*old)


@pytest.mark.parametrize("dark, oled, theme, own", [
    (True, False, "", ""), (True, True, "", ""), (False, False, "", ""), (True, False, "table", ""), (True, False, "custom", "#3a6df0"),
    (False, False, "custom", "#ffe000")])
def test_the_words_of_the_rows_can_be_read_in_every_theme(dark, oled, theme, own):
    before = (qt_theme._theme, qt_theme._oled, qt_theme._custom)
    try:
        qt_theme.set_theme(theme or "gold", oled, own or None)
        c = qt_theme.colours(dark)
    finally:
        qt_theme._theme, qt_theme._oled, qt_theme._custom = before
    fine = qt_theme.fine(c)
    for bg in (c["bg"], fine["row_sel"], fine["row_hover"], fine["cap"]):
        for fg in ("fg", "dim"):
            assert qt_theme.contrast(c[fg], bg) >= 4.5, (fg, bg)
    assert qt_theme.contrast(fine["knob"], fine["switch"]) >= 4.5                    # the words of a chosen part stand on it too


@pytest.mark.parametrize("dark, oled", [(True, False), (True, True), (False, False)])
def test_what_is_on_has_the_accent_and_what_is_off_is_empty_in_every_theme(qapp, dark, oled):
    """FSC-0123 (user: "man sieht schlecht was an und aus ist durch die graue Farbe")."""
    from fogscout import qt_rows
    from PySide6.QtGui import QColor
    before = (qt_theme._theme, qt_theme._oled, qt_theme._custom, qt_theme.current_dark(), qt_theme.current_zoom())

    def colours_of(w, on):
        w.setChecked(on)
        w.resize(w.sizeHint())
        img = w.grab().toImage()
        return {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())}
    try:
        for theme in qt_theme.THEMES:
            for own in (qt_theme.SWATCHES if theme == "custom" else (None,)):
                qt_theme.set_theme(theme, oled, own)
                qt_theme.set_dark(dark, 1.0)
                t = qt_rows.tones()
                for back in ("bg", "card", "row_hover", "row_sel"):
                    assert qt_theme.contrast(t["switch"], t[back]) >= 3, (theme, own, back)
                for back in ("bg", "card"):
                    assert qt_theme.contrast(t["handle"], t[back]) >= 3, (theme, own, back)
                assert t["switch"] == t["accent"]
                accent = QColor(t["accent"]).name()
                for made in (lambda: qt_rows.QuietSwitch("x"), qt_rows.TickButton):
                    on, off = made(), made()
                    assert accent in colours_of(on, True) and accent not in colours_of(off, False), (theme, own)
                rule = next(r for r in qt_theme.stylesheet(dark).split("}") if '"segpart"]:checked' in r)
                assert f"background: {t['accent']}" in rule and f"color: {t['on_accent']}" in rule
    finally:
        qt_theme._theme, qt_theme._oled, qt_theme._custom = before[:3]
        qt_theme.set_dark(*before[3:])


# ---------------------------------------------------------------- the whole program
@pytest.fixture
def program(app_root):                                
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app.qt.show_page("settings")
    app._qt_refresh(force=True)
    yield app
    if app._qt_question is not None:
        app._qt_answer(False)
    app.quit()


def _states(app):
    from fogscout.app_qt import ui_state
    from fogscout.qt_window import page_keys
    return {k: ui_state(app._qt_reg[k]) for k in page_keys("settings") if k in app._qt_reg}


def _go(app, *acts):
    for kind, args in acts:
        app._qt_event(kind, args)
    app._drain_events()
    app._qt_refresh(force=True)


def test_a_new_program_has_changed_nothing(program):
    assert settingstate.changes(program, _states(program)) == []


def test_every_change_is_listed_and_goes_back(program):
    app = program
    areas = app.qt._page("settings").areas
    tried = 0
    for key in [*settingstate.CHECKS, *settingstate.COMBOS]:
        state = _states(app).get(key)
        if key in ("st.autostart", "st.lang") or not state or not state.get("visible", True) or not state.get("enabled", True):
            continue                                            # (the system's own start list; a language starts the program anew)
        before = state["value"]
        other = (not before) if key in settingstate.CHECKS else next(v for v in state["values"] if v != before)
        _go(app, ("act", (key, other)))
        if app._qt_question is not None:                        # what it means is asked first, as ever
            app._qt_answer(True)
            _go(app)
        ids = {c.id: c for c in areas._facts["changed"]}
        rid = next((r for r, (own, ticks) in settingstate.TOGETHER.items() if key == own or key in ticks), key)
        rid = "st.more.rec_instant" if key == "st.more.rec_clip" else rid
        if rid not in ids:                                      # a sound without the switch above it does not count
            assert rid in settingstate.TOGETHER, key
            _go(app, ("act", (key, before)))
            continue
        areas.reset(rid)
        _go(app)
        if app._qt_question is not None:
            app._qt_answer(True)
            _go(app)
        assert _states(app)[key]["value"] == before, key
        tried += 1
    assert tried > 30 and settingstate.changes(app, _states(app)) == []


def test_keys_looks_languages_and_elements_go_back_too(program):
    app = program
    areas = app.qt._page("settings").areas
    first = dict(app.settings["hotkeys"]), list(app.settings["languages"]), app.settings["rec_overlay_off"]
    app._hk_set("toggle_overlay", "ctrl+alt+f9")
    _go(app, ("act", ("st.dark", _states(app)["st.dark"]["values"][-1])))
    _go(app, ("act", ("st.det_rate", 1)), ("act", ("det.lang.fr", True)))
    _go(app, ("act", ("st.more.rec_on", True)))
    if app._qt_question is not None:
        app._qt_answer(True)
    for key in ("st.more.rec_window", "st.more.rec_overlay"):    # each needs the one before it
        _go(app, ("act", (key, True)))
    _go(app, ("act", ("st.more.rec_ov_music", False)))
    ids = [c.id for c in areas._facts["changed"]]
    assert {"st.hk.toggle_overlay", "st.dark", "st.det_rate", "languages", "st.more.rec_on", "st.more.rec_overlay"} <= set(ids)
    for rid in reversed(ids):                                   # (what needs another one first, while that is still on)
        areas.reset(rid)
        _go(app)
        if app._qt_question is not None:
            app._qt_answer(True)
            _go(app)
    assert settingstate.changes(app, _states(app)) == []
    assert (dict(app.settings["hotkeys"]), list(app.settings["languages"])) == first[:2]


def test_going_back_asks_what_a_click_asks(program):
    """Whoever records is changed back the same way the choice does it – with its question, if it has one."""
    app = program
    asked = []
    real, app._ask = app._ask, lambda *a, **k: asked.append(a[0]) or real(*a, **k)
    key = "st.more.rec_source"
    values = _states(app)[key]["values"]
    default = settingstate.default_choice(app, key)
    other = next(v for v in values if v != default)
    counts = []
    for pick in (lambda: _go(app, ("act", (key, default))), lambda: app.qt._page("settings").areas.reset(key)):
        _go(app, ("act", (key, other)))
        if app._qt_question is not None:
            app._qt_answer(True)
            _go(app)
        assert _states(app)[key]["value"] == other
        n = len(asked)
        pick()
        _go(app)
        counts.append(asked[n:])
        if app._qt_question is not None:
            app._qt_answer(True)
            _go(app)
        assert _states(app)[key]["value"] == default
    assert counts[0] == counts[1]


def test_what_is_changed_never_shows_a_secret(program):
    app = program
    for name in config.SECRET_KEYS:
        app.settings.set(name, "GEHEIM-" + name)
    app._qt_refresh(force=True)
    assert "GEHEIM" not in repr(app._settings_facts(_states(app)))


def test_the_page_reads_no_recording(program, monkeypatch):
    """The board tells the newest recording from the index in memory: no file is opened, no ffmpeg runs."""
    import subprocess
    app = program
    now = time.time() - 3600
    rec = recindex.Recording(t=now, file="x.mkv", label="Ormond Lake Mine", end=now + 600, size=10 ** 9, marks=[30.0], extra={"tracks": 0b11})
    monkeypatch.setattr(app, "_rec_index", lambda folder: ([rec], {rec.t: rec}))
    app.settings.set("rec_folder", "Z:\\nicht da")
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: pytest.fail("a program was started"))
    facts = app._settings_facts(_states(app))
    assert facts["board"]["st.tab.rec"]["last"]["name"] == "Ormond Lake Mine"


def test_what_hangs_on_a_switch_goes_back_with_it(program):
    """"Nur das DBD-Fenster" alone back to the start: "Overlay ins Video" stayed changed behind it, greyed out and out of reach."""
    app = program
    areas = app.qt._page("settings").areas
    parent, kids = "st.more.rec_window", ("st.more.rec_overlay",)
    before = {k: _states(app)[k]["value"] for k in (parent, *kids)}
    _go(app, ("act", ("st.more.rec_on", True)))
    if app._qt_question is not None:
        app._qt_answer(True)
        _go(app)
    for turn in range(2):
        _go(app, ("act", (parent, True)))
        for key in kids:
            _go(app, ("act", (key, not before[key])))
        assert {parent, *kids} <= {c.id for c in areas._facts["changed"]}
        if turn:                                                # switched off by hand: what does nothing now does not count …
            _go(app, ("act", (parent, False)))
            assert not {parent, *kids} & {c.id for c in areas._facts["changed"]}
            _go(app, ("act", (parent, True)))                   # … and is there again with it
            assert {_states(app)[k]["value"] for k in kids} == {not before[k] for k in kids}
        areas.reset(parent)
        _go(app)
        assert {k: _states(app)[k]["value"] for k in (parent, *kids)} == before
        assert not {parent, *kids} & {c.id for c in areas._facts["changed"]}


def test_nothing_to_delete_nothing_to_click(program):
    app = program
    assert not _states(app)["st.more.aliases_clear"]["enabled"]
    gid = next(iter(app.catalog.maps))
    app.settings.set("user_aliases", {gid: ["Etwas"]})
    app._show_aliases()
    assert _states(app)["st.more.aliases_clear"]["enabled"]
    app.settings.set("user_aliases", {})
    app._show_aliases()
    assert not _states(app)["st.more.aliases_clear"]["enabled"]


def test_the_farming_opponents_do_not_say_their_name_twice(program):
    app = program
    assert "Farming" not in app._farming_opponents_text() and "Rechtsklick" in app._farming_opponents_text()
    app.settings.set("farming_opponents", ["The Nurse", "Slasher"])
    assert app._farming_opponents_text().startswith("Slasher, The Nurse · ")
