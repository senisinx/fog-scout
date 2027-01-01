"""Lobby: matchmaking state, waiting time and role – read from the button bottom right.

Measured on the user's screenshots (3440×1440, English game). The lobby fills the whole window, the
button sits at the real right window edge; positions are therefore measured from the right (x) and
the top (y) of the window in units of the 16:9 picture width.

    PLAY                                   not searching
    CANCEL, below "0:06   EST. 4:39"       searching (DBD shows the time already waited)
    READY,  below "00:59"                  lobby found (countdown)
    CANCEL, below "00:34" (no EST.)        lobby, ready pressed
    READY,  nothing below                  custom game (no queue, no countdown) – unless it comes right after a
                                           search or in a lobby: a public lobby before its countdown starts

Killers see their killer's name left below the button (searching and lobby), survivors never do. The
name is matched against KILLERS (lexicon fit, like the button word); a name not on the list (a new
killer, or a skin: some skins show their own name there, e.g. "MURDEROUS GRIZZLY") is kept as read
instead of being forced onto a wrong one – the user assigns it once (settings "killer_aliases").
After the match the result screen names the four categories – BRUTALITY … for killers,
OBJECTIVES … for survivors – which confirms the role (also in custom games).

Cross-play (1.2.20, user: rounds without cross-play are "farming" rounds): the globe right of the bloodpoint
multiplier above the button carries a small red cross while cross-play is off. ``crossplay_off()`` reads it from
pixels alone (bright globe, red cluster at its lower right) – measured on one screenshot of the user
(2000×837 copy of 3440×1440): globe 19 px wide, cross 8×7 px there.

Only screen pixels, like the rest of the detection. ``QueueTracker`` is pure logic (testable).
"""
from __future__ import annotations

import difflib
import functools
import re
from dataclasses import dataclass, field, replace

import numpy as np

from .ocr import LexiconScorer, best_path_logp
from .i18n import current as current_language
from .textnorm import fold, fold_any

BUTTON_WORDS = ("PLAY", "CANCEL", "READY")
BUTTON_OK = -2.0          # fit of the button word (0 = perfect); other screens score -7 and worse
# as the English game shows them below the button (new killers: add here; unknown ones are kept as read)
KILLERS = ("The Trapper", "The Wraith", "The Hillbilly", "The Nurse", "The Shape", "The Hag", "The Doctor",
           "The Huntress", "The Cannibal", "The Nightmare", "The Pig", "The Clown", "The Spirit", "The Legion",
           "The Plague", "The Ghost Face", "The Demogorgon", "The Oni", "The Deathslinger", "The Executioner",
           "The Blight", "The Twins", "The Trickster", "The Nemesis", "The Cenobite", "The Artist", "The Onryō",
           "The Dredge", "The Mastermind", "The Knight", "The Skull Merchant", "The Singularity", "The Xenomorph",
           "The Good Guy", "The Unknown", "The Lich", "The Dark Lord", "The Houndmaster", "The Ghoul",
           "The Animatronic", "The Krasue", "The First", "The Slasher", "The Judgment", "The Terrifier")
# Legendary outfits show their own name below the button instead of the killer's. Only outfits whose
# killer is confirmed (official news / wiki); anything else the user assigns once in the statistics.
SKINS = {"Murderous Grizzly": "The Oni", "The Minotaur": "The Oni", "Ferryman of the Underworld": "The Blight",
         "Naughty Bear": "The Trapper", "Frank Stone": "The Trapper", "Were-Elk": "The Huntress",
         "Hunk": "The Legion", "William Afton": "The Animatronic",
         "Lilith": "The Artist", "Belial": "The Dredge", "Mephisto": "The Nurse",   # 1.8.58: Diablo collection
         "Art the Clown": "The Terrifier"}   # 1.57.102: the Terrifier's own name, should the game show it
# 1.50 (user: "mach die Killernamen auch"): the killers' names in the languages of the user interface, as the
# game writes them – from DBD's own Steam achievements "Adept <killer>" in each Steam language (title, checked
# against the description; where they differ, the description's form, Russian titles in another case put back
# into the nominative). Not there: The Shape, The Demogorgon, The Cenobite (no such achievement): from lists
# the user put together (01.01.2027: Fandom in each language, The Shape in Japanese from deadbydaylight.com/ja, The
# Demogorgon as they wrote it down); what these do not have stays English. Short form without the article, like killer_label. 1.57.102: The Judgment (translated by now) and The
# Terrifier from "Adept Judgment"/"Adept Terrifier" (Steam, 28.11.2026).
KILLER_NAMES = {
    'The Trapper': {"de": "Fallensteller", "it": "Cacciatore", "ru": "Охотник", "zh": "设陷者", "ja": "トラッパー", "ko": "트래퍼"},
    'The Wraith': {"de": "Geist", "it": "Spettro", "ru": "Призрак", "zh": "幽灵", "ja": "レイス", "ko": "레이스"},
    'The Hillbilly': {"de": "Hinterwäldler", "it": "Mandriano", "ru": "Деревенщина", "zh": "农场主", "ja": "ヒルビリー", "ko": "힐빌리"},
    'The Nurse': {"de": "Krankenschwester", "it": "Infermiera", "ru": "Медсестра", "zh": "护士", "ja": "ナース", "ko": "너스"},
    'The Shape': {"de": "Wandler", "it": "Ombra", "ru": "Тень", "zh": "迈克尔·迈尔斯", "ja": "シェイプ"},
    'The Hag': {"de": "Hexe", "it": "Strega", "ru": "Ведьма", "zh": "妖巫", "ja": "ハグ", "ko": "해그"},
    'The Doctor': {"de": "Doktor", "it": "Dottore", "ru": "Доктор", "zh": "医生", "ja": "ドクター", "ko": "닥터"},
    'The Huntress': {"de": "Jägerin", "it": "Cacciatrice", "ru": "Охотница", "zh": "女猎手", "ja": "ハントレス", "ko": "헌트리스"},
    'The Cannibal': {"de": "Kannibale", "it": "Cannibale", "ru": "Каннибал", "zh": "食人魔", "ja": "カニバル", "ko": "카니발"},
    'The Nightmare': {"de": "Albtraum", "it": "Incubo", "ru": "Кошмар", "zh": "梦魇", "ja": "ナイトメア", "ko": "나이트메어"},
    'The Pig': {"de": "Schwein", "it": "Maiale", "ru": "Свинья", "zh": "门徒", "ja": "ピッグ", "ko": "피그"},
    'The Clown': {"de": "Clown", "it": "Clown", "ru": "Клоун", "zh": "小丑", "ja": "クラウン", "ko": "클라운"},
    'The Spirit': {"de": "Gespenst", "it": "Spirito", "ru": "Дух", "zh": "怨灵", "ja": "スピリット", "ko": "스피릿"},
    'The Legion': {"de": "Legion", "it": "Legione", "ru": "Легион", "zh": "军团", "ja": "軍団", "ko": "군대"},
    'The Plague': {"de": "Seuche", "it": "Malattia", "ru": "Чума", "zh": "瘟疫", "ja": "プレイグ", "ko": "역병"},
    'The Ghost Face': {"de": "Ghost Face", "it": "Ghost Face", "ru": "Гоуст Фейс", "zh": "鬼面", "ja": "ゴーストフェイス", "ko": "고스트 페이스"},
    'The Oni': {"de": "Oni", "it": "Oni", "ru": "Они", "zh": "鬼武士", "ja": "鬼", "ko": "악귀"},
    'The Deathslinger': {"de": "Todesbote", "it": "Araldo di Morte", "ru": "Стрелок", "zh": "死亡枪手", "ja": "デススリンガー", "ko": "데스슬링거"},
    'The Executioner': {"de": "Henker", "it": "Boia", "ru": "Палач", "zh": "处刑者", "ja": "エクセキューショナー", "ko": "처형자"},
    'The Blight': {"de": "Fäule", "it": "Piaga", "ru": "Мор", "zh": "枯萎者", "ja": "ブライト", "ko": "블라이트"},
    'The Twins': {"de": "Zwillinge", "it": "Gemelli", "ru": "Близнецы", "zh": "连体婴", "ja": "ツインズ", "ko": "쌍둥이"},
    'The Trickster': {"de": "Trickster", "it": "Ingannatore", "ru": "Трюкач", "zh": "骗术师", "ja": "トリックスター", "ko": "트릭스터"},
    'The Nemesis': {"de": "Nemesis", "it": "Nemesis", "ru": "Немезис", "zh": "Nemesis", "ja": "ネメシス", "ko": "네메시스"},
    'The Demogorgon': {"de": "Demogorgon", "ru": "Демогоргон", "zh": "魔王", "ja": "デモゴルゴン"},
    'The Cenobite': {"de": "Zenobit", "it": "Cenobita", "ru": "Сенобит", "zh": "地狱修士", "ja": "セノバイト"},
    'The Artist': {"de": "Künstlerin", "it": "Artista", "ru": "Художница", "zh": "艺术家", "ja": "アーティスト", "ko": "아티스트"},
    'The Onryō': {"de": "Onryō", "it": "Onryō", "ru": "Онрё", "zh": "贞子", "ja": "怨霊", "ko": "원령"},
    'The Dredge': {"de": "Dredsche", "it": "Draga", "ru": "Грязь", "zh": "影魔", "ja": "ドレッジ", "ko": "드레지"},
    'The Mastermind': {"de": "Mastermind", "it": "Mastermind", "ru": "Кукловод", "zh": "操纵者", "ja": "ウェスカー", "ko": "마스터마인드"},
    'The Knight': {"de": "Ritter", "it": "Cavaliere", "ru": "Рыцарь", "zh": "恶骑士", "ja": "ナイト", "ko": "기사"},
    'The Skull Merchant': {"de": "Schädelhändlerin", "it": "Mercante di teschi", "ru": "Торговка Черепами", "zh": "白骨商人", "ja": "スカルマーチャント", "ko": "해골 상인"},
    'The Singularity': {"de": "Singularität", "it": "Singolarità", "ru": "Сингулярность", "zh": "奇点", "ja": "シンギュラリティ", "ko": "특이점"},
    'The Xenomorph': {"de": "Xenomorph", "it": "Xenomorfo", "ru": "Ксеноморф", "zh": "异形", "ja": "ゼノモーフ", "ko": "제노모프"},
    'The Good Guy': {"de": "Good Guy", "it": "Tipo Bello", "ru": "Хороший Парень", "zh": "好孩子", "ja": "グッドガイ", "ko": "착한 아이"},
    'The Unknown': {"de": "Unbekannte", "it": "Ignoto", "ru": "Неведомое", "zh": "未知恶物", "ja": "アンノウン", "ko": "미지의 존재"},
    'The Lich': {"de": "Lich", "it": "Lich", "ru": "Лич", "zh": "巫妖", "ja": "リッチ", "ko": "리치"},
    'The Dark Lord': {"de": "Dunkler Graf", "it": "Signore oscuro", "ru": "Темный Властелин", "zh": "黑暗之主", "ja": "ダークロード", "ko": "어둠의 군주"},
    'The Houndmaster': {"de": "Hundegebieterin", "it": "Signora dei segugi", "ru": "Егерь", "zh": "训犬师", "ja": "ハウンドマスター", "ko": "조련사"},
    'The Ghoul': {"de": "Ghul", "it": "Ghoul", "ru": "Гуль", "zh": "食尸鬼", "ja": "喰種", "ko": "구울"},
    'The Animatronic': {"de": "Animatronic", "it": "Animatronic", "ru": "Аниматроник", "zh": "电子玩偶", "ja": "アニマトロニック", "ko": "애니매트로닉스"},
    'The Krasue': {"de": "Krasue", "it": "Krasue", "ru": "Красу", "zh": "克拉苏", "ja": "ガスー", "ko": "끄라스"},
    'The First': {"de": "Erste", "it": "Primo", "ru": "Первый", "zh": "一号", "ja": "ファースト", "ko": "퍼스트"},
    'The Slasher': {"de": "Schlitzer", "it": "Squartatore", "ru": "Слэшер", "zh": "杀人魔", "ja": "スラッシャー", "ko": "슬래셔"},
    'The Judgment': {"de": "Urteil", "it": "Giudizio", "ru": "Правосудие", "zh": "审判者", "ja": "ジャッジメント", "ko": "심판"},
    'The Terrifier': {"de": "Terrifier", "it": "Terrifier", "ru": "Ужасающий", "zh": "断魂小丑", "ja": "テリファー", "ko": "테리파이어"},
}
KILLER_OK = -3.0          # listed killers fit about +1, a killer missing from the list -22 and worse
# text as read vs a listed name (without "The"): this alike, and this much more than the best name of any OTHER killer.
# 1.57.206 (before 0.88/0.12, against the next name): "Thenursenra" 0.77 and "The Norse Ee" 0.67 are the Nurse; with a
# gap of 0.15 a Hag missing from the list would be the Pig
FUZZY_OK, FUZZY_GAP = 0.65, 0.20
KILLER_CATEGORIES = ("BRUTALITY", "DEVIOUSNESS", "HUNTER", "SACRIFICE")
SURVIVOR_CATEGORIES = ("OBJECTIVES", "SURVIVAL", "ALTRUISM", "BOLDNESS")

# (from the right edge, to the right edge) in 16:9 widths, (top, bottom) in heights
BUTTON_ZONE = (0.275, 0.10, 0.878, 0.942)
NAME_ZONE = (0.275, 0.13, 0.950, 0.985)
TIME_ZONE = (0.13, 0.02, 0.950, 0.985)
# result screen: category headers, (from the left edge, to) in 16:9 widths. 1.57.140: since a DBD patch about
# 27.11.2026 the headers sit ~27 px lower (3440×1440: rows 326–348, before 300–321) and their columns wider – the
# zone holds both (own recordings, 40 rounds: every role read before still read, the new ones too, none mid-match)
RESULT_ZONE = (0.05, 0.44, 0.205, 0.245)
# the cross-play globe: right of "x1.00", above the right end of the button (same units as BUTTON_ZONE)
CROSSPLAY_ZONE = (0.075, 0.030, 0.825, 0.878)
GLOBE_W = (0.009, 0.020)      # width of the globe in 16:9 widths (measured 0.0128)
GLYPH_H = (0.004, 0.010)      # 1.6.2: height of the "x1.00" digits in 16:9 widths (measured 0.0067)
# 1.8.61: window narrower than 16:9 – the rows below the button sit higher by this share of the height beyond 16:9
# (user screenshot 1714×1360: 10–22 px read everything, 0.04 × 396 px ≈ 16 px is the middle)
NARROW_LIFT = 0.04


def _vw(W, H):
    return min(W, H * 16 / 9)


def _right_box(zone, W, H):
    """Zone at the lower right of the window: x from the right edge in 16:9 widths, y in 16:9 heights from the
    bottom – a window narrower than 16:9 (user screenshot 1714×1360) scales DBD's menus to the width and keeps
    the lobby button at the bottom edge, a little higher than the width alone says (NARROW_LIFT); 16:9 and
    wider: the same as fractions of H."""
    r0, r1, y0, y1 = zone
    vw = _vw(W, H)
    vh = vw * 9 / 16
    x0, x1 = int(W - r0 * vw), int(W - r1 * vw)
    lift = NARROW_LIFT * max(0.0, H - vh)
    top, bottom = int(H - (1 - y0) * vh - lift), int(H - (1 - y1) * vh - lift)
    return x0, top, max(1, x1 - x0), max(1, bottom - top)


def plain_name(text: str) -> str:
    """A name not on the list, as read: letters and spaces only, "THE FOO" -> "The Foo"."""
    words = re.sub(r"[^A-Za-z' ]+", " ", text or "").split()
    return " ".join(w.capitalize() for w in words)


def killer_label(name: str) -> str:
    """Short form for tables: "The Nurse" -> "Nurse" – 1.50: in the language of the user interface ("Медсестра")
    when KILLER_NAMES has it; what is stored and matched stays the English name."""
    own = (KILLER_NAMES.get(name) or {}).get(current_language())
    return own or killer_label_en(name)


def killer_label_en(name: str) -> str:
    """The English short form – for what other people read (YouTube titles)."""
    return name[4:] if name.startswith("The ") else name


def _core(name: str) -> str:
    s = fold(name)
    return s[3:] if s.startswith("THE") and len(s) > 6 else s


@functools.lru_cache(maxsize=512)
def fuzzy_killer(text: str, names: tuple | None = None) -> str | None:
    """A listed name the text as read is very close to (user 1.61: "HILLILLY" in a small window – "THE" and a
    letter lost, the lexicon fit too low). Only when one killer is clearly the best: a new killer stays as read.
    1.57.206: an outfit counts for its killer – two names of the same one do not stand in each other's way."""
    names = names or tuple(KILLERS) + tuple(SKINS)
    key = _core(text or "")
    if len(key) < 5:
        return None
    best = {}                                         # killer -> (how alike, the name that is)
    for n in names:
        fit = (difflib.SequenceMatcher(None, key, _core(n)).ratio(), n)
        who = SKINS.get(n, n)
        best[who] = max(best.get(who, fit), fit)
    (top, name), *others = sorted(best.values(), reverse=True)
    second = others[0][0] if others else 0.0
    return name if top >= FUZZY_OK and top - second >= FUZZY_GAP else None


def resolve_killer(name: str, aliases: dict) -> str:
    """The killer behind a name as read (skin / unknown name) – user assignments keyed by fold(name),
    so "MURDEROUSGRIZZLY" and "Murderous Grizzly" are the same; else a name read with a slip that is very close
    to a listed killer ("Hillilly" from before 1.61) counts for it."""
    if not name:
        return name
    own = (aliases or {}).get(fold_any(name))         # CR-006: fold_any = fold for Latin names (old keys stay)
    if own:
        return own
    if name in KILLERS:
        return name
    hit = fuzzy_killer(name)
    return SKINS.get(hit, hit) if hit else name


def corner_box(W: int, H: int):
    """(x, y, w, h) of the part of the window the lobby reader needs (one grab)."""
    boxes = [_right_box(z, W, H) for z in (BUTTON_ZONE, NAME_ZONE, TIME_ZONE)]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)
    return x0, y0, x1 - x0, y1 - y0


def keep_free(W: int, H: int):
    """(x, y, w, h) of what no window of ours should cover in the lobby: the button, the time and the cross-play globe over it."""
    a, b = corner_box(W, H), crossplay_box(W, H)
    x0, y0 = min(a[0], b[0]), min(a[1], b[1])
    return x0, y0, max(a[0] + a[2], b[0] + b[2]) - x0, max(a[1] + a[3], b[1] + b[3]) - y0


def result_box(W: int, H: int):
    x0, x1, y0, y1 = RESULT_ZONE
    vw = _vw(W, H)
    return int(x0 * vw), int(y0 * H), int((x1 - x0) * vw), int((y1 - y0) * H)


def crossplay_box(W: int, H: int):
    """(x, y, w, h) of the cross-play globe's zone (a second small grab next to corner_box)."""
    return _right_box(CROSSPLAY_ZONE, W, H)


def crossplay_off(img, W: int, H: int):
    """Is cross-play switched off? ``img``: the picture of crossplay_box(W, H) (BGR).
    True: a globe with the red cross at its lower right. False: no globe, the multiplier "x1.00" is the
    rightmost thing – 1.6.2, the user's screenshots: with cross-play **on** DBD shows no globe at all (the text
    moves right into its place; before, the reader waited for a globe without a cross and always said "can't
    tell"); a globe without the cross counts as on, too. None: neither (another screen, hidden by something) or
    red all over the zone (a red-tinted lobby) – can't tell."""
    if img is None or img.size == 0 or img.ndim != 3:
        return None
    a = img[..., :3].astype(np.int16)
    b, g, r = a[..., 0], a[..., 1], a[..., 2]
    hi, lo = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    bright = (lo >= 165) & (hi - lo <= 45)                     # the globe's white lines
    cols = np.nonzero(bright.any(axis=0))[0]
    if cols.size == 0:
        return None
    x1 = int(cols[-1])                                         # the globe is the rightmost bright thing;
    x0 = x1                                                    # "x1.00" to its left is a separate run
    for c in cols[::-1]:
        if x0 - c > 2:
            break
        x0 = int(c)
    rows = np.nonzero(bright[:, x0:x1 + 1].any(axis=1))[0]
    y0, y1 = int(rows[0]), int(rows[-1])
    w, h = x1 - x0 + 1, y1 - y0 + 1
    vw = _vw(W, H)
    if not (GLOBE_W[0] * vw <= w <= GLOBE_W[1] * vw) or not 0.7 <= w / h <= 1.4:
        return False if _digits_end(bright, vw) else None
    if bright[y0:y1 + 1, x0:x1 + 1].sum() < 0.2 * w * h:
        return None
    red = (r >= 150) & (g <= 80) & (b <= 80) & (r - np.maximum(g, b) >= 90)
    # the cross sits on the globe's lower right edge
    bx0, bx1 = x0 + int(0.45 * w), min(img.shape[1], x1 + 1 + int(0.35 * w))
    by0, by1 = y0 + int(0.45 * h), min(img.shape[0], y1 + 1 + int(0.35 * h))
    inside = int(red[by0:by1, bx0:bx1].sum())
    outside = int(red.sum()) - inside
    if outside > max(inside, 0.02 * w * h):
        return None                                            # red elsewhere too: not the cross
    return inside >= max(4, 0.04 * w * h)


def _digits_end(bright, vw) -> bool:
    """The bright things at the right end of the zone are digits ("x1.00", "x2.5" … – the multiplier varies;
    cross-play on): the last two runs of bright columns (the decimal point left out) are glyph-high, narrower
    than high and stand on the same line."""
    cols = np.nonzero(bright.any(axis=0))[0]
    runs, start = [], None
    for i, c in enumerate(cols):
        if start is None:
            start = c
        if i + 1 == len(cols) or cols[i + 1] - c > 1:
            rows = np.nonzero(bright[:, start:c + 1].any(axis=1))[0]
            runs.append((int(start), int(c), int(rows[0]), int(rows[-1])))
            start = None
    tall = max((y1 - y0 + 1 for _x0, _x1, y0, y1 in runs), default=0)
    runs = [r for r in runs if r[3] - r[2] + 1 >= tall / 2]       # the decimal point is no digit ("x1.5")
    if len(runs) < 2:
        return False
    for x0, x1, y0, y1 in runs[-2:]:
        h = y1 - y0 + 1
        if not (GLYPH_H[0] * vw <= h <= GLYPH_H[1] * vw) or x1 - x0 + 1 > 1.2 * h:
            return False
    return abs(runs[-1][3] - runs[-2][3]) <= 2


_CLOCK = re.compile(r"(\d{1,2})\s*[:.;：]+\s*(\d{2})")     # OCR sometimes doubles the colon
# DBD's estimate after "EST." ("0:06 EST. 4:39", "EST. 1:02:03"): only a clean m:ss or h:mm:ss up to the end of the
# text counts – OCR noise ("0:-01", "4:3", "4:39x", letters for digits) gives no estimate, never a guessed number
_EST = re.compile(r"EST\.?\s*(\d{1,2}):(\d{2})(?::(\d{2}))?\s*$")
EST_MAX = 3 * 3600        # an estimate above this is a misread (QueueTracker.MAX_SEARCH ends a search there anyway)


def parse_est(text: str) -> float | None:
    """Seconds of DBD's queue estimate in the text under the button ("0:06 EST. 4:39" -> 279), None when there is
    none or it does not read cleanly. "EST. 0:00" (DBD before it knows) is no estimate either."""
    up = (text or "").upper()
    m = _EST.search(up) if up.count("EST") == 1 else None      # two "EST" = a garbled read
    if not m:
        return None
    a, b, c = int(m.group(1)), int(m.group(2)), m.group(3)
    if c is None:
        if b >= 60:
            return None
        sec = a * 60 + b
    else:
        if b >= 60 or int(c) >= 60:
            return None
        sec = a * 3600 + b * 60 + int(c)
    return float(sec) if 0 < sec <= EST_MAX else None


@dataclass
class LobbyView:
    button: str | None = None       # play | cancel | ready | None (no lobby button)
    fit: float | None = None
    name: str = ""                  # text left below the button (killer name)
    time_text: str = ""             # text right below the button (waited time + EST. / countdown)
    killer: str = ""                # name from KILLERS, or the name as read if it is not on the list
    crossplay_off: bool | None = None   # the globe next to the button: True = red cross (1.2.20)

    @property
    def has_name(self) -> bool:
        return sum(ch.isalpha() and ch.isascii() for ch in self.name) >= 4

    @property
    def has_est(self) -> bool:
        return "EST" in self.time_text.upper()

    @property
    def has_clock(self) -> bool:
        return bool(_CLOCK.search(self.time_text))

    @property
    def elapsed(self) -> float | None:
        """Time already waited as shown by DBD ("7:29" before "EST.")."""
        if not self.has_est:
            return None
        m = _CLOCK.search(self.time_text.upper().split("EST")[0])
        if not m or int(m.group(2)) >= 60:
            return None
        return int(m.group(1)) * 60 + int(m.group(2))

    @property
    def countdown(self) -> float | None:
        """Seconds left on the lobby countdown ("00:53"), lobby screens only."""
        if self.kind != "lobby":
            return None
        m = _CLOCK.search(self.time_text)
        return int(m.group(1)) * 60 + int(m.group(2)) if m and int(m.group(2)) < 60 else None

    @property
    def kind(self) -> str | None:
        """play | search | lobby | custom | None"""
        if self.button == "play":
            return "play"
        if self.button == "cancel" and self.has_est:
            return "search"
        if self.button in ("cancel", "ready") and self.has_clock:
            return "lobby"
        if self.button == "ready" and not self.has_name and not self.time_text.strip():
            return "custom"
        return None

    @property
    def role(self) -> str | None:
        if self.kind not in ("search", "lobby"):
            return None
        return "killer" if self.has_name else "survivor"


class LobbyReader:
    def __init__(self, recognizer):
        self.rec = recognizer
        self.scorer = LexiconScorer([fold(w) for w in BUTTON_WORDS])
        self._names = list(KILLERS) + list(SKINS)
        self.killers = LexiconScorer([fold(k) for k in self._names])

    def read(self, corner, W: int, H: int) -> LobbyView:
        """``corner``: the picture of corner_box(W, H)."""
        view = LobbyView()
        if corner is None or corner.size == 0:
            return view
        cx, cy = corner_box(W, H)[:2]

        def crop(zone):
            x, y, w, h = _right_box(zone, W, H)
            return corner[max(0, y - cy):max(0, y - cy) + h, max(0, x - cx):max(0, x - cx) + w]

        b = crop(BUTTON_ZONE)
        if b.size == 0:
            return view
        g = self.rec.groups(self.rec.probs(b))
        s = self.scorer.score(g)
        view.fit = float(s.max() - best_path_logp(g))
        if view.fit < BUTTON_OK:
            return view
        view.button = BUTTON_WORDS[int(s.argmax())].lower()
        if view.button != "play":
            for zone, attr in ((NAME_ZONE, "name"), (TIME_ZONE, "time_text")):
                img = crop(zone)
                if img.size:
                    p = self.rec.probs(img)
                    setattr(view, attr, self.rec.text(p).strip())
                    if attr == "name" and view.has_name:
                        view.killer = self.killer_name(self.rec.groups(p), view.name)
        return view

    def killer_name(self, groups, text: str) -> str:
        s = self.killers.score(groups)
        if len(s) and float(s.max() - best_path_logp(groups)) >= KILLER_OK:
            name = self.killers.strings[int(s.argmax())]
            hit = next(n for n in self._names if fold(n) == name)
            return SKINS.get(hit, hit)                   # an outfit counts for its killer
        hit = self.fuzzy_killer(text)
        return SKINS.get(hit, hit) if hit else plain_name(text)

    def fuzzy_killer(self, text: str) -> str | None:
        return fuzzy_killer(text, tuple(self._names))

    def result_role(self, img) -> str | None:
        """Role from the category headers of the result screen (picture of result_box)."""
        if img is None or img.size == 0:
            return None
        text = fold(self.rec.text(self.rec.probs(img)))
        self.last_result_text = text                 # 1.11.1: shown in the diagnosis when no role came out
        killer = sum(w in text for w in KILLER_CATEGORIES)
        survivor = sum(w in text for w in SURVIVOR_CATEGORIES)
        if killer >= 2 and survivor == 0:
            return "killer"
        if survivor >= 2 and killer == 0:
            return "survivor"
        return None


# ------------------------------------------------------------------ 1.38.14: an unchanged corner is not read again
STEADY_PIXEL = 24         # grey difference (0–255) from which a pixel of the corner counts as changed
STEADY_COUNT = 0          # more changed pixels than this: the corner changed (noise σ 4 / JPEG 70: 0 pixels)
LOBBY_STEADY_S = 5.0      # an unchanged corner is still read again after this long


class SteadyCorner:
    """The lobby corner as it was at the last real reading (LobbyReader.read: 100–400 ms CPU per look, measured
    1.38.14). ``reuse`` gives a copy of that reading while the corner is unchanged and the reading is younger than
    ``max_age``; otherwise None – then the caller reads and hands the result to ``remember``. Compared with the
    corner of the *reading* (not of the previous look), so a slow change still counts. Pure: numpy only."""

    def __init__(self, pixel: int = STEADY_PIXEL, count: int = STEADY_COUNT, max_age: float = LOBBY_STEADY_S):
        self.pixel, self.count, self.max_age = pixel, count, max_age
        self._grey = None
        self._view = None
        self._t = -1e9
        self.reused = 0                    # looks answered from the last reading (diagnosis)

    @staticmethod
    def _small(corner):
        g = np.asarray(corner)             # full size: a thin stroke of a digit must not fall between the rows
        if g.ndim == 3:
            g = g[..., :3].astype(np.int16).sum(axis=2) // 3
        return g.astype(np.int16)

    def reuse(self, corner, tick: float):
        if self._view is None or corner is None or tick - self._t >= self.max_age:
            return None
        g = self._small(corner)
        if g.shape != self._grey.shape:
            return None
        if np.count_nonzero(np.abs(g - self._grey) > self.pixel) > self.count:
            return None
        self.reused += 1
        return replace(self._view)         # a copy: the worker sets crossplay_off on it

    def remember(self, corner, view, tick: float):
        self._grey = self._small(corner) if corner is not None else None
        self._view = replace(view) if self._grey is not None else None
        self._t = tick


# ------------------------------------------------------------------ queue logic (pure)
@dataclass
class Found:
    t: float                         # when the lobby was found
    wait: float | None               # seconds from starting the search to the lobby (None: custom game)
    role: str | None
    custom: bool = False
    killer: str = ""                 # the own killer (role killer only)
    crossplay_off: bool | None = None   # cross-play was off while searching / in the lobby (None: not seen)
    cross_looks: tuple = (0, 0)         # 1.5.5: looks that showed the globe (with the red cross, without)
    est: float | None = None            # DBD's queue estimate ("EST.") at the start of the search, seconds


@dataclass
class QueueTracker:
    """Turns single looks at the lobby button into: search started, cancelled, lobby found.

    A new state needs CONFIRM looks in a row (one misread word must not end a search). Looks without
    a lobby button (other menus, loadout, store …) change nothing: the search keeps running there.
    """
    CONFIRM: int = 2
    REMIND: float = 15                # lobby countdown at/below this and READY not pressed -> remind once
    MAX_SEARCH: float = 3 * 3600      # a "search" older than this is stale (DBD closed meanwhile …)
    QUICK_LOBBY_S: float = 3.0        # 1.5.5: READY with nothing below at most this long after PLAY / a search look
    UNCONFIRMED_S: float = 300.0      # 1.8.71: a search/lobby look at most this old stands in for an unconfirmed lobby
    state: str = "idle"               # idle | search | lobby | custom
    role: str | None = None
    search_start: float | None = None
    found: Found | None = None
    _pending: tuple | None = None     # (kind, count, first t)
    _reminded: bool = False
    _starts: list = field(default_factory=list)
    _killers: dict = field(default_factory=dict)   # name -> looks (the most read one wins)
    _cross: dict = field(default_factory=dict)     # cross-play off? -> looks while searching / in the lobby
    _cross_last: bool | None = None                # … and the last look that could tell (PLAY screen too)
    _last_button: tuple | None = None              # (kind, t) of the last look that showed a lobby button
    _cross_run: dict = field(default_factory=dict)   # cross-play looks since _pending was last restarted
    _round_t: float | None = None                  # 1.8.71: when the last match began (round_started)
    _est_reads: list = field(default_factory=list)  # estimates read in this search's looks, in order
    EST_CONFIRM: int = 2              # the same estimate in this many looks – one misread look gives none

    @property
    def killer(self) -> str:
        return max(self._killers, key=self._killers.get) if self.role == "killer" and self._killers else ""

    CROSS_SHARE: float = 1 / 3        # 1.5.5: looks with the red cross needed among the looks that showed the globe

    @property
    def cross_looks(self) -> tuple:
        return self._cross.get(True, 0), self._cross.get(False, 0)

    @property
    def crossplay_off(self) -> bool | None:
        """Cross-play off for the search / lobby at hand: decided by the looks since the search started, else by
        the last look that showed the globe (the PLAY screen before). 1.5.5 (user: farming rounds with a long
        search not recognised): the red cross is read with strict colour limits, so a look that misses it is far
        likelier than one that invents it – CROSS_SHARE of the looks with the cross are enough, not a majority."""
        off, on = self.cross_looks
        if off or on:
            return off >= max(1, (off + on) * self.CROSS_SHARE)
        return self._cross_last

    def update(self, view: LobbyView | None, t: float) -> list:
        """Returns events: ("search",) ("cancel",) ("left",) ("found", Found) ("role", role)
        ("remind", seconds left). ("left",): back on PLAY from a lobby / custom game – the lobby found
        before is gone (left, dodged, or the match is over) and must not stick to anything."""
        events = []
        kind = view.kind if view is not None else None
        if kind == "custom" and (self.state in ("search", "lobby") or self._quick_lobby(t)
                                 or (self._pending is not None and self._pending[0] == "lobby")):
            # 1.64.4 (user: "Custom Game" in a normal match): a public lobby shows READY with nothing below until
            # its countdown starts, and again when someone leaves – a custom game never comes from a search.
            # 1.5.5 (user: farming rounds counted as custom games): with cross-play off the search often lasts
            # under two looks – READY right after the PLAY screen or a single search look is a lobby as well,
            # a custom game needs other screens (mode menu, create lobby) in between
            kind = "lobby"
        if kind is None:
            if self.state == "search" and self.search_start is not None and t - self.search_start > self.MAX_SEARCH:
                self._reset()
            return events
        self._last_button, before = (kind, t), self._last_button
        if self._pending and self._pending[0] == kind:
            self._pending = (kind, self._pending[1] + 1, self._pending[2])
        else:
            self._pending, self._cross_run = (kind, 1, t), {}
        role = view.role
        if role is None and kind == "lobby" and view.kind == "custom" and before is not None:
            role = "killer" if view.has_name else "survivor"   # 1.5.5: a lobby, read like any lobby look
        if role == "killer" and view.killer:
            self._killers[view.killer] = self._killers.get(view.killer, 0) + 1
        if view.crossplay_off is not None:
            self._cross_last = view.crossplay_off
            if kind in ("search", "lobby"):
                self._cross[view.crossplay_off] = self._cross.get(view.crossplay_off, 0) + 1
                self._cross_run[view.crossplay_off] = self._cross_run.get(view.crossplay_off, 0) + 1
        if role and role != self.role and kind in ("search", "lobby"):
            self.role = role
            events.append(("role", role))
        if kind == "search":
            el = view.elapsed
            if el is not None and 0 <= el < self.MAX_SEARCH:
                self._starts.append(t - el)          # DBD's own counter: exact even if the start was missed
            est = parse_est(view.time_text)
            if est is not None:
                self._est_reads.append(est)
        if (kind == "lobby" and self.state == "lobby" and view.button == "ready" and not self._reminded
                and view.countdown is not None and 0 < view.countdown <= self.REMIND):
            self._reminded = True                    # READY still not pressed, the lobby is about to start
            events.append(("remind", view.countdown))
        if self._pending[1] < self.CONFIRM or self._state_of(kind) == self.state:
            if kind == "play" and self._pending[1] >= self.CONFIRM:
                self._reset()                        # 1.57.174: a search seen once and cancelled – its start time and
            return events                            # killer went into the next one
        first = self._pending[2]
        if kind == "search":
            if self.state != "search":               # a new search: count its looks afresh – only the looks of
                self._cross = dict(self._cross_run)  # this run (1.5.5: the first looks were thrown away before)
            self.state = "search"
            if not self._starts:
                self._starts.append(first)
            self.search_start = sorted(self._starts)[len(self._starts) // 2]
            events.append(("search",))
        elif kind == "lobby":
            wait = None
            if self.state == "search" and self.search_start is not None:
                start = sorted(self._starts)[len(self._starts) // 2] if self._starts else self.search_start
                wait = max(0.0, first - start)
            elif self._starts:                       # 1.5.5: a single search look with DBD's counter is enough
                wait = max(0.0, first - sorted(self._starts)[len(self._starts) // 2])
            self.found = Found(first, wait, self.role, killer=self.killer, crossplay_off=self.crossplay_off,
                               cross_looks=self.cross_looks, est=self.est if wait is not None else None)
            self.state = "lobby"
            self._reminded = False
            self._starts, self._est_reads = [], []
            events.append(("found", self.found))
        elif kind == "custom":
            self.found = Found(first, None, None, custom=True)
            self.state = "custom"
            self.role = None
            self._starts, self._killers, self._est_reads = [], {}, []
            events.append(("found", self.found))
        elif kind == "play":
            if self.state == "search":
                events.append(("cancel",))
            elif self.state in ("lobby", "custom"):
                events.append(("left",))
                self.found = None
            self._reset()
        return events

    def lobby_for_round(self, t: float) -> Found | None:
        """1.8.71 (user log: "Lobby found" → "Started searching" → banner → "lobby not seen", and rounds with no lobby
        line at all – all farming rounds): the lobby a match now starting came from. The confirmed one if there is
        one; else, when the last look at the lobby button since the previous match showed a search or a lobby (with
        cross-play off it fills in seconds, the second look of a lobby never comes), what those looks told – role,
        killer, cross-play – without a waiting time. Never for a custom game."""
        if self.found is not None:
            return self.found
        lb = self._last_button
        if (lb is None or lb[0] not in ("search", "lobby") or self.state == "custom"
                or not 0 <= t - lb[1] <= self.UNCONFIRMED_S or (self._round_t is not None and lb[1] <= self._round_t)):
            return None
        return Found(lb[1], None, self.role, killer=self.killer, crossplay_off=self.crossplay_off,
                     cross_looks=self.cross_looks)

    def round_started(self, t: float | None = None):
        """1.8.43 (QA audit, user: "Custom Games mit Bots"): a match began – the lobby it came from is used up.
        After a custom match DBD goes straight back to the same custom lobby, with no PLAY screen between: the
        state stayed "custom", no second "found" came, and the next round was stored as a public one (kills,
        records, no early recording). From idle, the next lobby looks confirm it again. The last button (instant
        lobby after PLAY vs. custom game) and the last cross-play look stay."""
        self._reset()
        self._pending, self.found, self._reminded = None, None, False
        if t is not None:
            self._round_t = t

    @staticmethod
    def _state_of(kind):
        return {"play": "idle"}.get(kind, kind)

    def _quick_lobby(self, t: float) -> bool:
        """READY with nothing below right after the PLAY screen or a search look (even a single one): the
        matchmaking was instant (cross-play off, farming) – a public lobby, not a custom game."""
        lb = self._last_button
        return lb is not None and lb[0] in ("play", "search") and 0 <= t - lb[1] <= self.QUICK_LOBBY_S

    @property
    def est(self) -> float | None:
        """DBD's estimate at the start of this search: the first value read in EST_CONFIRM looks (the estimate shown
        when the search began – DBD may change it later), None until then."""
        seen = {}
        for v in self._est_reads:
            seen[v] = seen.get(v, 0) + 1
            if seen[v] >= self.EST_CONFIRM:
                return v
        return None

    def _reset(self):
        self.state, self.search_start, self._starts, self.role, self._killers = "idle", None, [], None, {}
        self._cross, self._est_reads = {}, []

    def take(self, t: float, max_age: float = 900.0) -> Found | None:
        """The lobby that led to the match now starting (once)."""
        f, self.found = self.found, None
        return f if f is not None and 0 <= t - f.t <= max_age else None
