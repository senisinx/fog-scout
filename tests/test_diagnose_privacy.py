"""1.28 (audit F13): what "Diagnose kopieren" and the visibility log line say about the PC – never another program's
window title, the home folder (with the account name) as "~"."""
import glob
import json
import os
import pathlib
import re
import sys
import types
import urllib.parse

import pytest

from fogscout import capture, diagnose

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_another_programs_window_is_named_by_its_kind_never_its_title(monkeypatch):
    monkeypatch.setattr(capture, "IS_WIN", True)
    monkeypatch.setattr(capture, "_window_text", lambda h: "Kontoauszug – Bank – Chrome")
    monkeypatch.setattr(capture, "_class_name", lambda h: "Chrome_WidgetWin_1")
    monkeypatch.setattr(capture, "is_game_window", lambda h: h == 7)
    assert capture.window_kind(5) == "anderes Programm [Chrome_WidgetWin_1]"
    assert capture.window_kind(7).startswith("DBD [")
    assert capture.window_kind(9, own={9}).startswith("Fog Scout [")
    assert capture.window_kind(0) == "(keins)"
    for h in (5, 7, 9):
        assert "Bank" not in capture.window_kind(h, own={9})


def test_the_home_folder_is_shortened_to_a_tilde(monkeypatch):
    home = os.path.join(os.sep, "home", "testuser")
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    assert diagnose.home_short(os.path.join(home, "Downloads")) == "~" + os.sep + "Downloads"
    assert diagnose.home_short(home) == "~"
    assert diagnose.home_short(home + "x" + os.sep + "Downloads") == home + "x" + os.sep + "Downloads"   # not ours
    assert diagnose.home_short(os.path.join(os.sep, "data", "Downloads")) == os.path.join(os.sep, "data", "Downloads")
    assert diagnose.home_short(None) == ""


def test_the_match_data_line_of_the_diagnosis_shows_the_download_folder_with_a_tilde(tmp_path, monkeypatch):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    # FSC-0006: a home of the test's own – before, "official_dir" named the real download folder to a whole App
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    folder = os.path.join(os.path.expanduser("~"), "Downloads")
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "official_dir": folder}),
                                            encoding="utf-8")
    from fogscout.app import App
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        line = app._official_diag()[0]
        assert "Ordner ~" + os.sep + "Downloads" in line and os.path.expanduser("~") + os.sep not in line
    finally:
        app.quit()


def test_the_log_shows_the_home_folder_as_tilde_in_message_and_traceback(monkeypatch, tmp_path):
    """1.38.57 (security review): log lines and exception text are pasted into issues – the home folder (account
    name) becomes "~", also inside a message and in the traceback; a longer folder name is not ours."""
    import logging
    from fogscout.__main__ import HomeFilter
    home = str(tmp_path / "Saru")
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    target = os.path.join(home, "Videos", "clip.mp4")
    try:
        raise OSError(f"cannot open {target}")
    except OSError:
        import sys
        exc = sys.exc_info()
    rec = logging.LogRecord("fogscout", logging.ERROR, __file__, 1, "Datei %s fehlt (%s)", (target, home + "man"),
                            exc)
    assert HomeFilter().filter(rec)
    text = logging.Formatter("%(message)s").format(rec)
    assert home + os.sep not in text and home + "man" in text
    assert rec.getMessage() == f"Datei ~{os.sep}Videos{os.sep}clip.mp4 fehlt ({home}man)"
    assert f"cannot open ~{os.sep}Videos" in rec.exc_text


def test_crash_lines_show_the_home_folder_as_tilde(monkeypatch, tmp_path):
    home = str(tmp_path / "Saru")
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    (tmp_path / diagnose.CRASH_LAST).write_text(f'  File "{home}{os.sep}app.py", line 3\n', encoding="utf-8")
    text = "\n".join(diagnose.crash_lines(str(tmp_path)))
    assert home not in text and f'"~{os.sep}app.py"' in text


def test_the_whole_diagnosis_shows_the_home_folder_as_tilde(tmp_path):
    """V-001 (code review): only the crash lines were masked – a status line or an exception text with a path of the
    user's folder went to the clipboard and diagnose.txt with the account name."""
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    from fogscout import diagnose
    from fogscout.app import App
    home = os.path.expanduser("~")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app._errors_seen = {f"OSError {home}{os.sep}Videos{os.sep}OBS"}
        text = diagnose.collect(app)
        assert f"~{os.sep}Videos{os.sep}OBS" in text and f"{home}{os.sep}Videos" not in text
    finally:
        app.quit()


# ---- FSC-0049: the home folder in every spelling a text may carry; masked before a text is cut
NAMES = ("Testname", "Jörg Müller")                 # invented accounts: a plain name, one with a space and umlauts
LEAKS = ("testname", "müller", "m\\xfcller", "m\\u00fcller", "m%c3%bcller", "jörg", "j\\xf6rg", "j\\u00f6rg", "j%c3%b6rg")
SPELLINGS = ("plain", "str of an error", "repr of that", "forward", "mixed", "url", "url encoded", "url all encoded",
             "escaped", "json", "share", "git bash", "long path", "lower", "upper")
ENDS = ("", "\\Videos\\a.mp4", "/Videos/a.mp4", "\\\\Videos", ".", ">", "…", "}", "'", " fehlt")


def _leaks(text) -> list:
    return [name for name in LEAKS if name in str(text).lower()]


def _spelled(home, what) -> tuple:
    """(the home folder ``home`` written as ``what``, the same with the folder as "~")."""
    forward = home.replace("\\", "/")
    return {"plain": (home, "~"),
            "str of an error": (home.replace("\\", "\\\\"), "~"),
            "repr of that": (home.replace("\\", "\\\\\\\\"), "~"),
            "forward": (forward, "~"),
            "mixed": (home.replace("\\", "/", 1), "~"),
            "url": ("file:///" + forward, "file:///~"),
            "url encoded": ("file:///" + urllib.parse.quote(forward, safe="/:"), "file:///~"),
            "url all encoded": (urllib.parse.quote(forward, safe=""), "~"),
            "escaped": (home.encode("ascii", "backslashreplace").decode(), "~"),
            "json": (json.dumps(home)[1:-1], "~"),
            "share": ("\\\\localhost\\" + home.replace(":", "$", 1), "\\\\localhost\\~"),
            "git bash": ("/c" + forward[2:], "~"),
            "long path": ("\\\\?\\" + home, "\\\\?\\~"),
            "lower": (home.lower(), "~"),
            "upper": (home.upper(), "~")}[what]


@pytest.fixture
def windows_home(monkeypatch):
    """The program on Windows: ``windows_home(name)`` makes C:\\Users\\<name> its home folder and returns it."""
    def home(name, short=""):
        path = "C:\\Users\\" + name
        monkeypatch.setattr(diagnose, "IS_WIN", True)
        monkeypatch.setattr(diagnose, "short_path", lambda p: short, raising=False)
        monkeypatch.setattr(os.path, "expanduser", lambda p: path if p == "~" else p)
        return path
    return home


@pytest.mark.parametrize("what", SPELLINGS)
@pytest.mark.parametrize("name", NAMES)
def test_the_home_folder_is_a_tilde_in_every_spelling(windows_home, name, what):
    home, masked = _spelled(windows_home(name), what)
    for end in ENDS:
        got = diagnose.home_masked(f"Datei {home}{end}")
        assert got == f"Datei {masked}{end}" and _leaks(got) == [], (end, got)


def test_what_is_not_the_home_folder_stays_as_it_is(windows_home):
    windows_home("Saru")
    for text in ("C:\\Users\\Saruman\\Videos", "C:\\\\Users\\\\Saruman", "C:/Users/Saruman/a.mp4", "/c/Users/Saruman",
                 "C:\\Users\\Saru_alt\\Videos", "C:\\Users\\Saru2", "C:\\Users\\Public\\Videos", "C:\\Users",
                 "https://example.com/Users/list", "D:\\Videos\\Saru\\clip.mp4", "Saru hat die Runde gewonnen.",
                 "Benutzer Saru: 3 Runden", ""):
        assert diagnose.home_masked(text) == text


def test_a_home_folder_without_a_drive_is_a_path_from_the_root(monkeypatch):
    """Linux: /home/<name> – not the rear of a longer path, and the case of the letters counts."""
    monkeypatch.setattr(diagnose, "IS_WIN", False)
    monkeypatch.setattr(os.path, "expanduser", lambda p: "/home/testname" if p == "~" else p)
    assert diagnose.home_masked('File "/home/testname/app.py", line 3') == 'File "~/app.py", line 3'
    assert diagnose.home_masked("[Errno 2] No such file: '/home/testname'.") == "[Errno 2] No such file: '~'."
    assert diagnose.home_masked("/home/testname") == "~" and diagnose.home_masked("=//home//testname/a") == "=~/a"
    for text in ("/home/testname2/a", "/home/Testname/a", "home/testname"):
        assert diagnose.home_masked(text) == text
    # FSC-0060: the rear of another path is none, but the account's name goes there too
    assert diagnose.home_masked("/data/home/testname/a") == "/data/home/~/a"
    assert diagnose.home_masked("./home/testname") == "./home/~"
    monkeypatch.setattr(os.path, "expanduser", lambda p: "/root" if p == "~" else p)
    assert diagnose.home_masked("/root/a /data/root/a") == "~/a /data/root/a"


def test_the_short_name_of_the_home_folder_is_a_tilde_too(windows_home):
    """Windows may write the 8.3 name of a long folder name, for one into %TEMP%."""
    windows_home("Langer Kontoname", short="C:\\Users\\LANGER~1")
    assert diagnose.home_masked("C:\\Users\\LANGER~1\\AppData\\Local\\Temp\\x.log") == "~\\AppData\\Local\\Temp\\x.log"
    assert diagnose.home_masked("'C:\\\\Users\\\\langer~1\\\\AppData'") == "'~\\\\AppData'"
    assert diagnose.home_masked("C:/Users/Langer Kontoname/Videos") == "~/Videos"
    assert diagnose.home_masked("C:\\Users\\LANGER~10\\AppData") == "C:\\Users\\LANGER~10\\AppData"   # another folder


# ---- FSC-0060: one way to find the folder, sign by sign – every mix of spellings, and the time grows with the text
ACCOUNTS = ("Saru", "Jörg Müller", "Émile", "O'Neil", "xaver", "a%25b", "李雷", "Al😀", "x", "Ö1", "Dr. Jörg Ö. Müller", "a  b",
            "İpek", "Işık", "ipek", "Straße", "Karl", "%2Fritz", "%5Cora", "%20x", "a%2Fb", "a%5Cb", "a%20b", "%2F", "%2F%5cö", "Ö%5C", "100%",
            "Saru%25", "%2Fa%25b", "a%b", "50%x%2F")


@pytest.mark.parametrize("name, text", [
    ("Jörg", "C:\\Users\\J\\Xf6rg"), ("Jörg", "C:\\Users\\J\\XF6rg"), ("Jörg", "C:\\Users\\J\\U00F6rg"),
    ("Jörg", "C:\\\\Users\\\\J\\\\U00f6rg"), ("Jöab", "C:\\Users\\J\\u00f6ab"), ("Jö12345", "C:\\Users\\J\\u00f612345"),
    ("Jö", "C:\\Users\\J\\u000000F6"), ("Al😀", "C:\\Users\\Al\\U0001F600"), ("Al😀", "C:\\Users\\Al\\u0001f600"),
    ("Al😀", "C:\\Users\\Al\\UD83D\\UDE00"), ("Al😀", "C:\\Users\\Al\\ud83d\\ude00"), ("Jörg", "C:%5cUsers%5CJ%c3%B6rg")])
def test_an_escape_in_capital_or_small_letters(windows_home, name, text):
    windows_home(name)
    assert diagnose.home_masked("Datei " + text + "\\a") == "Datei ~\\a"


@pytest.mark.parametrize("error", [ValueError, OverflowError])
def test_a_number_no_character_has(windows_home, monkeypatch, error):
    def sign(number):                                    # which of the two depends on the version of Python
        if number > 0x10FFFF:
            raise error
        return chr(number)
    monkeypatch.setattr(diagnose, "chr", sign, raising=False)
    windows_home("J雪2024")
    assert diagnose.home_masked("C:\\Users\\J\\u96ea2024\\a \\Uffffffff") == "~\\a \\Uffffffff"


def test_a_copy_beside_a_folder_called_like_a_separator(windows_home):
    windows_home("%2F")
    assert diagnose.home_masked("C:\\Users\\%2F\\%2F.alt\\a") == "~\\%2F.alt\\a"


@pytest.mark.parametrize("name, others", [
    ("İpek", ("ipek", "IPEK", "ıpek", "%C4%B0pek", "\\u0130pek")), ("ipek", ("İPEK", "Ipek")), ("Işık", ("işik", "IŞIK", "ışık")),
    ("Sara", ("ſara", "SARA")), ("Karl", ("\u212aarl", "kARL")), ("Groß", ("GROẞ", "groß"))])
def test_letters_that_are_the_same_but_for_the_case(windows_home, name, others):
    windows_home(name)
    for other in others:
        assert diagnose.home_masked(f"C:\\Users\\{other}\\a") == "~\\a", other


@pytest.mark.parametrize("name", ["%2Fritz", "%5Cora", "%2F%5cx", "%2F", "%5C%2F", "a%2Fb", "x%5C", "%20x", "%2Fö", "%", "100%", "Saru%25", "a%b", "a%25b"])
def test_a_name_that_looks_like_a_separator(windows_home, monkeypatch, name):
    home = windows_home(name)
    quoted = urllib.parse.quote(home.replace("\\", "/"), safe="/:")
    for text in (home, home.lower(), home.replace("\\", "\\\\"), home.replace("\\", "/"), quoted, ascii(home)[1:-1]):
        for end in ("", "\\a", "/a", "\\\\a", "'", " fehlt"):
            assert diagnose.home_masked("x " + text + end) == "x ~" + end, (text, end)
    assert diagnose.home_masked(f"D:\\Users\\{name}\\a") == "D:\\Users\\~\\a"
    assert diagnose.home_masked(f"{home}\\Users\\{name}") == "~\\Users\\~"
    monkeypatch.setattr(os.path, "expanduser", lambda p: f"C:\\{name}\\{name}\\Saru" if p == "~" else p)
    assert diagnose.home_masked(f"C:\\{name}\\{name}\\Saru\\a D:\\{name}\\{name}\\Saru\\a") == f"~\\a D:\\{name}\\~\\a"


@pytest.mark.parametrize("name, spelled", [
    ("Émile", lambda h: json.dumps(h.lower())[1:-1]),
    ("Jörg Müller", lambda h: "file:///" + urllib.parse.quote(h.upper().replace("\\", "/"), safe="/:")),
    ("Saru", lambda h: "file:///C:/Users/%53aru"),
    ("O'Neil", lambda h: repr(str(FileNotFoundError(2, "weg", h + "\\a")))),
    ("Jörg Müller", lambda h: "C:\\Users/J\\xf6rg%20M%C3%BCller"),
    ("Örs", lambda h: ascii(h)[1:-1]),
    ("Al😀", lambda h: json.dumps(h)[1:-1].upper().replace("\\U", "\\u")),
    ("Νίκος", lambda h: h[:-5] + "ΝΊΚΟΣ"),
    ("Groß", lambda h: h[:-4] + "GROẞ"),
], ids=["json of lower case", "address of upper case", "a plain letter encoded", "apostrophe twice", "three in one",
        "an escape at the start", "a pair in upper case", "a small letter with two forms",
        "a capital letter of its own"])
def test_the_home_folder_in_a_mix_of_spellings(windows_home, name, spelled):
    text = spelled(windows_home(name))
    got = diagnose.home_masked("Datei " + text + "/clip.mp4")
    assert "~" in got and "users" not in got.lower() and got.endswith("/clip.mp4"), got


@pytest.mark.parametrize("sign", ["\r\n", "\n\n", " \n", "\t", "%20", "%0D%0A", "%20 "])
def test_a_blank_of_the_name_may_be_any_blanks(windows_home, sign):
    from fogscout import obsrec
    home = windows_home("Jörg Müller").replace(" ", sign)
    assert diagnose.home_masked("Datei " + home + "\\a.mkv fehlt") == "Datei ~\\a.mkv fehlt"
    assert obsrec.ObsClient.clean("Datei " + home + "\\a.mkv fehlt") == "Datei ~\\a.mkv fehlt"


@pytest.mark.parametrize("text, masked", [
    ("D:\\Users\\Saru\\clips", "D:\\Users\\~\\clips"),
    ("C:\\Backup\\Users\\Saru\\clip", "C:\\Backup\\Users\\~\\clip"),
    ("C:\\Users\\Saru-PC\\file", "C:\\Users\\~-PC\\file"),
    ("C:\\Users\\Saru.alt\\file", "C:\\Users\\~.alt\\file"),
    ("https://example.org/Users/Saru/list", "https://example.org/Users/~/list"),
    ("D:/c/Users/Saru/a", "D:/c/Users/~/a"),
    ("file:///D:/Users/%53aru/a", "file:///D:/Users/~/a"),
    ("C:\\Users\\Saru\\Users\\Saru\\a", "~\\Users\\~\\a"),
    ("C:\\Users\\Saru. Ende", "~. Ende"), ("(C:\\Users\\Saru)-", "(~)-")])
def test_another_path_stays_one_without_the_accounts_name(windows_home, text, masked):
    windows_home("Saru")
    assert diagnose.home_masked(text) == masked


def test_a_home_folder_at_the_root_of_its_drive(windows_home, monkeypatch):
    windows_home("x")
    monkeypatch.setattr(os.path, "expanduser", lambda p: "C:\\Saru" if p == "~" else p)
    assert diagnose.home_masked("C:\\Saru\\a D:\\Saru\\a C:\\Sarum") == "~\\a D:\\~\\a C:\\Sarum"
    # a folder of the same name inside it, and an account that is called like the drive
    monkeypatch.setattr(os.path, "expanduser", lambda p: "C:\\a\\a" if p == "~" else p)
    assert diagnose.home_masked("C:\\a\\a\\a") == "~\\a"
    monkeypatch.setattr(os.path, "expanduser", lambda p: "C:\\Users\\C" if p == "~" else p)
    assert diagnose.home_masked("\\Users\\C:\\Users\\C") == "~:\\Users\\~"


@pytest.mark.parametrize("name", ["x", "Ö1", "Dr. Jörg Ö. Müller"])
def test_a_very_short_name_and_one_of_many_signs(windows_home, name):
    """One or two letters stand in every other word: only the whole folder in its place is masked."""
    home = windows_home(name)
    for what in SPELLINGS:
        text, masked = _spelled(home, what)
        for end in ENDS:
            assert diagnose.home_masked(f"Datei {text}{end}") == f"Datei {masked}{end}", (what, end)
    for text in (f"{name} {name}/{name}\\{name}", f"C:\\Users\\{name}y\\a", f"C:\\Users\\y{name}", f"C:\\{name}\\Users",
                 f"D:\\Videos\\{name}\\a.mp4", "C:\\Users\\Public"):
        assert diagnose.home_masked(text) == text


def _until_1_61(home, win=True):
    """The one pattern that found the home folder before FSC-0060 (without the 8.3 name)."""
    sep = r"(?:[\\/]|%5[Cc]|%2[Ff])+"

    def spelled(name):
        out = []
        for c in name:
            n, esc = ord(c), []
            if not (c.isascii() and (c.isalnum() or c in "-._~")):
                esc.append("".join(f"%{b:02x}" for b in c.encode("utf-8")))
            if n > 0xFFFF:
                pair = c.encode("utf-16-be")
                esc += [rf"\\+U{n:08x}", rf"\\+u{pair[:2].hex()}\\+u{pair[2:].hex()}"]
            elif n > 0x7F:
                esc += [rf"\\+u{n:04x}"] + ([rf"\\+x{n:02x}"] if n <= 0xFF else [])
            out.append(f"(?:{re.escape(c)}|(?i:{'|'.join(esc)}))" if esc else re.escape(c))
        return "".join(out)
    names = home.split("\\")[1:]
    drive = rf"(?:\bC(?::|%3[Aa]|\$)|{sep}C(?=[\\/%]))?"
    return re.compile(drive + sep + sep.join(map(spelled, names)) + r"(?!\w)", re.IGNORECASE)


def test_what_was_masked_before_still_is(windows_home):
    """Made-up texts, the same ones in every run: where the pattern of before found the folder, its name is gone now too –
    and in a path that begins with it the text is the same as before."""
    import random
    rnd, masked = random.Random(60), 0
    ways = [lambda h: h, str.lower, str.upper, lambda h: h.replace("\\", "/"), lambda h: json.dumps(h)[1:-1],
            lambda h: repr(h)[1:-1], lambda h: ascii(h)[1:-1], lambda h: json.dumps(json.dumps(h))[3:-3],
            lambda h: urllib.parse.quote(h.replace("\\", "/"), safe="/:"), lambda h: urllib.parse.quote(h, safe=""),
            lambda h: re.sub("%..", lambda m: m.group().lower(), urllib.parse.quote(h, safe="")), lambda h: ascii(h)[1:-1].upper(),
            lambda h: json.dumps(h)[1:-1].upper(), lambda h: h.translate({ord("i"): "İ", ord("s"): "ſ", ord("K"): "\u212a"}),
            lambda h: h.translate({ord("İ"): "i", ord("I"): "ı", ord("ı"): "I", ord("ß"): "ẞ"})]
    fronts = ("", "Datei ", "'", "(", "file:///", "x=", "\t", "\\\\?\\", "D:", "D:\\alt", "/c", "\\\\pc\\C$")
    for _i in range(6000):
        name, front, way = rnd.choice(ACCOUNTS), rnd.choice(fronts), rnd.choice(ways)
        home = windows_home(name)
        bare = front in ("D:", "D:\\alt", "/c", "\\\\pc\\C$")
        text = front + way(home[2:] if bare else home) + rnd.choice(("", "\\a.mkv", "/b c/d", "'", ")", ". Ende", ": fehlt",
                                                                       "%2Fa", "\n", ".alt\\a", "-PC", "x\\a", "_1"))
        was, now = _until_1_61(home).sub("~", text), diagnose.home_masked(text)
        if was != text:
            masked += 1
            assert now != text and _until_1_61(home).search(now) is None, (text, was, now)
            if not front.startswith("D:") and not text.endswith((".alt\\a", "-PC")):
                assert now == was, (text, was, now)
    assert masked > 3000


@pytest.mark.parametrize("part", ["/", "\\", "%2F", "/Users", "\\Users\\Sar", "/Users/Saru", "/Users/", "%20", "\\u00f6",
                                  "/Users/Saru\\"])
def test_the_work_grows_with_the_text(windows_home, monkeypatch, part):
    """Counted, not timed: how often a sign is looked at in a text four times as long."""
    windows_home("Saru")
    looks, real = [], diagnose._signs
    monkeypatch.setattr(diagnose, "_signs", lambda text, i: looks.append(i) or real(text, i))

    def work(n):
        looks.clear()
        diagnose.home_masked(part * n + "!")
        return len(looks)
    assert work(2000) <= 4 * work(500) + 40
    assert work(2000) <= 4 * len(part) * 2000


def test_a_long_run_of_blanks_or_backslashes_is_read_once(windows_home, monkeypatch):
    windows_home("a b")
    looks, real = [], diagnose._signs
    monkeypatch.setattr(diagnose, "_signs", lambda text, i: looks.append(i) or real(text, i))
    for text in ("/Users/a" + " " * 3000 + "c", "/Users/a" + "\\" * 3000, "/Users/a" + "%20" * 3000):
        looks.clear()
        assert diagnose.home_masked(text) == text and len(looks) < 7000


def test_the_player_says_why_without_the_accounts_name(windows_home, caplog):
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    import logging
    from fogscout import qt_media
    home, said = windows_home(NAMES[1]), []
    front = "x" * (80 - len(home) + 3) + " "                                     # the cut lies in the name
    player = types.SimpleNamespace(_broken=False, _watch=types.SimpleNamespace(stop=lambda: None), _later=lambda what: None,
                                   failed=types.SimpleNamespace(emit=said.append))
    with caplog.at_level(logging.INFO, logger="fogscout"):
        qt_media.MediaView._fail(player, front + home + "\\a.mkv")
    text = caplog.records[-1].getMessage()
    assert "Users" not in text and _leaks(text) == [] and " ~\\" in text
    assert said == [front + "~\\a.mkv"]


def test_an_answer_of_obs_counts_by_its_code(windows_home):
    """"not available" of a longer text comes within the clip once a path before it is short: the code says what it is."""
    from fogscout import obsrec
    home = windows_home("Ein sehr langer Kontoname")
    client, rid = obsrec.ObsClient(1, ""), []
    client._send = lambda m: rid.append(m["d"]["requestId"])

    def asked(**status):
        client._read = lambda: {"op": 7, "d": {"requestId": rid[-1], "requestStatus": {"result": False, **status}}}
        with pytest.raises(obsrec.ObsError) as e:
            client.request("GetReplayBufferStatus")
        return obsrec.buffer_missing(e.value)
    assert not asked(code=600, comment="x " * 40 + (home + " ") * 4 + "not available")
    assert asked(code=604, comment="etwas anderes") and asked(comment="Replay buffer is not available.")
    assert not asked(comment="etwas anderes")


def _filtered(record) -> str:
    """The log line and its traceback as the log file gets them."""
    import logging
    from fogscout.__main__ import HomeFilter
    assert HomeFilter().filter(record)
    return logging.Formatter("%(message)s").format(record)


def test_a_real_error_about_a_file_names_no_account_in_the_log(monkeypatch, tmp_path):
    import logging
    home = str(tmp_path / NAMES[1])
    os.mkdir(home)
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    try:
        open(os.path.join(home, "Videos", "clip.mp4"), "rb")
    except OSError as e:
        rec = logging.LogRecord("fogscout", logging.WARNING, __file__, 1, "nicht gelesen: %s / %r / %s",
                                (e, str(e), ascii(str(e))), sys.exc_info())
    text = _filtered(rec)
    assert _leaks(text) == [] and "~" in rec.getMessage() and "~" in rec.exc_text


def test_a_file_address_from_qt_names_no_account(monkeypatch, tmp_path):
    QtCore = pytest.importorskip("PySide6.QtCore", exc_type=ImportError)
    home = str(tmp_path / NAMES[1])
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    url = QtCore.QUrl.fromLocalFile(os.path.join(home, "Videos", "a.mp4"))
    for text in (url.toString(), bytes(url.toEncoded()).decode("ascii"), url.toLocalFile()):
        got = diagnose.home_masked("Wiedergabe: " + text)
        assert _leaks(got) == [] and got.endswith("~/Videos/a.mp4"), got


def test_the_stack_of_a_hard_crash_names_no_account(monkeypatch, tmp_path):
    """faulthandler writes the file names of the stack itself, a letter outside ASCII as "\\xf6"."""
    import faulthandler
    home = tmp_path / NAMES[1]
    home.mkdir()
    monkeypatch.setattr(os.path, "expanduser", lambda p: str(home) if p == "~" else p)
    with open(tmp_path / diagnose.CRASH_LAST, "w", encoding="utf-8") as fh:
        code = compile("faulthandler.dump_traceback(file=fh, all_threads=False)\n", str(home / "boom.py"), "exec")
        exec(code, {"faulthandler": faulthandler, "fh": fh})
    raw = (tmp_path / diagnose.CRASH_LAST).read_text(encoding="utf-8")
    assert "J\\xf6rg M\\xfcller" in raw and "boom.py" in raw           # what the file on the disk says
    text = "\n".join(diagnose.crash_lines(str(tmp_path)))
    assert _leaks(text) == [] and f'"~{os.sep}boom.py"' in text


def _words(home, n) -> bytes:
    """ffmpeg's last words about a file in the home folder – so long that the last ``n`` bytes begin four bytes
    before the end of the folder's name."""
    rest = "\\Videos\\Runde.mkv: Invalid data found when processing input\nError opening input files"
    return ("Error opening input file " + home + rest + "." * (n - 4 - len(rest.encode("utf-8")))).encode("utf-8")


def test_an_error_text_is_masked_before_it_is_cut(windows_home, tmp_path, caplog):
    """Cut first, the front of the home folder went and the rest of its name stayed – in the log and in what the
    editor shows."""
    import logging
    from fogscout import clipedit, obsrec
    home = windows_home(NAMES[1])
    left = home[-4:] + "\\Videos"
    assert _words(home, 300)[-300:].decode("utf-8").startswith(left)          # the cut lies in the name
    info = clipedit.Info(60, 1920, 1080, 60.0, 1)
    ok, why = clipedit.cut("a.mp4", 0, 20, str(tmp_path / "cut.mp4"), "exact", ffmpeg="ffmpeg",
                           run=lambda a: (1, _words(home, 300)), info=info)
    assert not ok and left not in why and "~\\Videos\\Runde.mkv" in why and len(why) <= 300
    edit = clipedit.Edit([clipedit.Part(0, 5), clipedit.Part(10, 15)])
    ok, why = clipedit.export("a.mp4", edit, str(tmp_path / "export.mp4"), "exact", ffmpeg="ffmpeg",
                              run=lambda a: (1, _words(home, 300)), info=info)
    assert not ok and left not in why and "~\\Videos\\Runde.mkv" in why and len(why) <= 300
    with caplog.at_level(logging.INFO, logger="fogscout"):
        assert not obsrec.merge_files([str(tmp_path / "a.mkv"), str(tmp_path / "b.mkv")], str(tmp_path / "out.mkv"),
                                      "ffmpeg", run=lambda a, timeout=0: (1, _words(home, 400)))
    said = [_filtered(r) for r in caplog.records if "Zusammenfügen fehlgeschlagen" in r.getMessage()]
    assert len(said) == 1 and left not in said[0] and "~\\Videos\\Runde.mkv" in said[0]
    assert diagnose.tail("x" * 50 + " " + home + "\\a", 5) == "x ~\\a" and diagnose.tail(b" ab \n", 9) == "ab"
    assert diagnose.tail(None, 9) == "" and diagnose.tail("abc", 2) == "bc"


@pytest.mark.parametrize("through", ["request", "status"])
def test_what_obs_says_about_an_error_is_masked_before_it_is_clipped(windows_home, through):
    """OBS' words about a failed request are clipped to a short line (200 characters), an error of the recorder to
    1000 – the clip may lie in the home folder: its front stayed, and no later mask knew it."""
    from fogscout import obsrec
    home = windows_home(NAMES[1])
    rest = "\\Videos\\Runde.mkv fehlt"
    if through == "request":
        client, rid = obsrec.ObsClient(1, ""), []
        client._send = lambda m: rid.append(m["d"]["requestId"])
        head, limit = "StartRecord: ", obsrec.ObsClient.MAX_TEXT

        def say(comment):
            client._read = lambda: {"op": 7, "d": {"requestId": rid[-1], "requestStatus": {
                "result": False, "code": 600, "comment": comment}}}
            with pytest.raises(obsrec.ObsError) as e:
                client.request("StartRecord")
            return str(e.value)
    else:
        recorder, posted = obsrec.Recorder(lambda kind, **d: None), []
        recorder._post = lambda kind, **d: posted.append(d)
        head, limit = "", 1000

        def say(text):
            recorder._say(text, False, err=True)
            assert recorder.status == posted[-1]["text"] and posted[-1]["err"] is True
            return recorder.status
    fill = "x" * (limit - 1 - len(head) - len(home) + 4 - 1) + " "               # the clip: four before the name's end
    assert (head + fill + home)[:limit - 1].endswith(home[:-4])
    text = say(fill + home + rest)
    assert home[9:13] not in text and "Users" not in text and (" ~" + rest)[:12] in text and len(text) <= limit
    # a tab or a line break where the folder's name has its blank; a sign that turns the writing round before it
    for sign in ("\t", "\n"):
        assert say("Datei " + home.replace(" ", sign) + rest) == head + "Datei ~" + rest
    text = say("a\u202eb\n" + home + "\x07" + rest + "\x00" + "y" * 2000)
    assert text.startswith(head + "a b ~ " + rest + " yyy") and len(text) == limit and text.endswith("…")
    assert not obsrec.ObsClient._CONTROL.search(text)
    assert say("bad\n12:00 INFO") == head + "bad 12:00 INFO"                       # nothing of a home folder: as it was


def test_no_error_text_is_cut_before_it_is_masked():
    """Guard: ``err[-300:].decode(…)`` is the cut before the mask – ffmpeg's words go through diagnose.tail. FSC-0060: so
    is ``str(…)[-400:]`` or ``reason[:80]`` in the player and in the measuring tool."""
    import ast
    found = []
    for path in [os.path.join(ROOT, "fogscout", "qt_media.py"), os.path.join(ROOT, "tools", "measure_recordings.py")]:
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice) and (
                    isinstance(node.value, ast.Name) and node.value.id in ("reason", "text", "error", "err")
                    or isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") in ("str", "repr")):
                found.append(f"{os.path.basename(path)}:{node.lineno}")
    for path in sorted(glob.glob(os.path.join(ROOT, "fogscout", "*.py"))):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "decode"
                    and isinstance(node.func.value, ast.Subscript) and isinstance(node.func.value.slice, ast.Slice)):
                found.append(f"{os.path.basename(path)}:{node.lineno}")
    assert found == []


def test_the_windows_that_show_an_error_name_no_account(monkeypatch, tmp_path):
    """The last 1500 characters of a traceback in a message box: masked, then cut."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import __main__ as main
    from fogscout.app import App
    from fogscout.worker import Event
    home = str(tmp_path / NAMES[1])
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    rest = f'{os.sep}fogscout{os.sep}app.py", line 3, in run\n'
    text = 'Traceback (most recent call last):\n  File "' + home + rest + "x" * (1500 - 3 - len(rest))
    assert text[-1500:].startswith(home[-3:] + rest)                                      # the cut lies in the name
    shown = []
    monkeypatch.setattr(main, "_message", lambda text, error=False: shown.append(text))   # never a real message box
    main._start_failed(text, str(tmp_path / "missing.json"))
    app = types.SimpleNamespace(_log=lambda *a: None, _inform=lambda title, text: shown.append(text))
    App._event(app, Event("error", {"text": text}))
    assert len(shown) == 2
    for said in shown:
        assert home[-3:] + os.sep + "fogscout" not in said and f'"~{os.sep}fogscout{os.sep}app.py"' in said


def test_a_diagnosis_that_fails_names_no_account(monkeypatch, tmp_path):
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app import App
    home = str(tmp_path / NAMES[1])
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)

    def collect(app):
        raise OSError(2, "No such file or directory", os.path.join(home, "Videos", "OBS"))
    monkeypatch.setattr(diagnose, "collect", collect)
    copied = []
    app = types.SimpleNamespace(data_dir=str(tmp_path), _log=lambda *a: None,
                                root=types.SimpleNamespace(clipboard_set=copied.append))
    App.show_diagnose(app)
    saved = (tmp_path / "diagnose.txt").read_text(encoding="utf-8")
    assert copied == [saved] and saved.startswith("Diagnose fehlgeschlagen:") and "Videos" in saved
    assert _leaks(saved) == []


def test_a_line_of_the_log_page_names_no_account(monkeypatch, tmp_path):
    """The log page of the window shows the same as the log file."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app import App
    home = str(tmp_path / NAMES[1])
    monkeypatch.setattr(os.path, "expanduser", lambda p: home if p == "~" else p)
    app = types.SimpleNamespace(_log_entries=[], qt=None)
    App._log(app, "Aufnahme nicht gelesen: " + os.path.join(home, "Videos", "Runde.mkv"), "Fehler")
    [(_when, kind, text)] = app._log_entries
    assert kind == "Fehler" and text == f"Aufnahme nicht gelesen: ~{os.sep}Videos{os.sep}Runde.mkv" and app._log_alert


@pytest.mark.parametrize("name", ["D:\\Aufnahmen\\Clips\\Anna und Bob.mp4", "Anna und Bob.mp4", "\\\\nas\\v\\Anna und Bob.mp4"])
def test_the_log_file_has_no_names_of_files_the_window_shows(caplog, name):
    """FSC-0138: who writes a player's name into a clip's name had it in the log file, and folders outside the home folder were there in
    full."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app import App
    from fogscout.diagnose import Told
    app = types.SimpleNamespace(_log_entries=[], qt=None)
    wrong = OSError(13, "Permission denied", name)
    with caplog.at_level("INFO"):
        App._log(app, Told(f"Clip gelöscht: {name}", name))
        App._log(app, Told(f"Kann {name} nicht öffnen: {wrong}", name, wrong), "Fehler")
        App._log(app, Told("„Anna“ gilt nicht mehr als Farming-Gegner.", "Anna"))
    assert [t for _when, _kind, t in app._log_entries] == [f"Clip gelöscht: {name}", f"Kann {name} nicht öffnen: {wrong}",
                                                           "„Anna“ gilt nicht mehr als Farming-Gegner."]
    told = [r.getMessage() for r in caplog.records]
    assert [t.split("] ", 1)[1] for t in told] == ["Clip gelöscht: ….mp4", "Kann ….mp4 nicht öffnen: [Errno 13] Permission denied: '….mp4'",
                                                   "„…“ gilt nicht mehr als Farming-Gegner."]


def test_what_the_recorder_says_of_a_file_brings_its_name_apart(tmp_path, monkeypatch):
    from fogscout import obsrec
    said = []
    r = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    assert not r._still_meant("Clips/Anna.mp4", ("a", "b"))
    assert [(kind, d["names"], "Anna.mp4" in d["text"]) for kind, d in said] == [("status", ("Anna.mp4",), True), ("warn", ("Anna.mp4",), True)]
    said.clear()
    r._say("bereit", True)
    assert said == [("status", {"text": "bereit", "ok": True})]


LOGGED = re.compile(r"\b(?:self\._log|self\.log|self\._warn|self\._say)\(\s*(_|words)\(")


def test_every_line_with_a_file_says_so():
    """… whoever writes a new one: with {file} or {path} in it, its names are told apart (diagnose.Told)."""
    bare = []
    for path in sorted((pathlib.Path(__file__).parent.parent / "fogscout").glob("*.py")):
        text = path.read_text(encoding="utf-8")
        for m in LOGGED.finditer(text):
            line = text[m.end():m.end() + 400].split(")")[0]
            if re.search(r"\{(?:file|path)\}", line):
                bare.append(f"{path.name}:{text.count(chr(10), 0, m.start()) + 1}")
    assert [b for b in bare if not b.startswith("app.py:")] == [] and len(bare) == 2         # (the map pictures' own folder in the program's)


# ---- FSC-0070: the home folder in what the windows say, and in lines and pieces taken from a longer text
BROKEN = "OSError: " + "C:\\Users\\Jörg\nMüller\\film.mkv"            # a line break where the name has its blank


def _error(home) -> OSError:
    return OSError(13, "Permission denied", home + "\\Clips\\a.mp4")


@pytest.mark.parametrize("through", ["safe_text", "upload", "spotify"])
def test_a_text_from_outside_is_masked_before_it_is_clipped(windows_home, monkeypatch, through):
    from fogscout import spotify, ytupload
    home = windows_home(NAMES[1])
    text = "x" * (spotify.MAX_TEXT - 1 - len(home) + 6 - 1) + " " + home + "\\clip"
    assert text[:spotify.MAX_TEXT - 1].endswith(home[:-6])                       # the clip lies in the name
    if through == "safe_text":
        said = spotify.safe_text(text)
    else:
        module = ytupload if through == "upload" else spotify

        def opened(*_a, **_k):
            raise OSError(text)
        monkeypatch.setattr(module, "_opener", lambda: types.SimpleNamespace(open=opened))
        with pytest.raises((ytupload.YouTubeError, spotify.SpotifyError)) as e:
            (ytupload._call if through == "upload" else spotify._request)("https://example.invalid/")
        said = str(e.value)
    assert _leaks(said) == [] and "Users" not in said and said.endswith(" ~\\clip") and len(said) <= spotify.MAX_TEXT
    assert spotify.safe_text(home.replace(" ", "\t") + "\n12:00 INFO", 60) == "~ 12:00 INFO" and spotify.safe_text(None) == ""


def test_the_lines_of_the_diagnosis_are_chosen_from_the_masked_text(windows_home, tmp_path):
    windows_home(NAMES[1])
    (tmp_path / diagnose.CRASH_LAST).write_text("Fatal Python error: x\n" + BROKEN + "\n", encoding="utf-8")
    line = "2026-12-30 08:00:00,000 WARNING "
    (tmp_path / diagnose.PREVIOUS_LOG).write_text(f"{line}{BROKEN}\n{line}zwei\n2026-12-30 08:00:01,000 INFO drei\n", encoding="utf-8")
    crash, before = diagnose.crash_lines(str(tmp_path)), diagnose.previous_log_lines(str(tmp_path))
    assert _leaks("\n".join(crash + before)) == []
    assert crash[1:] == ["  Fatal Python error: x", "  OSError: ~\\film.mkv"]
    assert before[1:] == [f"  {line}OSError: ~\\film.mkv", f"  {line}zwei"] and "2 von 2" in before[0]


def test_the_last_line_of_an_error_is_taken_from_the_masked_text(windows_home, caplog):
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    import logging
    from fogscout import official
    from fogscout.app import App
    from fogscout.worker import DetectionWorker
    windows_home(NAMES[1])
    said, text = [], "Traceback (most recent call last):\n  File x\n" + BROKEN + "\n"
    app = types.SimpleNamespace(_log=lambda text, cat="": said.append(text), _errors_seen=set(),
                                REPORT_LOG_S=App.REPORT_LOG_S, REPORT_UI_S=App.REPORT_UI_S)
    App._report_once(app, "history", text)
    assert len(said) == 1 and "history: OSError: ~\\film.mkv" in said[0] and _leaks(said[0]) == []
    posted = []
    worker = types.SimpleNamespace(_report_logged={}, _reported=set(),
                                   post=lambda kind, **d: posted.append(types.SimpleNamespace(kind=kind, data=d)))
    DetectionWorker._report(worker, "Erkennung", text)
    App._event(app, posted[0])
    assert len(said) == 2 and "Erkennung: OSError: ~\\film.mkv" in said[1] and _leaks(said[1]) == []
    App._event(app, types.SimpleNamespace(kind="warn", data={"text": "ohne Fehler"}))
    assert said[2].startswith("ohne Fehler")

    def broken(*_a):
        raise OSError(BROKEN.partition(": ")[2])
    with caplog.at_level(logging.WARNING, logger="fogscout"), pytest.MonkeyPatch.context() as m:
        m.setattr(official, "_match", broken)
        assert official._safe_match({}, 0) is None
    line = _filtered(caplog.records[-1])
    assert "OSError: ~\\film.mkv" in line and _leaks(line) == []
    assert diagnose.last_line("") == diagnose.last_line(None) == diagnose.last_line(" \n") == ""


def test_the_look_for_an_update_says_an_error_without_the_accounts_name(windows_home):
    from fogscout.app_settings import SettingsTab
    windows_home(NAMES[1])
    said, status = [], []
    app = types.SimpleNamespace(upd_btn=types.SimpleNamespace(state=lambda s: None), upd_status=types.SimpleNamespace(set=status.append),
                                _log=lambda text, cat="": said.append(text))
    SettingsTab._update_checked(app, "error", BROKEN, False)
    assert said == status == ["OSError: ~\\film.mkv"]


def test_a_message_and_a_question_name_no_account(windows_home, monkeypatch, capsys):
    from fogscout import __main__ as main
    from fogscout.app_qt import QtShell
    e = _error(windows_home(NAMES[1]))
    app = types.SimpleNamespace(qt=None)
    app._qt_put_question = lambda q: QtShell._qt_put_question(app, q)
    QtShell._inform(app, "Titel", f"Nicht lesbar: {e}")
    title, text, *rest = app._qt_question
    assert title == "Titel" and "~\\\\Clips" in text and _leaks(text) == [] and rest == [None, None, False]
    retry = object()
    assert QtShell._ask(app, "Frage", f"Löschen? {e}", retry, ok_text="Löschen", danger=True) is False
    assert QtShell._ask(app, "Frage", f"Löschen? {e}", retry, ok_text="Löschen", danger=True) is False      # the same one again
    assert app._qt_question[2] is retry and _leaks(app._qt_question[1]) == [] and app._qt_later == []
    monkeypatch.setattr(sys, "platform", "linux")                                  # never a real message box
    main._message(f"Übernahme fehlgeschlagen: {e}", error=True)
    assert main._ask_yes(f"Start fehlgeschlagen: {e}") is False
    err = capsys.readouterr().err
    assert err.count("~\\\\Clips") == 2 and _leaks(err) == []


def test_what_the_recorder_says_names_no_account_in_the_status_and_the_notification(windows_home):
    from fogscout import obsrec
    home = windows_home(NAMES[1])
    recorder, posted = obsrec.Recorder(lambda kind, **d: None), []
    recorder._post = lambda kind, **d: posted.append((kind, d))
    recorder._say("Aufnahme liegt in OBS' eigenem Ordner: " + home + "\\Videos\\a.mkv", False)
    assert recorder.status == posted[0][1]["text"] == "Aufnahme liegt in OBS' eigenem Ordner: ~\\Videos\\a.mkv"
    for err in (False, True):
        del posted[:]
        recorder._warn(f"OBS konnte nicht gestartet werden: {_error(home)}", err=err)
        (_s, status), (kind, note) = posted
        assert kind == "warn" and note["text"] == status["text"] and "~\\\\Clips" in note["text"] and _leaks(note["text"]) == []
    del posted[:]
    recorder._lost(str(_error(home)))
    assert [k for k, _d in posted] == ["status", "lost"] and _leaks(posted) == [] and "~" in posted[1][1]["text"]


@pytest.mark.parametrize("name", ["spotify", "ytupload"])
def test_the_status_of_a_connection_names_no_account(windows_home, name):
    import importlib
    module, home, posted = importlib.import_module("fogscout." + name), windows_home(NAMES[1]), []
    cls = module.SpotifyLink if name == "spotify" else module.Uploader
    client = types.SimpleNamespace(status="", _post=lambda *a: posted.append(a), _tell=lambda *a: posted.append(a), elsewhere=lambda: [])
    cls._say(client, f"Fehler – {_error(home)}", False)
    assert "~\\\\Clips" in client.status and _leaks(posted) == _leaks(client.status) == [] and len(posted) == 1


def test_a_status_field_gets_an_error_without_the_accounts_name():
    """Guard: ``….set(_("… {error}", error=e))`` and ``….setText(…)`` show the error itself – with the path it is about."""
    import ast
    found = []
    for path in sorted(glob.glob(os.path.join(ROOT, "fogscout", "*.py"))):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("set", "setText") and node.args):
                continue
            for part in ast.walk(node.args[-1]):
                if isinstance(part, ast.Call) and getattr(part.func, "id", "") == "str" and ast.unparse(part) == "str(e)":
                    found.append(f"{os.path.basename(path)}:{part.lineno}")
                for kw in part.keywords if isinstance(part, ast.Call) and getattr(part.func, "id", "") == "_" else ():
                    if kw.arg == "error" and not ast.unparse(kw.value).startswith("home_masked(") \
                            and ast.unparse(kw.value) not in ("self.error", "known_reason(srv.error) or '?'"):
                        found.append(f"{os.path.basename(path)}:{part.lineno}")
    assert found == []


def test_the_editors_say_an_error_without_the_accounts_name(windows_home, monkeypatch):
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import app_export, app_server, app_settings, picturedlg, qt_clip, qt_image
    home, said = windows_home(NAMES[1]), []
    field = types.SimpleNamespace(setText=said.append, set=said.append, get=lambda: "", state=lambda s: None)

    def refuse(*_a, **_k):
        raise _error(home)
    with monkeypatch.context() as m:
        m.setattr(os, "makedirs", refuse)
        qt_clip.ClipWindow._open_clips(types.SimpleNamespace(clips_dir=home + "\\Clips", status=field))
    clip = types.SimpleNamespace(_closed=False, status=field, _saving=lambda on: None, log=lambda *a: None)
    qt_clip.ClipBase._saved(clip, False, "a.mp4", f"OSError: {_error(home)}")
    qt_image.ImageWindow._save_failed(types.SimpleNamespace(status=field, log=lambda *a: None), _error(home))
    app_settings.SettingsTab._autostart_state(types.SimpleNamespace(autostart_var=field, autostart_cb=field, autostart_info=field),
                                                "", True, f"Fehlgeschlagen: {_error(home)}")
    said = [s for s in said if s is not False]
    assert len(said) == 4 and _leaks(said) == [] and all("~\\\\Clips" in s for s in said), said
    assert app_export.home_masked is app_server.home_masked is picturedlg.home_masked is diagnose.home_masked


def test_a_finished_export_of_rounds_names_no_account(windows_home, monkeypatch):
    from fogscout import app_export
    home, said, wrote = windows_home(NAMES[1]), [], []
    monkeypatch.setattr(app_export.roundexport, "write", lambda path, *a: wrote.append(path) or 3)
    owner = next(c for c in vars(app_export).values() if isinstance(c, type) and "_export_save" in vars(c))
    dialog = types.SimpleNamespace(_export_head=["a"], _export_table=lambda: [], _log=lambda *a: None,
                                   export_format_var=types.SimpleNamespace(get=lambda: "csv"),
                                   export_msg_var=types.SimpleNamespace(set=said.append))
    owner._export_save(dialog, home + "\\rounds.csv")
    assert wrote == [home + "\\rounds.csv"]                      # the file goes where it was asked for
    assert len(said) == 1 and _leaks(said) == [] and "~\\rounds.csv" in said[0], said


def test_the_result_of_the_self_check_names_no_account(windows_home, monkeypatch, tmp_path):
    from fogscout import selftest
    home = windows_home(NAMES[1])
    result = {"ok": False, "version": "1", "frozen": True, "root": home + "\\FogScout", "passed": ["OCR: " + home + "\\m.onnx", "Qt"],
              "failed": [f"ffmpeg: OSError: {_error(home)}"], "start": {"modules_ms": 12}}
    out = tmp_path / "result.json"
    monkeypatch.setattr(selftest, "run", lambda root, clock=None: result)
    assert selftest.main(home, str(out)) == 1
    text = out.read_text(encoding="utf-8")
    got = json.loads(text)
    assert _leaks(text) == [] and got["root"] == "~\\FogScout" and got["passed"] == ["OCR: ~\\m.onnx", "Qt"]
    assert got["ok"] is False and got["frozen"] is True and got["start"] == {"modules_ms": 12} and "~" in got["failed"][0]

    def broken(root, clock=None):
        raise _error(home)
    monkeypatch.setattr(selftest, "run", broken)
    assert selftest.main(home, str(out)) == 1 and _leaks(out.read_text(encoding="utf-8")) == []


def test_half_a_character_does_not_keep_the_diagnosis_from_being_copied(monkeypatch, tmp_path):
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app import App
    monkeypatch.setattr(diagnose, "collect", lambda app: "OBS: " + json.loads('"a\\ud800b"') + " – Ende ✓")
    copied = []
    app = types.SimpleNamespace(data_dir=str(tmp_path), _log=lambda *a: None, root=types.SimpleNamespace(clipboard_set=copied.append))
    App.show_diagnose(app)
    assert copied == ["OBS: a?b – Ende ✓"] and (tmp_path / "diagnose.txt").read_text(encoding="utf-8") == copied[0]


@pytest.mark.parametrize("many", [1, 2, 7, 5000])
def test_an_escape_is_read_behind_any_number_of_backslashes(many):
    """The backslashes are stepped over once, on their own; no expression tries every length of them again."""
    lead = "\\" * many
    assert diagnose._signs(lead + "xf6rg", 0) == [("\\", 1), ("ö", many + 3)]
    assert diagnose._signs(lead + "'", 0) == [("\\", 1), ("'", many + 1)]
    assert diagnose._signs(lead + "ud83d" + lead + "ude00!", 0)[-1] == ("\U0001f600", 2 * many + 10)
    assert diagnose._signs(lead + "z", 0) == [("\\", 1)]
    for pattern in (diagnose._ESCAPE, diagnose._SECOND_HALF):
        assert "+" not in pattern.pattern and "*" not in pattern.pattern
