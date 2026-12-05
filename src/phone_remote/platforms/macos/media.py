"""macOS：目前只能读音量。系统没有公开的接口读“正在播放”，播放状态和进度保持未知。"""
from ..base import empty_media_state
from .script import osascript


def read_volume():
    """(level 0-100, muted), or None when there is no output device to read."""
    settings = osascript("get volume settings")  # output volume:50, ..., output muted:false
    fields = dict(part.strip().split(":", 1) for part in settings.split(",") if ":" in part)
    if not fields.get("output volume", "").isdigit():
        return None
    return int(fields["output volume"]), fields.get("output muted") == "true"


class MediaWatcher:
    def state(self):
        return empty_media_state()

    def seek(self, seconds):
        pass
