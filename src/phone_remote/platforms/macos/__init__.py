"""macOS 实现。"""
from ..base import Platform
from . import input as _input
from . import windows as _windows
from .media import MediaWatcher, read_volume
from .script import show_error as _show_error


class MacPlatform(Platform):
    name = "mac"

    def __init__(self):
        self._media = MediaWatcher()

    has_permission = staticmethod(_input.has_permission)
    press = staticmethod(_input.press)
    type_text = staticmethod(_input.type_text)
    mouse_move = staticmethod(_input.mouse_move)
    mouse_click = staticmethod(_input.mouse_click)
    mouse_button = staticmethod(_input.mouse_button)
    mouse_scroll = staticmethod(_input.mouse_scroll)
    list_windows = staticmethod(_windows.list_windows)
    focus_window = staticmethod(_windows.focus_window)
    show_error = staticmethod(_show_error)
    volume = staticmethod(read_volume)

    def media_state(self):
        return self._media.state()

    def media_seek(self, seconds, title=None):
        self._media.seek(seconds)
