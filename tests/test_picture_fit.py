"""FSC-0112: our own picture source is fitted again when OBS got a larger canvas – only when that is certain, never while OBS records;
what the user placed stays. A stand-in for OBS, no real one."""
import pytest

from fogscout import diagnose, obsoverlay, obsrec

import test_obsrec as base

obs = base.obs
WIDE, HD, QHD = (3440, 1440), (1920, 1080), (2560, 1440)


def fitted(bounds, at=(0, 0), **kw):
    """The transform our fitting for a canvas of ``bounds`` left, now at ``at``."""
    return {"positionX": at[0], "positionY": at[1], "alignment": 5, "boundsType": "OBS_BOUNDS_SCALE_INNER", "boundsAlignment": 0,
            "boundsWidth": bounds[0], "boundsHeight": bounds[1], "rotation": 0.0, "scaleX": 0.74, "scaleY": 0.74,
            "cropLeft": 0, "cropRight": 0, "cropTop": 0, "cropBottom": 0, **kw}


class Place:
    """A recorder whose DBD runs, with our source in the scene as ``tf`` places it."""

    def __init__(self, obs, folder, canvas=QHD, **cfg):
        self.obs = obs
        self.canvas(canvas)
        self.r, _posted = base._recorder(obs, folder, **{**dict(pre=False, instant=False, audio=False, window=True), **cfg})
        self.r._game_changed(True)
        self.obs.requests.clear()

    def canvas(self, size):
        self.obs.video.update(baseWidth=size[0], baseHeight=size[1])

    @property
    def item(self):
        return next(i for i in self.obs.scenes["Szene"] if i["sourceName"] == obsrec.video_source(self.r._capture())[0])

    def bounds(self):
        tf = self.item["transform"]
        return (tf["positionX"], tf["positionY"]), (tf["boundsWidth"], tf["boundsHeight"])

    def again(self):
        """DBD starts anew."""
        self.r._game_changed(False)
        self.r._game_changed(True)

    def later(self):
        """The look every 30 s."""
        self.r._next_check = 0.0
        self.r._recheck()

    def sent(self):
        return [d for k, d in self.obs.requests if k == "SetSceneItemTransform"]


@pytest.fixture
def place(obs, tmp_path):
    return lambda **kw: Place(obs, str(tmp_path), **kw)


@pytest.mark.parametrize("when", ["again", "later"])
@pytest.mark.parametrize("window", [WIDE, HD], ids=["21:9", "16:9"])
@pytest.mark.parametrize("old, new, at", [
    (QHD, WIDE, (440, 0)), (QHD, WIDE, (0, 0)), (HD, QHD, (0, 0)), (HD, QHD, (320, 180)), (HD, WIDE, (760, 180)),
    ((1366, 768), (3840, 2160), (0, 0)), ((2561.25, 1440), WIDE, (439.4, 0)),
    ((2304, 1440), WIDE, (568, 0))])
def test_a_larger_canvas_is_filled_again(obs, place, when, window, old, new, at):
    obs.source_size = window
    p = place(canvas=(int(old[0]), int(old[1])))
    p.canvas(new)
    p.item["transform"] = fitted(old, at)
    getattr(p, when)()
    assert p.bounds() == ((0, 0), new) and p.item["transform"]["boundsType"] == "OBS_BOUNDS_SCALE_INNER"
    assert obsoverlay.fills({**p.item["transform"], "sourceWidth": window[0], "sourceHeight": window[1]}, *new)
    assert len(p.sent()) == 1 and p.r.status == "OBS bereit – Runden werden aufgenommen"
    p.later()
    p.again()
    assert len(p.sent()) == 1                                        # once: it is right now


@pytest.mark.parametrize("own", [
    fitted((1700, 956), (0, 0)), fitted(QHD, (300, 0)), fitted(QHD, (440, 20)), fitted(QHD, (440, 0), cropTop=40),
    fitted(QHD, (440, 0), rotation=90.0), fitted(QHD, (440, 0), scaleX=-0.74), fitted(QHD, (440, 0), boundsType="OBS_BOUNDS_STRETCH"),
    fitted(QHD, (440, 0), boundsAlignment=5), fitted(QHD, (440, 0), alignment=0), fitted(QHD, (440, 0), boundsType="OBS_BOUNDS_NONE"),
    fitted(QHD, (440, 0), cropToBounds=True)],
    ids=["size", "moved across", "moved down", "cropped", "turned", "mirrored", "stretched", "to a corner", "anchor", "scaled", "crop to bounds"])
def test_what_the_user_placed_stays(obs, place, own):
    p = place()
    p.canvas(WIDE)
    p.item["transform"] = dict(own)
    p.again()
    p.later()
    assert p.sent() == [] and p.item["transform"] == own


def test_a_locked_source_stays(obs, place):
    p = place()
    p.canvas(WIDE)
    p.item.update(transform=fitted(QHD, (440, 0)), sceneItemLocked=True)
    p.again()
    assert p.sent() == [] and "füllt die Aufnahme nicht ganz" in p.r.status


def test_a_second_one_of_the_user_leaves_both(obs, place):
    p = place()
    p.canvas(WIDE)
    p.item["transform"] = fitted(QHD, (440, 0))
    obs.scenes["Szene"].append({**p.item, "sceneItemId": 99, "transform": fitted(HD, (0, 0))})
    p.again()
    p.later()
    assert p.sent() == []


def test_the_sources_of_others_are_never_touched(obs, place):
    p = place()
    p.canvas(WIDE)
    obs.scenes["Szene"].insert(0, {"sourceName": "Monitor", "sceneItemId": 77, "sceneItemEnabled": True, "transform": fitted(QHD, (440, 0))})
    p.item["transform"] = fitted(QHD, (440, 0))
    p.again()
    assert [d["sceneItemId"] for d in p.sent()] == [p.item["sceneItemId"]]


def test_nothing_is_moved_while_obs_records(obs, place):
    p = place()
    p.canvas(WIDE)
    p.item["transform"] = fitted(QHD, (440, 0))
    obs.recording = "hand.mkv"                                       # started in OBS, not by us
    p.later()
    p.again()
    assert p.sent() == []
    obs.recording = None
    p.r.active = {"kind": "round"}                                   # ours: OBS is not even asked
    obs.requests.clear()
    p.later()
    assert obs.requests == []
    p.r.active = None
    p.later()
    assert p.bounds() == ((0, 0), WIDE)


def test_a_picture_that_does_not_fill_the_recording_is_said_once(obs, place):
    p = place()
    said = []
    say = p.r._say
    p.r._say = lambda text, *a, **k: (said.append(text), say(text, *a, **k))
    p.canvas(WIDE)
    p.item["transform"] = fitted((1700, 956), (200, 90))
    p.later()
    p.later()
    assert len(said) == 1 and "füllt die Aufnahme nicht ganz" in said[0] and "Strg+F" in said[0] and obsrec.WINDOW_SOURCE in said[0]
    p.again()
    assert "füllt die Aufnahme nicht ganz" in p.r.status
    small, p.item["transform"] = p.item["transform"], fitted(WIDE)   # the user did it
    p.later()
    assert p.r.status == "OBS bereit – Runden werden aufgenommen"
    p.item["transform"] = small
    p.later()
    assert "füllt die Aufnahme nicht ganz" in p.r.status
    p.item["transform"] = fitted(WIDE)
    p.again()
    assert p.r.status == "OBS bereit – Runden werden aufgenommen"


def test_without_a_picture_of_the_window_nothing_is_said(obs, place):
    """The capture has no size yet: the old fitting is known by its bounds all the same."""
    obs.source_size = (0, 0)
    p = place()
    p.canvas(WIDE)
    p.item["transform"] = fitted((1700, 956), (200, 90))
    p.again()
    assert p.r.status == "OBS bereit – Runden werden aufgenommen" and p.sent() == []
    p.item["transform"] = fitted(QHD, (440, 0))
    p.again()
    assert p.bounds() == ((0, 0), WIDE)


def test_the_game_capture_is_fitted_again_too(obs, place):
    p = place(capture="game")
    p.canvas(WIDE)
    p.item["transform"] = fitted(QHD, (440, 0))
    p.later()
    assert p.item["sourceName"] == obsrec.GAME_SOURCE and p.bounds() == ((0, 0), WIDE)


def test_the_overlay_follows_the_picture(obs, place, tmp_path):
    p = place(overlay=True, overlay_file=str(tmp_path / "overlay.png"))
    p.r._overlay_moved((20, 300, 400, 900))
    p.canvas(WIDE)
    p.item["transform"] = fitted(QHD, (440, 0))
    p.later()
    over = next(i for i in obs.scenes["Szene"] if i["sourceName"] == obsrec.OVERLAY_SOURCE)["transform"]
    assert (over["positionX"], over["positionY"], over["scaleX"]) == (20, 300, 1.0)


def test_without_our_source_the_canvas_is_not_asked_for(obs, place):
    p = place(window=False)
    p.again()
    p.later()
    assert not any(k in ("GetVideoSettings", "SetSceneItemTransform") for k, _d in obs.requests)


def test_the_look_asks_only_what_was_asked_before(obs, place):
    p = place()
    p.later()
    assert [k for k, _d in obs.requests if k not in ("Identify",)] == ["GetSceneItemList", "GetVideoSettings"]


def test_the_log_and_the_diagnosis_have_a_line(obs, place, caplog):
    p = place()
    p.canvas(WIDE)
    p.item["transform"] = fitted(QHD, (440, 0))
    with caplog.at_level("INFO"):
        p.later()
    assert sum("neu eingepasst" in m and "2560×1440 → 3440×1440" in m for m in caplog.messages) == 1
    assert p.r.picture == "Leinwand=3440×1440 Fenster=3440×1440 Grenzen=2560×1440 Lage=440/0 neu eingepasst"
    with open(diagnose.__file__, encoding="utf-8") as fh:
        assert "rec.picture" in fh.read()


@pytest.mark.parametrize("tf, whole", [
    (fitted(WIDE), True), (fitted(QHD, (440, 0)), False), (fitted(QHD, (0, 0), boundsType="OBS_BOUNDS_SCALE_OUTER"), True),
    ({"scaleX": 1.0, "scaleY": 1.0, "alignment": 5}, True), ({"scaleX": 0.5, "scaleY": 0.5, "alignment": 5}, False),
    ({"scaleX": 1.0, "scaleY": 1.0, "alignment": 5, "positionX": 500, "positionY": 200}, False), (fitted(QHD, rotation=5.0), None)])
def test_whether_a_picture_fills_the_canvas(tf, whole):
    assert obsoverlay.fills({**tf, "sourceWidth": 3440, "sourceHeight": 1440}, *WIDE) is whole
