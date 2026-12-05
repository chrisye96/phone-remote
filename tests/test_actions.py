import time
import unittest
from unittest import mock

from fakes import FakePlatform
from phone_remote import actions
from phone_remote.actions import Dispatcher, FeatureDisabled
from phone_remote.config import FEATURES


def fake_site_info(url):
    return {"name": "Site", "color": "#123456"}


def make(**overrides):
    platform = FakePlatform()
    opened = []
    features = dict.fromkeys(FEATURES, True)
    features.update(overrides)
    shortcuts = [{"name": "B站", "url": "https://www.bilibili.com", "color": "#fb7299"}]
    dispatcher = Dispatcher(platform, features, opener=opened.append, shortcuts=shortcuts,
                            site_info=fake_site_info)
    return dispatcher, platform, opened


class DispatcherTest(unittest.TestCase):
    def test_key_is_parsed_and_pressed(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "key", "k": "ctrl+shift+tab"})
        self.assertEqual(platform.calls, [("press", ["ctrl", "shift"], "tab")])

    def test_unknown_key_and_action_are_rejected(self):
        dispatcher, platform, _ = make()
        for msg in ({"a": "key", "k": "zzz"}, {"a": "nope"}, {}, {"a": "_do_key"}):
            with self.subTest(msg=msg), self.assertRaises(ValueError):
                dispatcher.handle(msg)
        self.assertEqual(platform.calls, [])

    def test_mouse_values_are_clamped(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "move", "dx": 99999, "dy": -99999})
        dispatcher.handle({"a": "scroll", "dy": 99999})
        dispatcher.handle({"a": "click", "right": True})
        self.assertEqual(platform.calls, [("mouse_move", 2000, -2000), ("mouse_scroll", 1500),
                                          ("mouse_click", True)])

    def test_button_is_held_once_and_let_go_once(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "button", "down": True})
        dispatcher.handle({"a": "button", "down": True})   # the phone repeats this while the finger stays down
        dispatcher.handle({"a": "move", "dx": 5, "dy": 0})
        dispatcher.handle({"a": "button", "down": False})
        dispatcher.handle({"a": "button", "down": False})  # letting go twice does nothing more
        self.assertEqual(platform.calls, [("mouse_button", True), ("mouse_move", 5, 0), ("mouse_button", False)])

    def test_held_button_is_let_go_when_the_phone_goes_quiet(self):
        dispatcher, platform, _ = make()
        with mock.patch.object(actions, "HOLD_SECONDS", 0.05):
            dispatcher.handle({"a": "button", "down": True})
            time.sleep(0.3)
        self.assertEqual(platform.calls, [("mouse_button", True), ("mouse_button", False)])
        dispatcher.handle({"a": "button", "down": False})  # the late "let go" from the phone is harmless
        self.assertEqual(len(platform.calls), 2)

    def test_button_belongs_to_the_touchpad_switch(self):
        dispatcher, platform, _ = make(touchpad=False)
        with self.assertRaises(FeatureDisabled):
            dispatcher.handle({"a": "button", "down": True})
        self.assertEqual(platform.calls, [])

    def test_text_is_collapsed_and_enter_is_optional(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "text", "t": "  hello   big  world  ", "enter": True})
        dispatcher.handle({"a": "text", "t": "   "})
        self.assertEqual(platform.calls, [("type_text", "hello big world"), ("press", [], "enter")])

    def test_line_breaks_are_typed_as_shift_enter(self):
        # Plain Enter would send a half-written message in most chat boxes
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "text", "t": "first line\n\nthird  line\r\nfourth\n", "enter": True})
        new_line = ("press", ["shift"], "enter")
        self.assertEqual(platform.calls, [("type_text", "first line"), new_line, new_line, ("type_text", "third line"),
                                          new_line, ("type_text", "fourth"), ("press", [], "enter")])

    def test_text_is_capped(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "text", "t": "x" * (actions.MAX_TEXT + 5000)})
        self.assertEqual(len(platform.calls[0][1]), actions.MAX_TEXT)

    def test_open_only_opens_saved_shortcuts(self):
        dispatcher, _, opened = make()
        dispatcher.handle({"a": "open", "i": 0})
        for bad in ({"i": 5}, {"i": -1}, {"i": "0"}, {"i": True}, {"url": "https://evil.example"}, {}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                dispatcher.handle(dict(bad, a="open"))
        self.assertEqual(opened, ["https://www.bilibili.com"])

    def test_shortcut_add_reads_name_and_color_from_the_site(self):
        dispatcher, _, _ = make()
        saved = []
        dispatcher._on_change = lambda: saved.append(1)
        result = dispatcher.handle({"a": "shortcut_save", "url": "example.com"})
        self.assertEqual(result[1], {"name": "Site", "url": "https://example.com", "color": "#123456"})
        self.assertEqual(saved, [1])

    def test_shortcut_name_can_be_set_and_edited(self):
        dispatcher, _, _ = make()
        dispatcher.handle({"a": "shortcut_save", "i": 0, "url": "https://b.example", "name": "  我的  站  "})
        self.assertEqual(dispatcher.shortcuts, [{"name": "我的 站", "url": "https://b.example", "color": "#123456"}])

    def test_shortcut_limit_and_bad_urls(self):
        dispatcher, _, _ = make()
        for bad in ("javascript:alert(1)", "file:///c:/x", "", "https://a b.com", "ftp://x.com"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                dispatcher.handle({"a": "shortcut_save", "url": bad})
        for n in range(3):
            dispatcher.handle({"a": "shortcut_save", "url": "https://s%d.example" % n})
        self.assertEqual(len(dispatcher.shortcuts), 4)
        with self.assertRaises(ValueError):
            dispatcher.handle({"a": "shortcut_save", "url": "https://fifth.example"})

    def test_shortcut_delete(self):
        dispatcher, _, _ = make()
        self.assertEqual(dispatcher.handle({"a": "shortcut_delete", "i": 0}), [])
        with self.assertRaises(ValueError):
            dispatcher.handle({"a": "shortcut_delete", "i": 0})

    def test_timer_range(self):
        dispatcher, _, _ = make()
        dispatcher.handle({"a": "timer", "min": 30})
        self.assertGreater(dispatcher.handle({"a": "state"})["timer"], 1700)
        dispatcher.handle({"a": "timer", "min": 0})
        self.assertEqual(dispatcher.handle({"a": "state"})["timer"], 0)
        with self.assertRaises(ValueError):
            dispatcher.handle({"a": "timer", "min": -5})

    def test_timer_pauses_only_when_not_already_paused(self):
        dispatcher, platform, _ = make()
        platform.media["playing"] = True
        dispatcher.timer._fired()
        platform.media["playing"] = False
        dispatcher.timer._fired()
        self.assertEqual(platform.calls, [("press", [], "media")])

    def test_seek_windows_and_focus_pass_through(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "seek", "to": 61.5})
        dispatcher.handle({"a": "seek", "to": 30, "title": "Video"})
        dispatcher.handle({"a": "seek", "to": 30, "title": 7})  # nonsense is left out
        dispatcher.handle({"a": "seek", "to": 30, "title": ""})  # with play_state off the phone has no title
        dispatcher.handle({"a": "focus", "id": 7})
        self.assertEqual(dispatcher.handle({"a": "windows"})[0]["title"], "Video")
        self.assertEqual(platform.calls, [("media_seek", 61.5, None), ("media_seek", 30, "Video"),
                                          ("media_seek", 30, None), ("media_seek", 30, None),
                                          ("focus_window", 7)])

    def test_playpause_uses_system_media_control_when_possible(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "playpause"})
        self.assertEqual(platform.calls, [("media_toggle", None, None)])

    def test_playpause_passes_on_what_the_phone_wants_and_shows(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "playpause", "play": False, "title": "Front video"})
        dispatcher.handle({"a": "playpause", "play": "yes", "title": 7})  # nonsense is left out
        self.assertEqual(platform.calls, [("media_toggle", False, "Front video"), ("media_toggle", None, None)])

    def test_playpause_falls_back_to_space(self):
        dispatcher, platform, _ = make()
        platform.can_toggle = False
        dispatcher.handle({"a": "playpause"})
        self.assertEqual(platform.calls, [("media_toggle", None, None), ("press", [], "space")])

    def test_track_keys_are_system_keys(self):
        dispatcher, platform, _ = make()
        dispatcher.handle({"a": "key", "k": "next"})
        dispatcher.handle({"a": "key", "k": "prev"})
        self.assertEqual(platform.calls, [("press", [], "next"), ("press", [], "prev")])

    def test_volume_keys_answer_with_the_new_volume(self):
        dispatcher, platform, _ = make()
        platform.vol = (30, False)
        self.assertEqual(dispatcher.handle({"a": "key", "k": "volup"}), {"vol": 32, "muted": False})
        self.assertEqual(dispatcher.handle({"a": "key", "k": "voldown"}), {"vol": 30, "muted": False})
        self.assertEqual(dispatcher.handle({"a": "key", "k": "mute"}), {"vol": 30, "muted": True})

    def test_volume_key_waits_for_the_system_to_apply_it(self):
        # Windows applies a volume key a few milliseconds after it is sent
        dispatcher, platform, _ = make()
        platform.vol, platform.vol_lag = (30, False), 3
        self.assertEqual(dispatcher.handle({"a": "key", "k": "volup"}), {"vol": 32, "muted": False})

    def test_volume_key_at_the_limit_answers_without_a_long_wait(self):
        dispatcher, platform, _ = make()
        platform.vol = (100, False)
        started = time.monotonic()
        self.assertEqual(dispatcher.handle({"a": "key", "k": "volup"}), {"vol": 100, "muted": False})
        self.assertLess(time.monotonic() - started, 0.5)

    def test_volume_key_answer_respects_the_volume_display_switch(self):
        dispatcher, platform, _ = make(volume_display=False)
        platform.vol = (30, False)
        self.assertIsNone(dispatcher.handle({"a": "key", "k": "volup"}))
        self.assertEqual(platform.calls, [("press", [], "volup")])

    def test_other_keys_and_unreadable_volume_answer_nothing(self):
        dispatcher, platform, _ = make()
        platform.vol = (30, False)
        self.assertIsNone(dispatcher.handle({"a": "key", "k": "space"}))
        platform.vol = None
        self.assertIsNone(dispatcher.handle({"a": "key", "k": "volup"}))

    def test_state_reads_the_volume_now(self):
        dispatcher, platform, _ = make()
        platform.media = dict(platform.media, vol=10)
        platform.vol = (40, True)
        state = dispatcher.handle({"a": "state"})
        self.assertEqual((state["vol"], state["muted"]), (40, True))

    def test_current_page_gives_the_browsers_address(self):
        dispatcher, platform, opened = make()
        platform.page = "bilibili.com/video/BV1"
        self.assertEqual(dispatcher.handle({"a": "current_page"}), {"url": "bilibili.com/video/BV1"})
        platform.page = ""
        self.assertEqual(dispatcher.handle({"a": "current_page"}), {"url": ""})
        self.assertEqual(opened, [])

    def test_hello_reports_platform_and_features(self):
        dispatcher, _, _ = make(windows=False)
        hello = dispatcher.handle({"a": "hello"})
        self.assertEqual(hello["platform"], "win")
        self.assertFalse(hello["features"]["windows"])
        self.assertTrue(hello["features"]["touchpad"])

    def test_hello_gives_the_address_that_survives_an_ip_change(self):
        dispatcher = Dispatcher(FakePlatform(), dict.fromkeys(FEATURES, True))
        with mock.patch("socket.gethostname", return_value="Dianna"):
            self.assertEqual(dispatcher.handle({"a": "hello"})["local"], "dianna.local")


class FeatureSwitchTest(unittest.TestCase):
    def test_disabled_feature_blocks_its_actions(self):
        cases = {
            "touchpad": [{"a": "move"}, {"a": "click"}, {"a": "scroll"}],
            "text_input": [{"a": "text", "t": "x"}],
            "windows": [{"a": "windows"}, {"a": "focus", "id": 1}],
            "progress": [{"a": "seek", "to": 1}],
            "sleep_timer": [{"a": "timer", "min": 1}],
            "open_sites": [{"a": "open", "i": 0}, {"a": "shortcut_save", "url": "https://example.com"},
                           {"a": "shortcut_delete", "i": 0}, {"a": "current_page"}],
        }
        for feature, messages in cases.items():
            dispatcher, platform, opened = make(**{feature: False})
            for msg in messages:
                with self.subTest(feature=feature, msg=msg), self.assertRaises(FeatureDisabled):
                    dispatcher.handle(msg)
            self.assertEqual(platform.calls, [])
            self.assertEqual(opened, [])

    def test_core_keys_cannot_be_disabled(self):
        dispatcher, platform, _ = make(**dict.fromkeys(FEATURES, False))
        dispatcher.handle({"a": "key", "k": "space"})
        self.assertEqual(platform.calls, [("press", [], "space")])

    def test_state_hides_fields_of_disabled_features(self):
        full = {"playing": True, "title": "T", "pos": 12, "dur": 100, "vol": 30, "muted": True}
        dispatcher, platform, _ = make()
        platform.media = dict(full)
        self.assertEqual({k: dispatcher.handle({"a": "state"})[k] for k in full}, full)

        dispatcher, platform, _ = make(play_state=False, progress=False, volume_display=False)
        platform.media = dict(full)
        state = dispatcher.handle({"a": "state"})
        self.assertEqual((state["playing"], state["title"], state["pos"], state["dur"],
                          state["vol"], state["muted"]), (None, "", 0, 0, None, False))
        self.assertEqual(platform.media, full)  # 原始状态不能被改掉


if __name__ == "__main__":
    unittest.main()
