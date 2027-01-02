"""Mixin of App: the Qt control window (since 1.51; since 1.57 the only one – Tk is gone).

The tabs and dialogs are a UI model (uimodel.py) built by the App; the Qt window draws them. Pages are either
hand-made (qt_window.SPECS, widgets named with ``_reg``) or built from a tab's structure (``ui_layout``, AUTO_PAGES).
``_qt_refresh`` pushes the state (from ``_tick_overlay``, 4×/s), clicks arrive as ("ui", action, arg) in
``self.events`` and are done on the model (``_qt_event`` from ``_poll``).
"""
from __future__ import annotations

import logging
import os
import time
import traceback


from . import __version__, i18n, mapnotes, mapprofile, obsrec, overview, tooltip
from . import uimodel as ui
from .appconst import WARM_STEP_MS
from .capture import IS_WIN, foreground_root, is_game_window
from .diagnose import home_masked
from .i18n import _
from .lobby import killer_label
from .mainloop import MainLoop
from .pictures import open_picture

log = logging.getLogger("fogscout")

WARM_AFTER_MS = 300                  # 1.3.4: pages laid out once after the start (1.8.72: built here, so sooner)
WARM_QUIET_S = 0.4                   # 1.25: no warm-up step this soon after a click or key (_ui_refresh_t)
WARM_EXTRA_RETRY_MS = 60000         # 1.57.100: a round runs – the background pictures wait this long
WARM_HIDDEN_MS = 2000                # 1.50.4: a tray start looks this often whether the window was opened yet
GEOMETRY_DELAY = 1.0          # s after the last move/resize before the size is saved
QT_HOTKEYS = {"scan": "scan_now", "reject": "reject_map"}
PREVIEW_PX = 900              # map preview on the maps page: picture scaled to fit this box first
THUMB_CACHE = os.path.join("cache", "thumbs")     # 1.8.72: the tiles' small pictures (thumbs.py), gitignored


def ui_shown(w) -> bool:
    """The widget and all its frames up to the tab or the dialog are placed (a row hidden with pack_forget is not)."""
    # 1.11.14: a notebook inside a page hidden itself (pack_forget) counts too; a window's own notebook is shown
    first = not (isinstance(w, ui.Notebook) and (w.master is None or isinstance(w.master, (ui.Root, ui.Toplevel))))
    top = w
    while w is not None and (first or not isinstance(w, (ui.Notebook, ui.Toplevel))):
        closed = w is not top and getattr(w, "_dbdms_opens", False)      # a closed card hides what is in it by itself: the search
        if not closed and (not w.winfo_exists() or not w.winfo_manager()):       # has to know what is in there (calculator)
            return False
        w, first = w.master, False
    return True


def _side(w) -> str:
    try:
        return str(w.pack_info().get("side", "top"))
    except ui.UIError:                         # not packed (yet): shown later like a line of its own
        return "top"


KINDS = ((ui.Treeview, "table"), (ui.Checkbutton, "check"), (ui.Button, "button"), (ui.Combobox, "combo"),
         (ui.Scale, "slider"), (ui.Entry, "entry"), (ui.Radiobutton, "radio"), (ui.Log, "log"),
         (ui.Chart, "chart"), (ui.Dashboard, "dashboard"), (ui.Tiles, "tiles"), (ui.Regions, "regions"), (ui.Rounds, "rounds"),
         (ui.Heatmap, "heatmap"), (ui.Course, "course"),
         (ui.Elements, "elements"), (ui.Anchors, "anchors"),          # 1.46: before Preview (subclasses)
         (ui.Painted, "view"), (ui.Preview, "preview"), (ui.Swatches, "swatches"), (ui.Host, "host"))


def ui_layout(w, reg: dict):
    """The structure of a tab (or dialog) as nested nodes for the Qt window: {"kind", "key", "children", "side",
    ...}. Every node's key (the widget's path) goes into ``reg`` – the widgets the Qt page may read and press."""
    key = str(w)
    if isinstance(w, ui.Notebook):
        reg[key] = w
        pages = [w.nametowidget(t) for t in w.tabs()]
        try:                                    # packed to fill: the tabs take the page's height (statistics)
            fill = bool(w.pack_info().get("expand"))
        except ui.UIError:                      # 1.11.14: hidden for now (empty statistics) – how it was packed
            fill = bool(getattr(w, "_pack", {}).get("expand"))
        return {"kind": "tabs", "key": key, "fill": fill, "segments": bool(getattr(w, "_dbdms_segments", False)),
                "nobar": bool(getattr(w, "_dbdms_no_bar", False)),
                "children": [n for n in (ui_layout(p, reg) for p in pages) if n]}
    kind = next((k for cls, k in KINDS if isinstance(w, cls)), None)
    note = False
    if kind is None and isinstance(w, ui.Label):
        style = str(w.cget("style"))
        note = style == "Note.TLabel"             # 1.23: a hint that warns (amber, QSS class "note")
        kind = ("image" if hasattr(w, "_dbdms_pil") else "big" if style == "Big.TLabel"
                else "hint" if style in ("Dim.TLabel", "Note.TLabel") else "label")
    if kind == "button" and getattr(w, "_dbdms_hotkey", None):     # 1.57.128: records a hotkey in place
        kind = "hotkey"
    if kind is not None:
        reg[key] = w
        node = {"kind": kind, "key": key, "side": _side(w)}
        if getattr(w, "_dbdms_switch", False):       # 1.57.128: a tick box drawn as an on / off switch
            node["switch"] = True
        if note:
            node["note"] = True
        if getattr(w, "_dbdms_px", None):            # 1.51: a choice of fixed width (the calculator's perk rows)
            node["px"] = int(w._dbdms_px)
        if getattr(w, "_dbdms_px_max", None):        # 1.55: … that grows to this width where its row has room
            node["px_max"] = int(w._dbdms_px_max)
        if getattr(w, "_dbdms_like", None):          # FSC-0111: other words the button can have: it is as wide as the longest
            node["like"] = [str(t) for t in w._dbdms_like]
        if getattr(w, "_dbdms_short", None):         # … a label of one line that ends in „…“
            node["short"] = True
        if getattr(w, "_dbdms_look", None):          # FSC-0113: a control of a row of qt_boards
            node["look"] = w._dbdms_look
        if getattr(w, "_dbdms_slot", None):          # 1.57.95: drawn as a place of a build (the calculator)
            node["slot"] = str(w._dbdms_slot)
        if getattr(w, "_dbdms_name", None):          # 1.55.7: the accessible name of a choice without a label
            node["name"] = str(w._dbdms_name)
        if getattr(w, "_dbdms_fold", None):          # 1.38.13: shut behind a fold (qt_pages.make_fold)
            node["fold"] = w._dbdms_fold
        if isinstance(w, ui.Treeview):           # packed without expand: as tall as its rows (server regions)
            try:
                node["fit"] = not w.pack_info().get("expand")
            except ui.UIError:
                node["fit"] = False
        if isinstance(w, ui.Host):               # 1.12.2: packed with expand – takes the free height (gallery)
            try:
                node["grow"] = bool(w.pack_info().get("expand"))
            except ui.UIError:
                node["grow"] = False
        return node
    nodes = []
    grid = False
    for c in w.winfo_children():
        if getattr(c, "_dbdms_slider_part", False):    # name/value of a _slider row: part of the slider control
            continue
        n = ui_layout(c, reg)
        if n is not None:
            n["side"] = _side(c)                    # how this child sits in this frame
            if c.winfo_manager() == "grid":         # e.g. the game languages: a grid of check boxes
                info = c.grid_info()
                n["cell"] = (int(info.get("row", 0)), int(info.get("column", 0)))
                n["span"] = max(1, int(info.get("columnspan", 1) or 1))          # 1.8.8: a hint below two cells
                sticky = str(info.get("sticky", ""))
                n["wide"] = "w" in sticky and "e" in sticky                       # stretched across its column
                grid = True
            nodes.append(n)
    if not nodes:
        return None
    reg[key] = w
    kind = "card" if isinstance(w, ui.LabelFrame) else "box"
    node = {"kind": kind, "key": key, "side": _side(w), "children": nodes, "grid": grid,
            "row": not grid and any(n["side"] in ("left", "right") for n in nodes)}
    if getattr(w, "_dbdms_beside", None) and len(nodes) == 2:    # 1.55: two columns beside each other on a wide
        node["beside"] = int(w._dbdms_beside)                    # page (the calculator: choices | result)
    if getattr(w, "_dbdms_player", None):        # FSC-0080: tiles and a player; the row takes the free height of the page
        node["player"] = node["grow_row"] = True
    for name in ("bar", "corner", "steady", "titlerow"):    # FSC-0111: a card of one line; controls beside the tabs; a row that
        # never wraps; FSC-0125: controls beside the page's title
        if getattr(w, "_dbdms_" + name, False):
            node[name] = True
    if getattr(w, "_dbdms_board", None):         # FSC-0113: drawn by qt_boards
        node["board"] = w._dbdms_board
    if getattr(w, "_dbdms_head", False):         # FSC-0116: rows, the second of them beside another one (HeadRows)
        node["head"] = True
    if getattr(w, "_dbdms_wrap", False):         # 1.57.200: a row of small groups that wraps like one of controls
        node["wrap"] = True
    return node


def ui_state(w) -> dict:
    """What a Qt control needs to show a widget of the UI model (text, value, enabled, shown)."""
    st = {"visible": ui_shown(w)}
    lines = getattr(w, "_dbdms_lines", None)
    if lines is not None:                         # the log: its entries (ts, category, text), filtered
        entries, dark = lines()
        st.update(lines=entries, dark=dark, rev=getattr(w, "_dbdms_rev", 0))
        return st
    if isinstance(w, ui.Preview):
        st.update(data=w.source())
        return st
    if isinstance(w, ui.Host):
        return st
    if getattr(w, "_dbdms_fill", None) is not None:
        st["fill"] = w._dbdms_fill()
    if isinstance(w, ui.Swatches):
        st.update(values=[tuple(v) for v in w.values], current=w.current, dark=w.dark)
        return st
    if isinstance(w, (ui.Tiles, ui.Rounds)):
        st.update(data=w.data)
        return st
    if isinstance(w, (ui.Dashboard, ui.Heatmap, ui.Course, ui.Regions)):
        st.update(data=w.data, dark=w.dark)
        return st
    chart = getattr(w, "_dbdms_chart", None)
    if chart is not None:
        st.update(data=chart.data, dark=chart.dark, panels=chart.panels)
        return st
    if isinstance(w, ui.Notebook):
        st.update(tabs=[str(w.tab(t, "text")) for t in w.tabs()], index=w.index("current") if w.tabs() else 0)
        return st
    if isinstance(w, ui.Treeview):
        show = str(w.cget("show"))
        cols = [("#0", str(w.heading("#0", "text")), str(w.heading("#0", "anchor")))] if "tree" in show else []
        cols += [(c, str(w.heading(c, "text")), str(w.heading(c, "anchor"))) for c in w.cget("columns")]
        rows = w.rows()
        tags = {tag for r in rows for tag in r[4]}
        colours = {}
        for tag in tags:
            fg = str(w.tag_configure(tag, "foreground") or "")
            if fg:
                colours[tag] = fg
        stretch = next((i for i, c in enumerate(cols) if w.column(c[0], "stretch")), 0)   # e.g. the map name
        widths = [int(w.column(c[0], "width") or 0) for c in cols]
        st.update(columns=cols, rows=rows, selection=list(w.selection()), colours=colours, stretch=stretch,
                  widths=widths, hide=list(getattr(w, "_dbdms_hide", ())),
                  selectable=str(w.cget("selectmode")) != "none" or hasattr(w, "_dbdms_click"),
                  multi=str(w.cget("selectmode")) == "extended",          # 1.5.4: several rows at once
                  menu=hasattr(w, "_dbdms_menu"),                         # 1.8.10: right-click actions
                  open=hasattr(w, "_dbdms_open"),                         # 1.23: double-click / Enter
                  see=getattr(w, "_see", None),                           # 1.17.1: scroll a row into view
                  empty=getattr(w, "_dbdms_empty", ""),                   # 1.24.3: words when no row is shown
                  signs=list(getattr(w, "_dbdms_signs", ())))             # 1.25: ★ ⚑ ▶ drawn as glyphs
        return st
    if isinstance(w, ui.Scale):
        value = w.get()
        fmt = getattr(w, "_dbdms_fmt", "{:.0f}")
        cap = getattr(w, "_dbdms_cap", None)      # 1.8.24: from here on the element does not grow (bar full)
        text = fmt.format(value)
        if cap is not None and value > cap + 0.5:
            text += " → " + fmt.format(cap)
        st.update(value=value, lo=float(w.cget("from") or 0), hi=float(w.cget("to") or 100),
                  label=getattr(w, "_dbdms_label", ""), text=text, cap=cap)
        return st
    if isinstance(w, (ui.LabelFrame, ui.Label, ui.Button, ui.Checkbutton, ui.Radiobutton)):
        st["text"] = w.cget("text")
    if hasattr(w, "_dbdms_pil"):                  # a picture (dialog previews): the PIL image itself
        st["pil"] = w._dbdms_pil
    if getattr(w, "_dbdms_danger", False):       # 1.12.3: deletes or resets data (ui.danger)
        st["danger"] = True
    if getattr(w, "_dbdms_primary", False):      # 1.24: the main action (ui.primary)
        st["primary"] = True
    pressed = getattr(w, "_dbdms_pressed", None)
    if pressed is not None:                      # 1.46: a button that stays pressed (ui.pressed)
        st["pressed"] = bool(pressed())
    if getattr(w, "_dbdms_glyph", None):         # 1.24: a drawn sign before the text (ui.glyph)
        st["glyph"] = w._dbdms_glyph
        st["bare"] = bool(getattr(w, "_dbdms_bare", False))
    if hasattr(w, "_dbdms_level"):               # 1.24.3: a label's state colour (ui.level)
        st["level"] = w._dbdms_level
    if isinstance(w, (ui.Button, ui.Checkbutton, ui.Radiobutton, ui.Combobox, ui.Entry)):
        st["enabled"] = not w.instate(["disabled"])
        tip = getattr(w, "_dbdms_tip", None)
        st["tip"] = tip() if tip is not None else ""
    rec = getattr(w, "_dbdms_recording", None)
    if rec is not None:
        st["recording"] = bool(rec())
    if isinstance(w, (ui.Checkbutton, ui.Radiobutton)):
        st["value"] = w.instate(["selected"])
    elif isinstance(w, ui.Combobox):
        st.update(value=w.get(), values=[str(v) for v in w.cget("values") or ()], editable=w.editable())
        icons = getattr(w, "_dbdms_icons", None)
        if icons is not None:                    # 1.52: a picture file per value (the calculator's perks)
            st["icons"] = [icons(v) for v in st["values"]]
    elif isinstance(w, ui.Entry):
        st["value"] = w.get()
        st["placeholder"] = getattr(w, "_dbdms_placeholder", "")      # 1.2.19 (the log's search field)
        st["secret"] = bool(getattr(w, "_dbdms_secret", False))        # 1.4: shown as dots (OBS password)
    return st


COALESCED = {"place": 2, "resize": 2, "limit": 3}    # 1.44.2: drag kinds and how much of the value names the target


def coalesce_slot(action, arg):
    """(key, kind, target…) when ``arg`` is one step of a drag in the preview whose older steps may be dropped,
    else None – clicks, menus and nudges always count each."""
    if action != "act" or not isinstance(arg, tuple) or len(arg) != 2:
        return None
    key, value = arg
    if not isinstance(value, tuple) or not value or value[0] not in COALESCED:
        return None
    return (key,) + tuple(value[:COALESCED[value[0]]])


def ui_act(w, value=None):
    """A click/choice from the Qt window, done on the model widget – its own command runs as if clicked."""
    if isinstance(w, ui.Checkbutton):
        if value is None or bool(value) != w.instate(["selected"]):
            w.invoke()
    elif isinstance(w, (ui.Button, ui.Radiobutton)):
        w.invoke()
    elif isinstance(w, ui.Combobox):
        if w.instate(["disabled"]):
            return
        if value in [str(v) for v in w.cget("values") or ()]:
            w.set(value)
            w.event_generate("<<ComboboxSelected>>")
        elif w.editable():                        # typed into an editable choice (e.g. a new realm)
            w.set(str(value))
    elif isinstance(w, ui.Entry):
        if not w.instate(["disabled"]) and w.get() != str(value):
            w.replace(str(value))                 # 1.57.174: in one step – emptied first, a stored key was deleted
    elif isinstance(w, (ui.Preview, ui.Swatches, ui.Dashboard, ui.Course, ui.Regions)):
        if w.command is not None:
            w.command(value)
    elif isinstance(w, ui.Scale):
        w.set(float(value))                       # runs the slider's command (label + setting)
    elif isinstance(w, ui.Notebook):
        tabs = w.tabs()
        if isinstance(value, int) and 0 <= value < len(tabs):
            w.select(tabs[value])
    elif isinstance(w, ui.Treeview):
        what, arg = value
        if what == "sort":
            cmd = w.heading(arg, "command")
            if callable(cmd):
                cmd()
        elif what == "click" and w.exists(arg):
            click = getattr(w, "_dbdms_click", None)
            if click is not None:
                click(arg)
            elif str(w.cget("selectmode")) != "none":
                w.selection_set(arg)
                w.focus(arg)
                w.event_generate("<<TreeviewSelect>>")
        elif what == "select":                            # 1.5.4: the whole selection of a multi-select table
            w.selection_set([i for i in (arg or []) if w.exists(i)])
            w.event_generate("<<TreeviewSelect>>")
        elif what == "open" and w.exists(arg):            # 1.23: double-click / Enter on a row
            fn = getattr(w, "_dbdms_open", None)
            if fn is not None:
                if list(w.selection()) != [arg]:              # 1.23.1: that row, not the first marked one
                    w.selection_set([arg])
                    w.focus(arg)
                    w.event_generate("<<TreeviewSelect>>")
                fn(arg)
        elif what == "menu":                              # 1.8.10: right click on a row (marked before)
            menu = getattr(w, "_dbdms_menu", None)
            if menu is not None:
                menu(tuple(arg))


class QtShell:
    def _context_menu(self, items, pos, act):
        """1.8.10: a right-click menu at screen ``pos``: ``items`` = [(id, label, enabled[, checked]) or None for a
        line]; the picked id goes to ``act(id)``."""
        self._menu_act = act
        if self.qt is not None and items:
            self.qt.popup_menu(items, pos)

    def _table_menu(self, tree, items, act):
        """Give a model table right-click actions: ``items()`` builds the menu for the marked rows, ``act(id)``."""
        tree._dbdms_menu = lambda pos: self._context_menu(items(), pos, act)

    def _reg(self, key, widget):
        """Name a widget for the Qt window's hand-made pages (qt_window.SPECS use these keys)."""
        self.__dict__.setdefault("_qt_reg", {})[key] = widget
        return widget

    def _qt_init(self):
        """Before anything else: the Qt application and the main loop (timers) on it."""
        from . import qt_window
        self._qt_mod = qt_window
        self.qapp = qt_window.application()
        self.root = MainLoop(self.qapp, on_error=lambda text: self._report_once("Timer", text))
        self.qt = None
        self._qt_geo_due = 0.0
        self._qt_auto = {}                  # widget path -> widget of the pages built from the tabs
        self._qt_dialogs = {}               # dialog path -> (Toplevel, its keys)
        self._qt_question = None            # (title, text, retry | None) shown as a bar in the Qt window

    def _qt_build(self, start_in_tray: bool, updating: bool = False):
        """``updating`` (1.57.188): an update installs first – the window stays hidden behind the update's own."""
        from .icon import FILE as ICON_FILE
        ico = os.path.join(self.data_dir, ICON_FILE)
        self._qt_auto = {}
        layouts = {key: ui_layout(getattr(self, f"tab_{key}"), self._qt_auto) for key in self._qt_mod.AUTO_PAGES}
        self.qt = self._qt_mod.MainWindow(self._qt_post, ico if os.path.exists(ico) else None, layouts,
                                          os.path.join(self.data_dir, THUMB_CACHE))
        self.qt.on_slow = self.root.note
        self.qt.palette.permit_of = self._palette_permit_of       # FSC-0028 (Codex 04): the key is the one of the click
        self._tour_init()
        self._scope_window()                     # FSC-0081: before the first page is shown or built
        self.scope_changed += (self._scope_shown,)
        self.qt.setWindowTitle(f"Fog Scout {__version__}")
        if IS_WIN:                        # 1.9.1: the taskbar's icon, name and pin command without a shortcut
            from . import appid, autostart
            appid.set_window_relaunch(int(self.qt.winId()), autostart.relaunch_command(),
                                      ico if os.path.exists(ico) else "", "Fog Scout")
        self._qt_theme()
        # first start: the setup assistant (language, overlay, keys) instead of the overview
        # FSC-0094: closed half-way it comes again (setup_open) – the size of the window alone does not say it was seen
        first = not self.settings.get("welcome_seen") and (not self.settings.get("qt_geometry") or bool(self.settings.get("setup_open")))
        self.settings.set("setup_open", first)
        self._setup_wait = first and (start_in_tray or updating)
        self.qt.restore_b64(self.settings.get("qt_geometry") or "")
        if first:
            self.qt.show_setup(True)
        self.qt.set_card_order(self.settings.get("card_order") or {})
        self.qt.set_tab_order(self.settings.get("tab_order") or {})              # 1.7.6
        self.qt.set_nav_order(self.settings.get("nav_order") or [])
        self.qt.set_nav_collapsed(bool(self.settings.get("nav_collapsed", False)))            # 1.57.80
        self.qt.set_hidden_columns(self.settings.get("hidden_columns") or {})
        self._qt_refresh(force=True)
        if updating:
            pass
        elif not start_in_tray:
            self.qt.show()
        elif not self.tray.active:
            self.qt.showMinimized()
        # 1.50.4: started in the tray (autostart) – the pages are built once the window is first opened, not while
        # it sits unseen for hours (every page costs memory)
        self._warm_hidden = bool(start_in_tray or updating)
        self.root.after(WARM_AFTER_MS, self._qt_warm)

    def _qt_show_maps(self, force=False):
        """The maps page's tiles, sent again only when something on them changed."""
        q = self.qt
        sel = getattr(self, "_qt_preview_sel", None) or self.current
        rev = (getattr(self, "_qt_maps_rev", 0), id(self.catalog), self.current, sel,
               self.settings["overlay"].get("map_style", "classic"))
        if force or rev != getattr(self, "_qt_maps_shown", None):
            self._qt_maps_shown = rev
            items = self._qt_map_items(search=False)      # 1.8.72: all maps, the search only as a filter
            found = {(mid, v) for _r, _l, mid, v in self._qt_map_items()} if self._qt_search_text() else None
            q.show_maps(items, self.current, self._qt_preview(sel), self._qt_thumbs(items), self._qt_recent(),
                        self._qt_marks(items), self.settings["overlay"].get("map_style", "classic"), found,
                        self._map_favs())

    def _qt_warm_extras(self) -> bool:
        """1.57.100 (user: "Vorschaubilder im Hintergrund bereits laden, Maps ebenfalls"): after the pages, once
        each – the maps page's tiles (their pictures then come from the loader's thread, the first visit finds them
        ready) and the pictures of the recordings' and clips' tiles into their cache. Never while a round runs (the
        overlay's ticks come first). True = a step was done or put off (call again)."""
        if self.__dict__.get("_extras_done"):
            return False
        if self._hist:
            self.root.after(WARM_EXTRA_RETRY_MS, self._qt_warm)
            return True
        if not self.__dict__.get("_maps_warmed") and not self._minimal():      # FSC-0081: its rounds are counted when it is opened
            self._maps_warmed = True
            self._qt_show_maps(force=True)
            return True
        self._extras_done = True
        if not self._minimal():
            self._tiles_prewarm()
        return False

    def _qt_warm(self):
        """1.3.4: every page filled and laid out once while nothing happens, so the first visit is as quick as the
        next ones (measured: settings 112 → ~11 ms). 1.8.72: the pages are built here too, one per step with a
        pause between (WARM_STEP_MS) – the window showed only after all of them were built before."""
        if self.qt is None or self._quitting:
            return
        if self.__dict__.get("_warm_hidden"):
            if not self.qt.isVisible() or self.qt.isMinimized():
                self.root.after(WARM_HIDDEN_MS, self._qt_warm)
                return
            self._warm_hidden = False                # opened once: warm up as after a normal start
        # 1.25 (measured: the maps search took up to 198 ms when a page was built in the same pass): while the user
        # clicks or types, the warm-up waits – it is for later visits, the click is now
        if time.monotonic() - self.__dict__.get("_ui_refresh_t", -1e9) < WARM_QUIET_S:
            self.root.after(round(WARM_QUIET_S * 1000), self._qt_warm)
            return
        try:
            if self.qt.build_next():
                self.root.after(WARM_STEP_MS, self._qt_warm)
                return
            # 1.16.1 (audit, measured 128–243 ms in one callback): the first fill and layout of every page, one page
            # per step too – the window never stops for all of them at once
            queue = self.__dict__.get("_warm_queue")
            if queue is None:
                queue = self._warm_queue = list(self.qt.forms)
            if not queue:
                if not self._qt_warm_extras():
                    self._warm_rests = True              # _scope_shown starts it again
                elif not self._hist:
                    self.root.after(WARM_STEP_MS, self._qt_warm)
                return
            page = queue.pop(0)
            form = self.qt.forms.get(page) if self.qt.page_there(page) else None
            if form is not None:
                reg, auto = self.__dict__.get("_qt_reg", {}), self._qt_auto
                src = auto if page in self._qt_mod.AUTO_PAGES else reg
                self.qt.show_states(page, {k: ui_state(src[k]) for k in form.controls if k in src})
                self.qt.warm_page(page)
            self.root.after(WARM_STEP_MS, self._qt_warm)      # 1.57.174: also after the last page – the extras follow
        except Exception:
            log.debug("warm pages", exc_info=True)

    def _ask(self, title, text, retry, parent=None, ok_text=None, danger=False, cancel_text=None,
             unasked=False, no=None) -> bool:
        """OK/Cancel before something that cannot be undone: a small window to answer (1.8.44, before a bar at
        the top; MessageBox, shown with show() – exec() would stop the timers); OK runs ``retry`` again, which then
        gets True here. 1.23 (audit, prompt.md): ``ok_text`` = the verb on the button instead of "OK" ("Löschen"),
        ``danger`` = it deletes or replaces data – the button is red and Cancel is the default (Enter, focus).
        ``cancel_text`` = the other button ("Später") instead of "Abbrechen". 1.57.181: ``unasked`` = no click of the
        user led here – the window stays where it is, nothing takes the focus and Enter means Cancel. ``no`` (FSC-0032):
        runs when the answer was the other button or the window was closed."""
        if getattr(self, "_confirmed", False):
            self._confirmed = False
            return True
        self._qt_put_question((title, text, retry, ok_text, bool(danger))
                              + ((cancel_text, bool(unasked)) if cancel_text or unasked or no else ())
                              + ((no,) if no else ()))
        if self.qt is not None:
            if not unasked:
                self.qt.bring_to_front()
            self._qt_refresh(force=True)
        return False

    def _qt_put_question(self, q):
        """1.57.174 (audit): one after the other – a question that came while another was on the screen took its place,
        and the OK just clicked for the first answered the second ("install the update", "delete")."""
        q = (q[0], home_masked(q[1]), *q[2:])
        now = getattr(self, "_qt_question", None)
        later = self.__dict__.setdefault("_qt_later", [])
        if now is None or now[2] is None or now[:2] == q[:2]:          # a message only (no question): replaced as before
            self._qt_question = q
        else:
            later[:] = [x for x in later if x[:2] != q[:2]] + [q]

    def _inform(self, title, text):
        self._qt_put_question((title, text, None, None, False))
        if self.qt is not None:
            self._qt_refresh(force=True)

    def _dialog(self, dlg):
        """End of building a dialog (UI model): the Qt window shows it, built from its content; closing it
        (X, Esc) destroys the model too."""
        reg = {}
        kids = [n for n in (ui_layout(c, reg) for c in dlg.winfo_children()) if n]
        node = {"kind": "box", "key": str(dlg), "children": kids, "row": False, "grid": False, "side": "top"}
        self._qt_auto.update(reg)
        self._qt_dialogs[str(dlg)] = (dlg, list(reg))
        if self.qt is not None:
            self.qt.open_dialog(str(dlg), dlg.title(), node)
            self._qt_refresh(force=True)

    def _qt_dialog_tick(self):
        for key, (dlg, keys) in list(self._qt_dialogs.items()):
            if not dlg.winfo_exists():                    # closed by the program (saved, cancelled)
                del self._qt_dialogs[key]
                for k in keys:
                    self._qt_auto.pop(k, None)
                self.qt.close_dialog(key)
                continue
            self.qt.show_dialog_states(key, {k: ui_state(self._qt_auto[k]) for k in keys if k in self._qt_auto})

    def _qt_file(self, mode, title, initial, callback, pattern="JSON (*.json)"):
        """Ask for a file (not modal: qt_common.ask_file); ``callback(path)`` runs once one is chosen."""
        if self.qt is not None:
            self.qt.choose_file(mode, title, initial, pattern, callback)

    def _qt_answer(self, ok: bool, seen=None):
        """``seen`` = what stood in the message window when it was clicked (see _qt_post)."""
        q, later = getattr(self, "_qt_question", None), self.__dict__.setdefault("_qt_later", [])
        if seen is not None and q is not None and tuple(seen[:2]) != tuple(q[:2]):
            return                               # the click was for what stood there, not for this question
        self._qt_question = later.pop(0) if later else None
        if self.__dict__.get("qt") is not None:
            self.qt.show_question(None)              # answered: the same question asked again is a new one
        if q is not None and ok and q[2] is not None:
            self._confirmed = True
            try:
                q[2]()
            finally:
                self._confirmed = False
        elif q is not None and not ok and len(q) > 7:
            q[7]()

    def _qt_post(self, action, arg=None):
        """Called from Qt slots: the click is handled in _poll (one place, in order with the other events) – since
        1.22.4 in the next pass of the event loop (_poll_soon). 1.44.2 (user: dragging in the preview stuttered): a
        stream of the same drag ("place"/"resize"/"limit" of one element) keeps only its newest value – before,
        every mouse move was a full commit with an overlay tick, all of them one after the other."""
        if action == "quit":          # FSC-0069: from the click on no question goes out, not only once this is handled
            from . import askai
            askai.end_questions()
        if action == "answer":        # 1.57.174: noted now – until it is handled another question may stand there
            arg = (bool(arg), getattr(self.__dict__.get("qt"), "_question", None))
        slot = coalesce_slot(action, arg)
        if slot is not None:
            latest = self.__dict__.setdefault("_act_latest", {})
            waiting = slot in latest
            latest[slot] = arg
            if waiting:                                   # already queued: that event takes the newest value
                return
            action, arg = "act_latest", slot
        self.events.put(("ui", action, arg))
        soon = getattr(self, "_poll_soon", None)          # App's; a bare QtShell (tests) keeps the 50-ms beat
        if soon is not None:
            soon()

    def _qt_event(self, action, arg=None):
        if action == "act_latest":                        # 1.44.2: the newest value of a drag (see _qt_post)
            arg = self.__dict__.get("_act_latest", {}).pop(arg, None)
            if arg is None:
                return
            action = "act"
        if action == "quit":
            (self.quit if arg else self._quit_asked)()           # ``arg``: Windows ends the session, nobody is asked
            return
        if action == "minimised":
            if self.qt is not None and self.qt.isMinimized() and self.tray.active and self.settings.get("tray", True):
                self.qt.hide()
            return
        if action == "act":
            key, value = arg
            w = self.__dict__.get("_qt_reg", {}).get(key)
            if w is None or key not in self._qt_mod.page_keys():
                w = self._qt_auto.get(key)               # pages and dialogs built from the model
            if w is not None and ui_shown(w):
                ui_act(w, value)
        elif action == "answer":
            self._qt_answer(*arg) if isinstance(arg, tuple) else self._qt_answer(bool(arg))
        elif action == "menu_act":                       # 1.8.10: a line of a context menu was picked
            act = getattr(self, "_menu_act", None)
            if act is not None:
                act(arg)
        elif action == "hk_record":
            name = self._hk_name(arg)                    # "st.hk.<name>" or a button of a model page
            if name:
                self._hk_begin(name)
        elif action == "hk_key":
            key, mods, keysym, keycode = arg
            self._hk_qt_key(self._hk_name(key), mods, keysym, keycode)
        elif action == "hk_cancel":
            if self._hk_rec and self._hk_rec == self._hk_name(arg):
                self._hk_stop(save=False)
        elif action == "hk_menu":                    # 1.2.19: right click on a hotkey button
            self._hk_set(self._hk_name(arg[0]), arg[1])
        elif action == "dlg_close":
            entry = self._qt_dialogs.get(arg)
            if entry is not None:
                entry[0].destroy()
        elif action == "tour":                       # FSC-0094: a station came on display, the introduction ended
            self._tour_event(*arg)
        elif action == "chapter":                    # FSC-0094: an answer to "… kurz vorstellen?"
            self._chapter_answer(*arg)
        elif action == "help":                       # FSC-0094: a line of "Hilfe" at the foot of the navigation
            self._help_open(arg)
        elif action == "mguide":                     # FSC-0095: a click in the guide for the match data
            self._match_guide_act(*arg)
        elif action == "file":
            cb, path = arg                           # 2.0: each window answers the one who asked – a second one took the first's place
            if cb is not None and path:
                cb(path)
        elif action == "page":
            tab = getattr(self, f"tab_{arg}", None)
            self._qt_overview = arg == "overview"
            if arg != "recordings":                  # 1.57.174: the overview is no tab here – the recordings stayed
                self._rec_preview_stop()             # "shown": the clip played on, the page was drawn and OBS asked
            if tab is not None and self.nb.select() != str(tab):
                self.nb.select(tab)                  # its "opened" work runs (statistics computed, pings …)
            self._chapter_page = arg                 # FSC-0094: _tour_tick may offer its chapter
            if arg == "log":
                self._log_alert = False
            if arg != "overlay" and getattr(self, "_editor_focus", False):
                self._focus_mode_toggle()            # 1.46: the focus view belongs to the overlay page
        elif action == "undo":                       # Ctrl+Z on the overlay page (1.65)
            self.undo_layout()
        elif action == "map_style":                  # 1.3.3: the buttons on the maps page
            self._set_map_style(str(arg or "classic"))
        elif action == "search":
            self._qt_search = str(arg or "")
            self._qt_maps_rev = getattr(self, "_qt_maps_rev", 0) + 1
            self._fill_list()                        # 1.8.72: the hits now – the refresh at the end shows them
            self.qt.maps.search_known(self._qt_search)
        elif action == "search_open":                # the search reads the texts of all pages: fill them now
            self.qt.build_all()                      # 1.8.72: the pages not visited yet
            reg, auto = self.__dict__.get("_qt_reg", {}), self._qt_auto
            for page, form in self.qt.forms.items():
                if self.qt.page_there(page):
                    src = auto if page in self._qt_mod.AUTO_PAGES else reg
                    self.qt.show_states(page, {k: ui_state(src[k]) for k in form.controls if k in src})
            self.qt.update_search_index()
        elif action in ("palette_open", "palette_pick", "palette_ask", "palette_ask_stats"):     # 1.26 (CR-004)
            self._palette_event(action, arg)
        elif action == "setup_done":                 # assistant finished or skipped: not again on the next start
            self._setup_seen()
            self.qt.show_setup(False, done=True)
            self._qt_refresh(force=True)
            self._tour_after_setup()
        elif action == "setup_go":                   # FSC-0094: a line of its last page
            self._setup_go(arg)
        elif action == "hint":                       # FSC-0094: the overview's line about the match data / the introduction
            self._hint_answer(*arg)
        elif action == "table_cols":                 # 1.3.6: columns hidden by a right-click on a table's heading
            key, cols = arg
            hidden = dict(self.settings.get("hidden_columns") or {})
            # kept when empty too: a table without an entry hides the model's _dbdms_hide columns (1.12.2), so
            # "every column" must stay remembered or "Datei" was hidden again after a restart
            hidden[str(key)] = [str(c) for c in cols]
            self.settings.set("hidden_columns", hidden)
            self._save_soon()
        elif action == "nav_collapse":               # 1.57.80: the arrow at the navigation's foot
            self.settings.set("nav_collapsed", bool(arg))
            self._save_soon()
        elif action == "card_order":                 # a card dragged to another place: remember the order
            page, run, ids = arg
            orders = dict(self.settings.get("card_order") or {})
            orders[str(page)] = dict(orders.get(str(page)) or {}, **{str(run): [str(i) for i in ids]})
            self.settings.set("card_order", orders)
            self._save_soon()
        elif action == "tab_order":                  # 1.7.6: a tab dragged along its row
            page, tabs_id, ids = arg
            orders = dict(self.settings.get("tab_order") or {})
            orders[str(page)] = dict(orders.get(str(page)) or {}, **{str(tabs_id): [str(i) for i in ids]})
            self.settings.set("tab_order", orders)
            self._save_soon()
        elif action == "nav_order":                  # 1.7.6: a page dragged in the navigation
            self.settings.set("nav_order", [str(k) for k in arg])
            self._save_soon()
        elif action == "map_preview":
            mid, v = arg
            self._qt_preview_sel = (mid, int(v))
        elif action == "map_note":                   # 1.8.54: the own note typed on the maps page
            mid, text = arg
            if mid in self.catalog.maps:
                notes = mapnotes.put(self.settings.get(mapnotes.KEY), mid, text)
                if notes != (self.settings.get(mapnotes.KEY) or {}):
                    self.settings.set(mapnotes.KEY, notes)
                    self._save_soon()
                    self._qt_maps_rev = getattr(self, "_qt_maps_rev", 0) + 1     # the tile's mark
                if self.current and self.current[0] == mid:
                    self._update_memo()
        elif action == "show_map":
            mid, v = arg
            if mid in self.catalog.maps:
                self.show_map(mid, int(v), "manual")
        elif action == "add_picture":
            self.add_picture()
        elif action == "assign":
            self.assign_unknown()
        elif action == "picture":
            self.add_picture(from_unknown=True)
        elif action == "dismiss_unknown":
            self._hide_unknown()
        elif action == "choose":                     # overview without a map: to the maps page
            self.qt.show_page("maps")
        elif action == "map_action":                 # 1.2.18: right click on a map tile
            name, (mid, v) = arg
            if name == "fav":                        # 1.57.103: the star (detail pane, right click)
                self._map_fav_toggle(mid)
            elif name == "show":
                self.show_map(mid, v, "manual")
            elif name == "rotate":
                self.rotate_map(mid)
            elif name == "size_reset":
                self._reset_map_size(mid)
            elif name == "style:all":                # 1.38.10 (user): Map-Stile ▸ … – this map only
                self._style_map_all(mid)
            elif name.startswith("style:"):
                self._style_map_one(mid, name.split(":", 1)[1])
            elif name == "picture":
                from .picturedlg import PictureDialog
                self._picture_from_unknown = False
                PictureDialog(self, "", "", map_id=mid, variant=v)
        elif action == "scope":                      # FSC-0081: the switch beside the overview's title
            self._scope_ask(arg)
        elif action == "page_gone":                  # FSC-0081: MainWindow.show_page
            self._page_gone(arg)
        elif action == "server_page":                # 1.2.15: "Server aus" on the overview → the server tab
            self.qt.show_page("server")
        elif action == "official_setup":             # 1.2.15: "noch keine Stats-Daten" → the card under "Mehr"
            self._reveal_official()
        elif action == "official_sync":              # 1.57.130: tile "Stats-Seite · n Runden" → the page, never in game
            self._official_sync()
        elif action in ("discover_open", "discover_hide", "discover_off"):     # 1.57.132: "Schon ausprobiert?"
            self._discover(action, arg)
        elif action == "news":                       # FSC-0122: "Was ist neu" was closed
            self._news_go(arg)
        elif action == "uploads":                    # the window of what waits for YouTube: to be opened, or what is to be done with one of them
            self._yt_list_do(*arg) if arg else self._yt_list_open()
        elif action == "ask_answer":                 # FSC-0097: the overview's question about a round's result
            self._ask_answer(*arg)
        elif action == "ask_undo":
            self._ask_undo()
        elif action == "farm_suggest":               # 1.8.88: tile "Farming?" → the statistics' overview with the row
            self.qt.show_page("stats")
            self._stats_select("Übersicht")
            self._stats_render()
            self._qt_refresh(force=True)             # 1.38.41: the list of rounds scrolled into view and lit up
            self.qt.reveal("stats", str(self.stats_farm_row))
        elif action == "tile_open":                  # 1.38.53: a tile of "Heute" / "Diese Woche" → its rounds
            self._open_tile(arg)
        elif action == "ov_round":                   # 1.17.1: a row of the overview's "Letzte Runden"
            self._show_round(arg)
        elif action == "ov_recording":               # … its ▶: the round on the page Aufnahmen
            self._show_round_recording(arg)
        elif action == "rec_setup":                  # 1.4.2: tile "Aufnahmen" without a folder/drive
            self._reveal_rec()
        elif action == "rec_setup_obs":              # 1.57.96: "OBS" at the foot of the navigation
            self._reveal_rec("st.more.rec" if obsrec.by_itself(self.recorder) else "st.more.obs")
        elif action == "switch":                     # 1.14: a tick box of the card "Schnell ein/aus"
            key, on = arg
            self.quick_switch(key, on)
        else:
            {"scan": self.scan_now, "rotate": self.rotate_map, "toggle": self.toggle_overlay,
             "power": self.toggle_overlay_master,
             "reject": self.reject_detection, "confirm": self._confirm_unsure, "layout": self.next_variant,
             "floor": self.next_floor}.get(action, lambda: None)()
        self._qt_refresh(force=True)

    def _reveal_official(self):
        """Settings → tab "Match-Daten" → the card "Offizielle Match-Daten" scrolled into view and lit up."""
        self.qt.show_page("settings")
        self._qt_refresh(force=True)
        self.qt.reveal("settings", "st.more.official")

    def _show_main(self):
        """Tray "Öffnen"."""
        q = self.qt
        if q is not None:
            if self.__dict__.get("_setup_wait") and (q.isMinimized() or not q.isVisible()):
                self._setup_waits(False, now=True)
            q.bring_to_front()

    def _qt_theme(self):
        if self.qt is not None:
            self._qt_mod.qt_theme.set_theme(str(self.settings.get("color_theme", "gold")),
                                            bool(self.settings.get("oled_black", False)),
                                            self.settings.get("accent_custom"))
            self.qt.apply_theme(bool(self.settings.get("dark_mode", True)), float(self.settings.get("ui_zoom", 1.0)))

    def _qt_tip(self, key, label):
        tip = self._button_tip(key)
        if tip is not None:
            return tip
        tip = tooltip.tip_for_label(label) or ""
        return tip + (self._hk_hint(QT_HOTKEYS[key]) if key in QT_HOTKEYS and tip else "")

    def _qt_refresh(self, force=False):
        """Push the state into the Qt window (4×/s from _tick_overlay; only while it can be seen)."""
        q = self.qt
        if q is None:
            return
        now = time.time()
        visible = q.isVisible() and not q.isMinimized()
        if q.geometry_changed:
            q.geometry_changed = False
            self._qt_geo_due = now + GEOMETRY_DELAY
        if self._qt_geo_due and now >= self._qt_geo_due and visible:
            self._qt_geo_due = 0.0
            text = q.geometry_b64()
            if text != self.settings.get("qt_geometry"):
                self.settings.set("qt_geometry", text)
                self._save_soon()
        if self.__dict__.get("_setup_wait"):
            self._setup_waits(visible)
        if not (visible or force):
            return
        if force:
            q.touched = time.monotonic()             # FSC-0140: asked for by name – every state is shown, changed or not
        self._scope_window()
        st = self._user_state()                       # 1.24: the state at the foot of the navigation, every page
        if time.monotonic() < self._gone_note[0]:
            q.show_status("done", self._gone_note[1])
        else:
            q.show_status(st.kind, st.text)
        q.show_status_rows(overview.status_rows(self, now, IS_WIN))                           # 1.57.80: OBS, server
        page = q.current_key()
        if page == "overview":
            q.show_model(overview.overview_model(self, now, IS_WIN), self._overview_thumb(), self._qt_tip)
        else:
            q.show_log_alert(bool(getattr(self, "_log_alert", False)))
        if page == "maps":
            self._qt_show_maps(force)
        reg = self.__dict__.get("_qt_reg", {})
        keys = self._qt_mod.page_keys(page)
        if page in ("settings", "setup") and hasattr(self, "link_vars"):
            self._minimal_follow()
            if page == "settings" and not self._minimal():
                self._links_summary()                # 1.57.89: how each connection is now
        if keys:
            states = {k: ui_state(reg[k]) for k in keys if k in reg}
            q.show_states(page, states)
            if page == "settings" and hasattr(self, "link_vars"):
                q.show_facts(page, self._settings_facts(states))
        elif page in self._qt_mod.AUTO_PAGES:
            q.show_states(page, {k: ui_state(self._qt_auto[k]) for k in q.visible_keys(page) if k in self._qt_auto})
        self._guide_tick()                           # 1.57.172: "erledigt"/"offen" in the connection window
        self._qt_dialog_tick()
        qq = self._qt_question
        if qq is None:
            q.show_question(None)
        else:   # 1.8.44: a window of its own – it must not take the focus from DBD (a crash note while playing)
            front = getattr(self, "game", None) is not None and not getattr(self, "simulate", False) \
                and is_game_window(foreground_root())
            q.show_question((qq[0], qq[1], qq[2] is not None) + tuple(qq[3:7]), activate=not front)
        self._tour_tick()                            # FSC-0094: DBD in front, a question open – the introduction waits

    def _qt_preview(self, sel):
        """(map_id, variant, name, realm, picture, own note, map profile) of the map selected on the maps page (the
        shown map before a click), the picture as a small PIL image – only the first frame (Midwich: the bottom
        floor); the profile = mapprofile.Profile of that layout (_qt_map_profile)."""
        if not sel or sel[0] not in self.catalog.maps:
            return None
        mid, v = sel[0], int(sel[1])
        path, shown = self._map_file(mid, v)              # 1.8.21: never made here – the original until it is there
        note = mapnotes.get(self.settings.get(mapnotes.KEY), mid)          # 1.8.54: never cached – typed meanwhile
        tail = (note, self._qt_map_profile(mid, v))
        cached = getattr(self, "_qt_preview_cache", None)
        if cached is not None and cached[0] == (mid, v, id(self.catalog), path):
            return cached[1] + tail
        m = self.catalog.maps[mid]
        pic = None
        if path:
            try:
                with open_picture(path) as im:
                    im.seek(0)
                    pic = im.convert("RGBA")
                title = self._map_title(m, shown)            # 1.50: the name on the picture in the UI language
                if title:
                    from .mapimage import retitle
                    pic = retitle(pic, title)
                pic.thumbnail((PREVIEW_PX, PREVIEW_PX))
            except (OSError, ValueError) as e:
                self._log(_("Kartenbild nicht lesbar: {error}", error=e), "Fehler")
        realm = self.catalog.realm_display(m) or _("Eigene Bilder")
        out = (mid, shown, m.shown_label(shown), realm, pic)
        self._qt_preview_cache = ((mid, v, id(self.catalog), path), out)
        return out + tail

    def _qt_layout_rounds(self):
        """(joined, catalog, {(map_id, variant): [normal rounds]}, {profile key: Profile}) – mapprofile.by_layout
        once per state of _joined() and catalog: the tiles' line and the map profile count the same rounds (each
        exactly once); the profiles built for that state are kept beside it."""
        j = self._joined()
        cache = getattr(self, "_qt_map_stats", None)
        if cache is None or cache[0] is not j or cache[1] is not self.catalog:
            cache = self._qt_map_stats = (j, self.catalog, mapprofile.by_layout(j.rounds, self.catalog.maps), {})
        return cache

    def _qt_map_profile(self, mid, v):
        """The own record on the chosen layout (mapprofile) – built once per layout, state of the history and
        language; the same object again while nothing changed (MapsPage.show_profile then does nothing)."""
        j, _cat, groups, profiles = self._qt_layout_rounds()
        key = (mid, v, i18n.current())
        prof = profiles.get(key)
        if prof is None:
            prof = profiles[key] = mapprofile.build(groups.get((mid, v), ()), j.off, killer_label,
                                                    self._official_result)
        return prof

    def _qt_thumbs(self, items):
        """{(map_id, variant): picture path} for the tiles – the dark picture only if already made (no waiting)."""
        style = self.settings["overlay"].get("map_style", "classic")
        cached = getattr(self, "_qt_thumbs_cache", None)
        if cached is None or cached[0] is not self.catalog or cached[1] != style:
            cached = self._qt_thumbs_cache = (self.catalog, style, {})
        out, paths = cached[2], {}
        for _r, _l, mid, v in items:
            path = out.get((mid, v))
            if path is None:
                path = self._map_file(mid, v, request=False)[0]       # the warm-up makes them
                if style == "classic" or path != self.catalog.image_path(mid, v)[0]:
                    out[(mid, v)] = path           # the original in the dark style: the warm-up may still make it
            paths[(mid, v)] = path
        return paths

    def _qt_marks(self, items):
        """1.2.18: {(map_id, variant): (info line, tooltip, has own values, own values line)} for the tiles – rounds
        and Ø kills from the history, and the map's own size / rotation / picture (settings, user_maps/); the detail
        pane shows only the own values (its profile has the rounds). 1.57.205: the rounds per layout from
        mapprofile.by_layout – matched by the shown name before, which is English only in an English window (the
        stored label is English), so the tiles showed no rounds in every other language."""
        j, _cat, groups, _profiles = self._qt_layout_rounds()
        o = self.settings["overlay"]
        heights, rots = o.get("map_heights") or {}, o.get("map_rotations") or {}
        out = {}
        notes = self.settings.get(mapnotes.KEY) or {}
        for _realm, _label, mid, v in items:
            parts, tips = [], []
            mine = groups.get((mid, v), ())
            n, kills = len(mine), [k for _r, k in mapprofile.kills_of(mine, j.off)]
            if n:
                parts.append(_("{n} Runden", n=n) + (" · " + _("Ø {kills} Kills", kills=f"{sum(kills) / len(kills):.1f}")
                                                     if kills else ""))
            own = []
            if heights.get(mid):
                own.append(_("Grösse {pct} %", pct=f"{heights[mid] * 100:.0f}"))
            if rots.get(mid):
                own.append(f"{rots[mid]}°")
            if self.catalog.is_own(mid, v):
                own.append(_("eigenes Bild"))
            if own:
                parts.append(" · ".join(own))
                tips.append(_("Eigene Einstellungen dieser Map: {what}", what=", ".join(own)))
            note = mapnotes.get(notes, mid)              # 1.8.54: a pen on tiles with an own note
            if note:
                parts.append("✎")
                tips.append(_("Eigene Notiz: {note}", note=note))
            if parts or own:
                out[(mid, v)] = (" · ".join(parts), "\n".join([" · ".join(parts)] + tips), bool(own), " · ".join(own))
        return out

    def _map_favs(self) -> set:
        """1.57.103: the map ids marked with the star (setting ``map_favorites``; only names of known maps)."""
        favs = self.settings.get("map_favorites")
        return {m for m in favs if isinstance(m, str) and m in self.catalog.maps} if isinstance(favs, list) else set()

    def _map_fav_toggle(self, mid):
        """The star of a map on or off – the chip "Favoriten" and the detail pane follow at once."""
        if mid not in self.catalog.maps:
            return
        favs = [m for m in (self.settings.get("map_favorites") or []) if isinstance(m, str)]
        favs = [m for m in favs if m != mid] if mid in favs else favs + [mid]
        self.settings.set("map_favorites", favs)
        self._save_soon()
        self._qt_maps_rev = getattr(self, "_qt_maps_rev", 0) + 1
        self._qt_refresh(force=True)

    def _qt_recent(self, kept=12):
        """Map ids of the rounds played last, newest first, each once (the list entry "Zuletzt gespielt")."""
        out = []
        for r in sorted(self._joined().rounds, key=lambda r: r.t, reverse=True):
            if r.map_id in self.catalog.maps and r.map_id not in out:
                out.append(r.map_id)
                if len(out) >= kept:
                    break
        return out

    def _qt_search_text(self) -> str:
        return getattr(self, "_qt_search", "") or ""

    def _qt_map_items(self, search=True):
        """[(realm, label, map_id, variant)] (search with the catalog's own matching; ``search`` False: all)."""
        out = []
        for m in self.catalog.search(self._qt_search_text() if search else ""):
            realm = self.catalog.realm_display(m) or _("Eigene Bilder")
            for v in [v for v in sorted(m.variants) if m.variants[v]]:
                out.append((realm, m.shown_label(v), m.id, v))
        return out

    def _stage_make(self, on_close, on_changed):
        """1.57.160: the window that shows every overlay element (OverlayPlacement._stage_sync asks for it – the
        placement itself never imports a window module)."""
        from .qt_overlay import StageWindow
        return StageWindow(on_close=on_close, on_changed=on_changed,
                           icon=self.qt.windowIcon() if self.qt is not None else None)

    def _qt_hwnd(self) -> int:
        return self.qt.hwnd() if self.qt is not None and IS_WIN else 0

    _main_hwnd = _qt_hwnd                   # owner of prompts (UAC)
    _root_hwnd = _qt_hwnd

    def _qt_close(self):
        """On quit: remember the size, then really close."""
        if self.qt is None:
            return
        try:
            from . import qt_common
            qt_common.close_files()
        except Exception:
            log.error("Qt: %s", traceback.format_exc())
        try:
            note = self.qt.maps.pending_note()       # 1.57.174: typed within the last moment before the end
            if note is not None and note[0] in self.catalog.maps:
                self.settings.set(mapnotes.KEY, mapnotes.put(self.settings.get(mapnotes.KEY), *note))
        except Exception:
            log.error("Qt: %s", traceback.format_exc())
        try:
            self.settings.set("qt_geometry", self.qt.geometry_b64())
            self.qt.allow_close = True
            self.qt.close()
        except Exception:
            log.error("Qt: %s", traceback.format_exc())
