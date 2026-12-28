"""1.57.217 (legal review FOG-0010): the setup brings the license text of every part, the terms allow what the LGPL
asks for, and the texts say what the program really reads, changes and uploads."""
import hashlib
import importlib.metadata
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "installer"))

import license_texts  # noqa: E402

LANGS = ("de", "en", "it", "ru", "zh", "ja", "ko")


def _read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8-sig") as fh:
        return fh.read()


def _packages():
    """{name: version} of everything the setup can contain (requirements.txt and requirements-extra.txt)."""
    found = {}
    for name in ("requirements.txt", "requirements-extra.txt"):
        found.update(re.findall(r"^([A-Za-z][\w.-]*)==([\w.]+)", _read(name), re.M))
    return found


def _terms(code):
    text = " ".join(_read("installer", "terms", "terms_%s.txt" % code).split())
    parts = re.split(r" (?=[1-6]\. )", text)
    assert len(parts) == 7, code
    return parts


# ---------------------------------------------------------------- license texts
def test_every_packaged_library_has_its_license_text():
    seen = 0
    for name in list(_packages()) + list(license_texts.BUILD):
        try:
            importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError:    # only on the other system or only where the setup is built
            continue
        found = license_texts.of_package(name)
        assert all(to.startswith("licenses/") and os.path.getsize(src) > 150 for to, src in found), name
        seen += 1
    assert seen >= 14
    assert [to for to, _ in license_texts.of_python()] == ["licenses/Python/LICENSE.txt", "licenses/Python-third-party.txt"]


def test_what_the_packages_do_not_bring_is_in_the_repository():
    """Qt's packages bring the paid license's text only, imageio-ffmpeg its own but not ffmpeg's, flatbuffers and
    pywinrt none – and onnxruntime keeps its two beside the code."""
    def files(name):
        return {to for to, _src in license_texts.of_package(name)}
    qt = {"licenses/LGPL-3.0.txt", "licenses/GPL-3.0.txt", "licenses/Qt-third-party.txt"}
    assert files("PySide6-Essentials") == files("PySide6-Addons") == files("shiboken6") == qt
    assert files("imageio-ffmpeg") == {"licenses/ffmpeg.txt", "licenses/GPL-3.0.txt", "licenses/imageio-ffmpeg/LICENSE"}
    assert files("onnxruntime") == {"licenses/onnxruntime/LICENSE", "licenses/onnxruntime/ThirdPartyNotices.txt"}
    assert files("flatbuffers") == {"licenses/Apache-2.0.txt"}
    assert {"licenses/pystray/COPYING", "licenses/pystray/COPYING.LGPL"} == files("pystray")
    for names in license_texts.FIXED.values():
        assert all(os.path.isfile(os.path.join(license_texts.HERE, n)) for n in names)
    assert set(license_texts.FIXED) <= {license_texts.norm(n) for n in _packages()}
    assert "Copyright (c) 2021-2025 David Lechner" in _read("licenses", "pywinrt.txt")


def test_a_library_without_a_text_stops_the_build(monkeypatch, tmp_path):
    monkeypatch.setattr(license_texts, "FIXED", {})
    for name in ("PySide6-Essentials", "flatbuffers"):
        with pytest.raises(license_texts.Missing):
            license_texts.of_package(name)
    info = tmp_path / "newlib-1.0.dist-info"               # any new package that brings none
    info.mkdir()
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: newlib\nVersion: 1.0\n", encoding="utf-8")
    (tmp_path / "newlib.py").write_text("", encoding="utf-8")
    (info / "RECORD").write_text("newlib.py,,\nnewlib-1.0.dist-info/METADATA,,\nnewlib-1.0.dist-info/RECORD,,\n",
                                 encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    names = license_texts.packaged([("newlib", str(tmp_path / "newlib.py"), "PYMODULE")])
    assert names == {"newlib"}                             # found by what is packaged, not by a list to keep up
    with pytest.raises(license_texts.Missing):
        license_texts.of_package("newlib")
    with pytest.raises(license_texts.Missing):
        license_texts.of_python(str(tmp_path))


def test_the_build_uses_what_was_packaged_and_the_selftest_looks_for_it():
    spec = _read("installer", "fogscout.spec")
    assert "license_texts.packaged(a.pure, a.binaries, a.datas)" in spec and '(os.path.join(ROOT, "licenses"), "licenses")' in spec
    assert spec.index("a.datas if used(e)]") < spec.index("license_texts.everything(") < spec.index("COLLECT(")
    from fogscout import selftest
    for name in ("LICENSE", "THIRD_PARTY.md", "licenses/GPL-3.0.txt", "licenses/LGPL-3.0.txt", "licenses/ffmpeg.txt",
                 "licenses/Qt-third-party.txt"):
        assert name in selftest.FILES, name


def test_the_gnu_texts_are_the_original_ones():
    for name, want in (("LGPL-3.0.txt", "e3a994d82e644b03a792a930f574002658412f62407f5fee083f2555c5f23118"),
                       ("GPL-3.0.txt", "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986")):
        with open(os.path.join(license_texts.HERE, name), "rb") as fh:
            assert hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest() == want, name


def test_the_qt_texts_and_source_links_are_those_of_the_version_used():
    """A new PySide6: run tools/license_texts.py again and change the links."""
    versions = _packages()
    qt = versions["PySide6-Essentials"]
    assert versions["shiboken6"] == versions["PySide6-Addons"] == qt
    text = _read("licenses", "Qt-third-party.txt")
    assert text.startswith("Code of others inside Qt %s and Qt for Python %s," % (qt, qt))
    for part in ("Freetype", "HarfBuzz", "LibPNG", "LibJPEG", "libtiff", "libwebp", "PCRE2", "zlib", "Unicode",
                 "qtmultimedia/src/3rdparty/dr_libs"):
        assert part in text, part
    assert "qtmultimedia/src/3rdparty/ffmpeg" not in text  # Qt's FFmpeg is not in the setup (spec UNUSED)
    third = _read("THIRD_PARTY.md")
    for repo in ("qtbase", "qtsvg", "qtimageformats", "qtmultimedia"):
        assert "/qt/%s/%s/submodules/%s-everywhere-src-%s.tar.xz" % (qt.rsplit(".", 1)[0], qt, repo, qt) in third
    assert "pyside-setup.git/tag/?h=v" + qt in third
    assert "pystray/tree/v" + versions["pystray"] in third


def test_the_ffmpeg_text_is_that_of_the_program_the_setup_brings():
    """GPL-3.0 (R-06): version, origin, configuration and source – read from the real program where it is Windows'."""
    text = _read("licenses", "ffmpeg.txt")
    package = _packages()["imageio-ffmpeg"]
    assert "imageio-ffmpeg %s" % package in text and "GNU General Public License, version 3" in text
    for link in ("https://ffmpeg.org/releases/ffmpeg-7.1.tar.xz", "https://www.gyan.dev/ffmpeg/builds/"):
        assert link in text, link
    flags = set(re.findall(r"--[\w-]+", text.split("\nConfiguration\n", 1)[1]))
    assert {"--enable-gpl", "--enable-version3", "--enable-libx264"} <= flags and "--enable-nonfree" not in flags
    third = _read("THIRD_PARTY.md")
    assert "licenses/ffmpeg.txt" in third and "nicht geprüft" not in third
    if sys.platform != "win32":
        return
    from fogscout import obsrec
    if obsrec.ffmpeg_exe() is None:
        pytest.skip("imageio-ffmpeg not installed")
    import subprocess
    out = subprocess.run([obsrec.ffmpeg_exe(), "-version"], capture_output=True, stdin=subprocess.DEVNULL,
                         timeout=60).stdout.decode("utf-8", "replace").splitlines()
    assert out[0] in text and set(re.findall(r"--[\w-]+", out[2])) == flags
    assert os.path.basename(obsrec.ffmpeg_exe()) in text


# ---------------------------------------------------------------- the terms (LICENSE = the German and English ones)
@pytest.mark.parametrize("code", LANGS)
def test_the_terms_allow_replacing_the_lgpl_libraries(code):
    """R-07: the LGPL forbids terms that rule out replacing it and the reverse engineering that takes."""
    last = _terms(code)[6]
    for word in ("LGPL", "PySide6", "pystray"):
        assert word in last, word
    assert re.search(r"reverse engineer|Reverse Engineering|逆向工程|リバースエンジニアリング|리버스 엔지니어링", last)


@pytest.mark.parametrize("code", LANGS)
def test_the_terms_say_what_is_read_changed_and_recorded(code):
    """R-16: "only reads screen pixels and window information" was too narrow; R-03: who records, asks the others."""
    third = _terms(code)[3]
    for word in ("Bloodpoint", "hosts", "Steam", "PRIVACY.md", "Discord"):
        assert word in third, word
    assert not re.search("liest nur|only reads|legge soltanto|только считывает|仅读取|読み取るだけ|정보만 읽", third)


# ---------------------------------------------------------------- README, PRIVACY.md
@pytest.mark.parametrize("names", [("README.de.md", "README.md"), ("docs/HANDBUCH.de.md", "docs/MANUAL.md")])
def test_the_readme_says_what_the_program_reads_and_what_is_known_about_regions(names):
    """FSC-0044: the long texts are the manual now – the short README has to say all of it as well."""
    german, english = (_read(*n.split("/")) for n in names)
    assert "Genutzt wird nur der Map-Name" not in german and "Only the map name the game shows" not in english
    assert "weder offiziell erlaubt noch verboten" not in german and "neither officially allowed" not in english
    assert "Uns ist keine Aussage von BHVR" in german and "We know of no statement by BHVR" in english
    for text, words in ((german, ("Loadouts aus dem Pausenmenü", "Haken-Stufen", "Bloodpoints und die Punkte")),
                        (english, ("loadouts from the pause menu", "hook stages", "Bloodpoints and the score"))):
        for word in words:
            assert word in text, word
        assert text.count("https://deadbydaylight.com/eula/") == 1
    about = "liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel."
    assert about in _read("fogscout", "app_settings.py")                        # Einstellungen › Über
    assert "\n- gelesen werden nur Bildschirmpixel" not in german and "\n- only screen pixels are read" not in english
    for half in _read("PRIVACY.md").split("\n# Privacy Policy – Fog Scout\n"):
        for word in ("hosts", "fogscout-matches*.json", "Bloodpoints", "rounds.jsonl", "Loadouts"):
            assert word in half, word


def test_whoever_drew_the_maps_is_named_everywhere():
    """R-12: hens333.com names Lethia and diesermerlin."""
    from fogscout import i18n_en, i18n_it, i18n_ja, i18n_ko, i18n_ru, i18n_zh
    docs = {n: _read(*n.split("/")).splitlines() for n in ("README.md", "README.de.md", "docs/MANUAL.md",
                                                           "docs/HANDBUCH.de.md", "THIRD_PARTY.md")}
    assert all(any("Lethia" in ln for ln in lines) for lines in docs.values())
    texts = [ln for lines in docs.values() for ln in lines]
    texts += [t for m in (i18n_en.EN, i18n_it.T, i18n_ru.T, i18n_zh.T, i18n_ja.T, i18n_ko.T) for kv in m.items() for t in kv]
    named = [t for t in texts if "Lethia" in t]
    assert len(named) >= 8 + 6 * 4 and all("diesermerlin" in t for t in named)


def test_the_texts_name_googles_upload_limit_as_the_program_counts():
    """R-22, FSC-0020: 100 uploads a day since June 2026; the limit of our own (six) is gone everywhere."""
    from fogscout import i18n_en, tooltip, ytupload
    assert ytupload.UPLOADS_DAY == 100
    tip = tooltip.TIPS["Clips automatisch auf YouTube hochladen"]
    assert "Google erlaubt 100 Uploads am Tag" in tip and "Google allows 100 uploads a day" in i18n_en.EN[tip]
    docs = [_read("README.md"), _read("README.de.md"), _read("docs", "MANUAL.md"), _read("docs", "HANDBUCH.de.md")]
    for text in (*tooltip.TIPS.values(), *i18n_en.EN, *i18n_en.EN.values(), *docs):
        assert not any(w in text for w in ("sechs Videos am Tag", "sechs Uploads am Tag", "sechs am Tag", "six videos a day", "six uploads a day",
                                          "six a day"))
    assert not any("Google erlaubt mit dem Standardkontingent" in text for text in docs)
    rule = _read("docs", "regeln", "youtube.md")
    assert "Googles Grenzen, keine eigene" in rule and "100 Aufrufe von `videos.insert` je Projekt und Tag" in rule
