"""测试用的假平台：不碰真实的键盘鼠标，只记录被调用了什么。"""
from phone_remote.platforms.base import Platform, empty_media_state


class FakePlatform(Platform):
    name = "win"

    def __init__(self):
        self.calls = []
        self.media = empty_media_state()
        self.can_toggle = True
        self.vol = None  # what volume() reads: (level, muted), or None when there is no output device
        self.page = ""  # what current_page() reads from the browser
        self.vol_lag = 0  # reads of volume() that still see the old level after a volume key, like Windows

    def show_error(self, title, text):
        self.calls.append(("show_error", title, text))

    def press(self, mods, name):
        self.calls.append(("press", mods, name))
        if self.vol and name in ("volup", "voldown", "mute"):
            level, muted = self.vol
            self._next_vol = ((min(100, level + 2), muted) if name == "volup" else
                              (max(0, level - 2), muted) if name == "voldown" else (level, not muted))
            self._lag_left = self.vol_lag

    def volume(self):
        if getattr(self, "_next_vol", None):
            if self._lag_left:
                self._lag_left -= 1
                return self.vol
            self.vol, self._next_vol = self._next_vol, None
        return self.vol

    def type_text(self, text):
        self.calls.append(("type_text", text))

    def mouse_move(self, dx, dy):
        self.calls.append(("mouse_move", dx, dy))

    def mouse_click(self, right=False):
        self.calls.append(("mouse_click", right))

    def mouse_button(self, down):
        self.calls.append(("mouse_button", down))

    def mouse_scroll(self, dy):
        self.calls.append(("mouse_scroll", dy))

    def current_page(self):
        return self.page

    def list_windows(self):
        return [{"id": 1, "title": "Video", "app": "chrome", "active": True}]

    def focus_window(self, window_id):
        self.calls.append(("focus_window", window_id))

    def media_state(self):
        return self.media

    def media_toggle(self, play=None, title=None):
        self.calls.append(("media_toggle", play, title))
        return self.can_toggle

    def media_seek(self, seconds, title=None):
        self.calls.append(("media_seek", seconds, title))
