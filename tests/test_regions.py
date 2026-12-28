"""Server-region selection via the hosts file: the text alone (the helper that writes it: test_helper_order.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import hostsedit, regions  # noqa: E402

WIN_DEFAULT = (
    "# Copyright (c) 1993-2009 Microsoft Corp.\r\n#\r\n# This is a sample HOSTS file used by Microsoft TCP/IP for Windows.\r\n"
    "#\r\n# localhost name resolution is handled within DNS itself.\r\n#\t127.0.0.1       localhost\r\n"
    "#\t::1             localhost\r\n192.168.1.10 nas.local\r\n")

MYC = ("\n\n# --+ Make Your Choice +--\n# Edited by Make Your Choice (DbD Server Selector)\n\n"
       "# gamelift.eu-central-1.amazonaws.com\n# gamelift-ping.eu-central-1.api.aws\n\n"
       "0.0.0.0   gamelift.us-east-1.amazonaws.com\n0.0.0.0   gamelift-ping.us-east-1.api.aws\n"
       "# --+ Make Your Choice +--\n")


def test_hosts_names():
    assert regions.hosts_for("eu-central-1") == ["gamelift.eu-central-1.amazonaws.com",
                                                 "gamelift-ping.eu-central-1.api.aws"]
    assert regions.hosts_for("ap-east-1")[0] == "ec2.ap-east-1.amazonaws.com"
    assert regions.hosts_for("cn-north-1")[0].endswith(".amazonaws.com.cn")
    assert len(regions.MANAGED) == 2 * (len(regions.REGIONS) + len(regions.UNUSED))


def test_apply_and_revert_roundtrip():
    block = regions.block_list(["eu-central-1", "eu-west-1"])
    assert "gamelift.eu-central-1.amazonaws.com" not in block
    assert "gamelift-ping.us-east-1.api.aws" in block and "gamelift.eu-north-1.amazonaws.com" in block
    new = hostsedit.build(WIN_DEFAULT, block, regions.MANAGED)
    assert new.startswith(WIN_DEFAULT.rstrip("\r\n"))            # rest of the file untouched
    st = regions.current_state(new)
    assert st["own"] and st["regions"]["eu-central-1"] == "frei" and st["regions"]["us-east-1"] == "gesperrt"
    again = hostsedit.build(new, regions.block_list(["us-east-1"]), regions.MANAGED)
    assert again.count(hostsedit.BEGIN) == 1 and again.count(hostsedit.END) == 1
    st = regions.current_state(again)
    assert st["regions"]["us-east-1"] == "frei" and st["regions"]["eu-central-1"] == "gesperrt"
    back = hostsedit.build(again, [], regions.MANAGED)
    assert back == WIN_DEFAULT
    assert not regions.current_state(back)["own"]


def test_foreign_entries_detected_and_removed():
    text = WIN_DEFAULT + MYC + "0.0.0.0 gamelift.sa-east-1.amazonaws.com keepme.example\r\n"
    st = regions.current_state(text)
    assert st["myc"] and st["foreign"] == 3
    assert st["regions"]["us-east-1"] == "gesperrt (fremd)" and st["regions"]["sa-east-1"] == "gesperrt (fremd)"
    assert st["regions"]["eu-central-1"] == "frei"
    new = hostsedit.build(text, regions.block_list(["eu-central-1"]), regions.MANAGED, remove_foreign=True)
    assert "Make Your Choice" not in new
    assert "0.0.0.0 keepme.example" in new                        # unrelated name on the same line kept
    assert "192.168.1.10 nas.local" in new
    st = regions.current_state(new)
    assert st["foreign"] == 0 and st["regions"]["sa-east-1"] == "gesperrt"


def test_a_redirect_between_our_marks_is_told_and_goes():
    """1.61.11: it counted as nothing, and the region was shown as free."""
    ours = hostsedit.build(WIN_DEFAULT, regions.block_list(["eu-west-1"]), regions.MANAGED)
    text = ours.replace("0.0.0.0 gamelift.eu-central-1.", "192.0.2.7 gamelift.eu-central-1.")
    st = regions.current_state(text)
    assert st["own"] and st["foreign"] == 1 and st["regions"]["eu-central-1"] == "umgeleitet (fremd)"
    assert st["regions"]["us-east-1"] == "gesperrt" and st["regions"]["eu-west-1"] == "frei"
    assert hostsedit.build(text, [], regions.MANAGED) == WIN_DEFAULT


def test_a_section_that_is_there_twice_goes_as_a_whole():
    """1.61.11: only the first went – the marks of the other stayed for good, our own entries were shown as foreign, and
    after uninstalling the servers were still blocked."""
    block = regions.block_list(["eu-west-1"])
    once = hostsedit.build(WIN_DEFAULT, block, regions.MANAGED)
    old = once[len(WIN_DEFAULT):].replace(hostsedit.BEGIN, hostsedit.OLD_BEGIN).replace(hostsedit.END, hostsedit.OLD_END)
    for more in (once[len(WIN_DEFAULT):], once[len(WIN_DEFAULT):] * 2, old, old * 2):
        text = once + more
        st = regions.current_state(text)
        assert st["own"] and st["foreign"] == 0 and st["regions"]["us-east-1"] == "gesperrt"
        assert hostsedit.build(text, block, regions.MANAGED) == once
        for foreign in (True, False):                                 # False: the uninstaller
            assert hostsedit.build(text, [], regions.MANAGED, remove_foreign=foreign) == WIN_DEFAULT


def test_missing_end_marker_is_repaired():
    broken = WIN_DEFAULT + "\r\n" + hostsedit.BEGIN + "\r\n0.0.0.0 gamelift.us-east-1.amazonaws.com\r\n"
    new = hostsedit.build(broken, [], regions.MANAGED)
    assert hostsedit.BEGIN not in new and "gamelift" not in new


def test_odd_bytes_and_missing_end_marker_keep_other_lines():
    text = "1.2.3.4 caf\x85e.local\r\n# --+ Make Your Choice +--\n0.0.0.0 gamelift.us-east-1.amazonaws.com\n" \
           "\n192.168.1.5 printer.local\r\n"
    new = hostsedit.build(text, [], remove_foreign=True)
    assert "caf\x85e.local" in new and "printer.local" in new and "gamelift" not in new


def test_the_section_written_under_the_old_program_name_is_still_ours():
    """1.9: until 1.8.91 the markers said "DbD Map Scout" – that section is recognised as ours and replaced on the
    next write, never left behind as a foreign block."""
    old = (WIN_DEFAULT + "\r\n" + hostsedit.OLD_BEGIN + "\r\n# Written by DbD Map Scout.\r\n"
           "0.0.0.0 gamelift.us-east-1.amazonaws.com\r\n" + hostsedit.OLD_END + "\r\n")
    a = hostsedit.analyse(old, regions.MANAGED)
    assert a["own"] and a["blocked_own"] == {"gamelift.us-east-1.amazonaws.com"} and a["foreign_lines"] == 0
    new = hostsedit.build(old, ["gamelift.eu-west-2.amazonaws.com"], regions.MANAGED)
    assert hostsedit.OLD_BEGIN not in new and hostsedit.OLD_END not in new and "us-east-1" not in new
    assert hostsedit.BEGIN in new and "0.0.0.0 gamelift.eu-west-2.amazonaws.com" in new
    assert hostsedit.build(old, [], regions.MANAGED) == WIN_DEFAULT
