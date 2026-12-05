"""Windows：读播放状态、标题和进度，并跳转进度。音量见 audio.py。

播放信息来自系统的“媒体控制”接口，浏览器和大多数播放器都会向它上报。
注意：浏览器上报“播放 / 暂停”可能晚十秒左右，跳转则一秒内就能读到。

需要 winrt 库。没装的话播放状态和进度保持未知，其他功能不受影响。
"""
import asyncio
import datetime
import logging
import threading

from ...mediakind import classify, readable
from ..base import empty_media_state
from .windows import front_app

try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as SessionManager,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as Status,
    )
except ImportError:
    SessionManager = None

POLL_SECONDS = 0.5
SEEK_CHECK_SECONDS = 3  # after a seek, when to log what the browser reports

log = logging.getLogger("phone_remote")


def describe(session):
    """Where the browser says it is, for the log."""
    try:
        timeline, info = session.get_timeline_properties(), session.get_playback_info()
        age = (datetime.datetime.now(datetime.timezone.utc) - timeline.last_updated_time).total_seconds()
        status = getattr(info.playback_status, "name", info.playback_status)
        return "at %.1f of %.1f, %s, speed %s, reported %.1f s ago" % (
            timeline.position.total_seconds(), timeline.end_time.total_seconds(), status, info.playback_rate, age)
    except OSError:
        return "unreadable"


class MediaWatcher:
    def __init__(self):
        self._state = empty_media_state()
        self._loop = None
        self._session = None
        self._app = None  # the app the phone was last shown
        self._front = None  # the program whose window was in front at the last poll
        self._stopping = False

    def start(self):
        threading.Thread(target=lambda: asyncio.run(self._run()), daemon=True).start()

    def stop(self):
        self._stopping = True

    def state(self):
        return self._state

    def toggle(self, play=None, title=None):
        """播放 / 暂停当前的媒体。系统直接通知那个程序，所以它在后台也有效。

        play and title are what the phone wants and what it is showing; see Platform.media_toggle.
        """
        if not (self._loop and self._session):
            return False
        asyncio.run_coroutine_threadsafe(self._toggle(self._session, play, title), self._loop)
        return True

    @staticmethod
    async def _holds(session, title):
        """Whether the session still holds what the phone is showing (None skips the check).

        A browser has one session for all its tabs, and moves it to another tab (say a paused show in
        the background) when the front tab's video goes away; another app can also become the one
        shown. The phone has not seen that yet, so ask again instead of trusting the last poll.
        """
        if title is None:
            return True
        props = await session.try_get_media_properties_async()
        return (props.title or "") == title

    async def _toggle(self, session, play, title):
        try:
            if not await self._holds(session, title):
                return
            if play is None:
                await session.try_toggle_play_pause_async()
            elif play:
                await session.try_play_async()
            else:
                await session.try_pause_async()
        except OSError:
            pass

    def seek(self, seconds, title=None):
        if self._loop and self._session:
            asyncio.run_coroutine_threadsafe(self._seek(self._session, seconds, title), self._loop)

    async def _seek(self, session, seconds, title):
        # The position was worked out from what the phone shows, so it is wrong for anything else
        try:
            duration = session.get_timeline_properties().end_time.total_seconds()
            if duration <= 0:
                return
            if not await self._holds(session, title):
                log.info("seek to %.1f dropped: the browser shows something else now", seconds)
                return
            target = max(0, min(duration - 1, seconds))
            # Players report jumps in their own ways (late, or 0 while reloading); the log shows how this one did
            log.info("seek to %.1f; browser before: %s", target, describe(session))
            await session.try_change_playback_position_async(int(target * 10_000_000))
            asyncio.get_running_loop().call_later(
                SEEK_CHECK_SECONDS, lambda: log.info("%d s after seek to %.1f; browser: %s",
                                                     SEEK_CHECK_SECONDS, target, describe(session)))
        except OSError:
            pass

    async def _run(self):
        self._loop = asyncio.get_running_loop()
        manager = None
        while not self._stopping:
            state = empty_media_state()
            try:
                if manager is None and SessionManager:
                    manager = await SessionManager.request_async()
                if manager:
                    await self._read_session(manager, state)
            except OSError:
                self._session = None
            self._state = state
            await asyncio.sleep(POLL_SECONDS)

    async def _read_session(self, manager, state):
        # Something playing comes first. Once it pauses, keep showing it: Windows then often calls
        # another app current (an idle Spotify, say), and the phone would jump to that and send its
        # seeks and presses there. Only when the shown app has gone does Windows' choice count.
        sessions = list(manager.get_sessions())
        # Bringing a window forward shows its paused media. Only when the front window changes, so
        # a browser left in front does not take over from music just paused from the phone.
        # ponytail: matched by program name, so an app whose session id hides it (Firefox) never matches
        front = front_app()
        if front != self._front:
            self._front = front
            for s in sessions:
                # "chrome.exe", "Chrome" or a profile's "Chrome.Profile1" all belong to chrome
                if front and readable(s.source_app_user_model_id).partition(".")[0].lower() == front.lower():
                    self._app = s.source_app_user_model_id
        playing = [s for s in sessions if s.get_playback_info().playback_status == Status.PLAYING]
        shown = [s for s in sessions if s.source_app_user_model_id == self._app]
        first = [s for s in shown if s in playing] + playing + shown
        session = first[0] if first else manager.get_current_session()
        self._session = session
        if not session:
            return
        self._app = session.source_app_user_model_id
        info = session.get_playback_info()
        status = info.playback_status
        state["playing"] = {Status.PLAYING: True, Status.PAUSED: False, Status.STOPPED: False}.get(status)
        try:
            props = await session.try_get_media_properties_async()
            state["title"], state["artist"] = props.title or "", props.artist or ""
            state["kind"], state["app"] = classify(session.source_app_user_model_id, state["artist"], props.album_title)
        except OSError:
            pass
        timeline = session.get_timeline_properties()
        duration = timeline.end_time.total_seconds()
        position = timeline.position.total_seconds()
        if duration > 0 and status == Status.PLAYING:
            # 系统只在跳转、暂停时更新进度，播放中的当前位置要自己推算
            # A speed of 0 is real: browsers report it while the video is stuck loading, still "playing".
            # Only an app that reports no speed at all is taken to play at normal speed.
            state["rate"] = 1 if info.playback_rate is None else info.playback_rate
            elapsed = datetime.datetime.now(datetime.timezone.utc) - timeline.last_updated_time
            position += elapsed.total_seconds() * state["rate"]
        state["pos"] = round(max(0, min(duration, position)), 1)
        state["dur"] = round(duration, 1)
