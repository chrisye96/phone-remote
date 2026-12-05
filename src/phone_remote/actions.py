"""把手机发来的指令校验后交给平台实现去执行。"""
import re
import socket
import threading
import time
import webbrowser

from . import __version__, siteinfo
from .config import MAX_SHORTCUTS
from .keys import parse_combo
from .pairing import local_name
from .timer import SleepTimer

# 指令 -> 它属于哪个功能开关；不在表里的是核心功能，不能关
ACTION_FEATURE = {
    "move": "touchpad", "click": "touchpad", "scroll": "touchpad", "button": "touchpad",
    "text": "text_input",
    "windows": "windows", "focus": "windows",
    "seek": "progress",
    "timer": "sleep_timer",
    "open": "open_sites", "shortcut_save": "open_sites", "shortcut_delete": "open_sites",
    "current_page": "open_sites",
}


# A held mouse button is let go when the phone has said nothing about it for this long,
# so a locked screen or lost Wi-Fi cannot leave the computer stuck in the middle of a drag.
HOLD_SECONDS = 3
MAX_TEXT = 10000  # characters typed in one go
VOLUME_KEYS = ("volup", "voldown", "mute")
# Windows applies a volume key a few milliseconds after it is sent; at 100 or 0 nothing changes at all
VOLUME_WAIT = 0.25

BARE_HOST = re.compile(r"^[\w-]+(\.[\w-]+)+([/:?#]|$)")


class FeatureDisabled(Exception):
    pass


def clamp(value, limit):
    return max(-limit, min(limit, int(value)))


class Dispatcher:
    def __init__(self, platform, features, opener=webbrowser.open,
                 shortcuts=None, on_change=None, site_info=siteinfo.fetch):
        self.platform = platform
        self.features = features
        self.shortcuts = shortcuts if shortcuts is not None else []
        self._on_change = on_change or (lambda: None)  # 快捷方式改动后调用，用来存盘
        self._site_info = site_info
        self.timer = SleepTimer(platform)
        self._open = opener
        self._hold = None  # timer that lets go of a held mouse button
        self._hold_lock = threading.Lock()

    def enabled(self, feature):
        return self.features.get(feature, True)

    def handle(self, msg):
        """执行一条指令。没有返回值的指令返回 None。"""
        action = msg.get("a")
        feature = ACTION_FEATURE.get(action)
        if feature and not self.enabled(feature):
            raise FeatureDisabled(feature)
        handler = getattr(self, "_do_" + str(action), None)
        if handler is None:
            raise ValueError("unknown action")
        return handler(msg)

    def _do_ping(self, msg):
        pass

    def _do_hello(self, msg):
        return {"platform": self.platform.name, "host": socket.gethostname(), "local": local_name(),
                "version": __version__, "features": self.features,
                "shortcuts": self.shortcuts, "max_shortcuts": MAX_SHORTCUTS}

    def _volume(self):
        """{"vol", "muted"} as the computer has them right now; None when hidden or unreadable."""
        volume = self.platform.volume() if self.enabled("volume_display") else None
        return {"vol": volume[0], "muted": volume[1]} if volume else None

    def _do_state(self, msg):
        state = dict(self.platform.media_state())
        state.update(self._volume() or {})
        if not self.enabled("play_state"):
            state.update(playing=None, title="", artist="", kind="", app="")
        if not self.enabled("progress"):
            state.update(pos=0, dur=0)
        if not self.enabled("volume_display"):
            state.update(vol=None, muted=False)
        state["timer"] = self.timer.remaining()
        return state

    def _do_playpause(self, msg):
        # 优先让系统去通知正在播放的程序，这样音乐软件在后台、视频没被点中时也有效
        # The phone adds which way it wants to go and what it is showing, so that a second press, or
        # one sent while its picture was out of date, cannot start something else (see media_toggle)
        play, title = msg.get("play"), msg.get("title")
        if not self.platform.media_toggle(play if isinstance(play, bool) else None,
                                          title if isinstance(title, str) else None):
            self.platform.press([], "space")

    def _do_seek(self, msg):
        # The phone adds what it is showing, so a position worked out for one thing is not applied to another.
        # An empty title is no check: with play_state off the phone is sent none (see _do_state).
        title = msg.get("title")
        self.platform.media_seek(float(msg.get("to", 0)), title if isinstance(title, str) and title else None)

    def _do_timer(self, msg):
        self.timer.set(float(msg.get("min", 0)))

    def _shortcut_index(self, msg):
        index = msg.get("i")
        if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(self.shortcuts):
            raise ValueError("no such shortcut")
        return index

    def _do_open(self, msg):
        # 只能打开已保存的快捷方式，手机发不了任意网址过来
        self._open(self.shortcuts[self._shortcut_index(msg)]["url"])

    def _do_shortcut_save(self, msg):
        """新增（不带 i）或修改（带 i）一个快捷方式。名称留空就用网页自己的名称。"""
        url = str(msg.get("url", "")).strip()
        if "://" not in url and BARE_HOST.match(url):  # 允许只写 bilibili.com 这样的
            url = "https://" + url
        if not url.startswith(("https://", "http://")) or len(url) > 500 or " " in url:
            raise ValueError("bad url")
        index = self._shortcut_index(msg) if msg.get("i") is not None else None
        if index is None and len(self.shortcuts) >= MAX_SHORTCUTS:
            raise ValueError("too many shortcuts")
        info = self._site_info(url)
        name = " ".join(str(msg.get("name", "")).split())[:12] or info["name"]
        shortcut = {"name": name, "url": url, "color": info["color"]}
        if index is None:
            self.shortcuts.append(shortcut)
        else:
            self.shortcuts[index] = shortcut
        self._on_change()
        return self.shortcuts

    def _do_current_page(self, msg):
        # Only read here; the phone puts it in the form, and saving goes through shortcut_save's checks
        return {"url": self.platform.current_page()}

    def _do_shortcut_delete(self, msg):
        del self.shortcuts[self._shortcut_index(msg)]
        self._on_change()
        return self.shortcuts

    def _do_windows(self, msg):
        return self.platform.list_windows()

    def _do_focus(self, msg):
        self.platform.focus_window(msg.get("id"))

    def _do_key(self, msg):
        # A volume key answers with the new volume, so the phone shows it now instead of at its next poll
        mods, name = parse_combo(msg.get("k"))
        before = self._volume() if name in VOLUME_KEYS else None
        self.platform.press(mods, name)
        if before is None:
            return None
        deadline = time.monotonic() + VOLUME_WAIT
        while True:
            after = self._volume()
            if after != before or time.monotonic() >= deadline:
                return after
            time.sleep(0.005)

    def _do_text(self, msg):
        # Line breaks are kept; within a line, runs of spaces (dictation leaves them) become one
        lines = [" ".join(line.split()) for line in str(msg.get("t", ""))[:MAX_TEXT].strip().splitlines()]
        for index, line in enumerate(lines):
            if index:
                # Shift+Enter, not Enter: in chat boxes Enter would send what has been typed so far
                self.platform.press(["shift"], "enter")
            if line:
                self.platform.type_text(line)
        if msg.get("enter"):
            self.platform.press([], "enter")

    def _do_move(self, msg):
        self.platform.mouse_move(clamp(msg.get("dx", 0), 2000), clamp(msg.get("dy", 0), 2000))

    def _do_click(self, msg):
        self.platform.mouse_click(right=bool(msg.get("right")))

    def _do_scroll(self, msg):
        self.platform.mouse_scroll(clamp(msg.get("dy", 0), 1500))

    def _do_button(self, msg):
        """Hold the left mouse button down, or let it go, for dragging.

        The phone repeats "down" while the finger stays on the touchpad; each one restarts the countdown.
        """
        down = bool(msg.get("down"))
        with self._hold_lock:
            held = self._hold is not None
            if held:
                self._hold.cancel()
                self._hold = None
            if down:
                if not held:
                    self.platform.mouse_button(True)
                self._hold = threading.Timer(HOLD_SECONDS, self._let_go)
                self._hold.daemon = True
                self._hold.start()
            elif held:
                self.platform.mouse_button(False)

    def _let_go(self):
        with self._hold_lock:
            if self._hold is not None:
                self._hold = None
                self.platform.mouse_button(False)
