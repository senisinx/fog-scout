"""FSC-0096: Settings › Über says whom to write to: a name to copy, two pages that open on a click only."""
import glob
import os
from types import SimpleNamespace

import test_settings_page
from fogscout import app_settings, i18n, qt_window

app_root, program = test_settings_page.app_root, test_settings_page.program       # their fixtures

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_the_card_is_in_the_section_about():
    keys = qt_window.page_keys("settings")
    assert {"st.contact", "st.contact.text", "st.contact.copy", "st.contact.discord", "st.contact.github", "st.contact.idea",
            "st.contact.said"} <= set(keys)


def test_the_name_goes_to_the_clipboard_and_the_window_says_so():
    copied, said = [], []
    app = SimpleNamespace(root=SimpleNamespace(clipboard_set=copied.append), contact_said=SimpleNamespace(set=said.append))
    app_settings.SettingsTab._contact_copy(app)
    assert copied == [app_settings.DISCORD_NAME] and app_settings.DISCORD_NAME in said[0]


def test_the_pages_are_of_discord_and_of_this_repository():
    assert app_settings.DISCORD_PROFILE.startswith("https://discord.com/users/") and app_settings.DISCORD_PROFILE.rsplit("/", 1)[1].isdigit()
    assert app_settings.ISSUES == "https://github.com/senisinx/fog-scout/issues"


def test_each_form_the_program_opens_is_there():
    """GitHub shows the empty page for a template it does not know: the names have to fit."""
    for url, name in ((app_settings.BUG_FORM, "bug"), (app_settings.IDEA_FORM, "idea")):
        assert url == f"{app_settings.ISSUES}/new?template={name}.yml"
        with open(os.path.join(ROOT, ".github", "ISSUE_TEMPLATE", name + ".yml"), encoding="utf-8") as fh:
            text = fh.read()
        assert "player names" in text and "Spielernamen" in text                 # an issue is public


def test_the_two_buttons_open_their_form(program, monkeypatch):
    opened = []
    monkeypatch.setattr(app_settings.launch, "open_url", opened.append)
    for key in ("st.contact.github", "st.contact.idea"):
        program._qt_event("act", (key, None))
    program._drain_events()
    assert opened == [app_settings.BUG_FORM, app_settings.IDEA_FORM]


def test_every_readme_names_the_contact():
    files = glob.glob(os.path.join(ROOT, "README*.md"))
    assert len(files) == len(i18n.CODES)
    for f in files:
        with open(f, encoding="utf-8") as fh:
            text = fh.read()
        assert f"`{app_settings.DISCORD_NAME}`" in text and app_settings.BUG_FORM in text and app_settings.IDEA_FORM in text, f
