"""1.57.179: how fast a killer's rounds begin – first hit, down and hook (pace)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fogscout import pace  # noqa: E402
from fogscout.history import Round  # noqa: E402


def _round(t, hit=None, down=None, hook=None, role="killer", killer="The Nurse", **kw):
    ev = [[s, k, 1] for s, k in ((hit, "hit"), (down, "down"), (hook, "hook")) if s is not None]
    return Round(t=float(t), seconds=600, map_id="coal", map=kw.pop("map", "Coal Tower"), role=role, killer=killer,
                 events=ev or None, **kw)


def test_a_time_counts_only_when_nothing_before_it_was_missed():
    assert pace.firsts(_round(1, 20, 40, 60)) == {"hit": 20, "down": 40, "hook": 60}
    assert pace.firsts(_round(1, None, 40, 60)) == {"hit": 40, "down": 40, "hook": 60}     # down at one blow
    assert pace.firsts(_round(1, 50, 40, 60)) == {"hit": 40, "down": 40, "hook": 60}
    assert pace.firsts(_round(1, 20, 90, 60)) == {"hit": 20, "hook": 60}                   # the first down was missed
    assert pace.firsts(_round(1, 80, 90, 60)) == {"hook": 60}
    assert pace.firsts(_round(1, 20)) == {"hit": 20} and pace.firsts(_round(1)) == {}


def test_only_normal_killer_rounds_with_a_course_count_oldest_first():
    keep = [_round(9, 10), _round(3, 10)]
    other = [_round(4), _round(5, 10, role="survivor"), _round(6, 10, farming=True), _round(7, 10, custom=True)]
    assert [r.t for r, _f in pace.killer_rounds(keep + other)] == [3, 9]


def test_the_median_is_not_moved_by_one_long_round_and_small_groups_are_left_out():
    rounds = pace.killer_rounds([_round(i, h, h + 10, h + 20) for i, h in enumerate((20, 30, 40, 50, 400))])
    p = pace.paces(rounds)["hit"]
    assert (p.n, p.median, p.low, p.high) == (5, 40, 30, 50)
    assert pace.paces([]) == dict.fromkeys(pace.KINDS) and pace.paces(rounds[:1])["hook"].low == 40
    rounds += pace.killer_rounds([_round(10, 5, killer="The Hag"), _round(11, 5, killer="")])
    rows, few = pace.groups(rounds, lambda r: r.killer)
    assert [(name, n) for name, n, _p in rows] == [("The Nurse", 5)] and few == 1


def test_the_last_ten_are_compared_once_ten_lie_before_them():
    rounds = pace.killer_rounds([_round(i, 60 if i < 10 else 30) for i in range(20)])
    assert pace.recent(rounds[1:]) is None
    now, before = pace.recent(rounds)
    assert (now["hit"].median, before["hit"].median, now["hook"]) == (30, 60, None)
