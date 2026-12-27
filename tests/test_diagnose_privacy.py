"""1.28 (audit F13): what "Diagnose kopieren" and the visibility log line say about the PC – never another program's
window title, the home folder (with the account name) as "~"."""
import glob
import json
import os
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
    for text in ("/data/home/testname/a", "/home/testname2/a", "/home/Testname/a", "./home/testname", "home/testname"):
        assert diagnose.home_masked(text) == text


def test_the_short_name_of_the_home_folder_is_a_tilde_too(windows_home):
    """Windows may write the 8.3 name of a long folder name, for one into %TEMP%."""
    windows_home("Langer Kontoname", short="C:\\Users\\LANGER~1")
    assert diagnose.home_masked("C:\\Users\\LANGER~1\\AppData\\Local\\Temp\\x.log") == "~\\AppData\\Local\\Temp\\x.log"
    assert diagnose.home_masked("'C:\\\\Users\\\\langer~1\\\\AppData'") == "'~\\\\AppData'"
    assert diagnose.home_masked("C:/Users/Langer Kontoname/Videos") == "~/Videos"
    assert diagnose.home_masked("C:\\Users\\LANGER~10\\AppData") == "C:\\Users\\LANGER~10\\AppData"   # another folder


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
    """Guard: ``err[-300:].decode(…)`` is the cut before the mask – ffmpeg's words go through diagnose.tail."""
    import ast
    found = []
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
