"""Which browser window's address bar the "page open on the computer" comes from (real ones need a browser)."""
import sys
import unittest

if sys.platform == "win32":
    from phone_remote.platforms.windows import browser


def window(hwnd, app):
    return {"id": hwnd, "title": "t", "app": app, "active": False}


@unittest.skipUnless(sys.platform == "win32", "Windows UI Automation")
class PickTest(unittest.TestCase):
    def pick(self, windows, bars):
        read = []
        found = browser.pick(windows, lambda hwnd: read.append(hwnd) or bars.get(hwnd, ""))
        return found, read

    def test_frontmost_browser_window_wins_and_other_apps_are_not_read(self):
        windows = [window(1, "Code"), window(2, "chrome"), window(3, "msedge")]
        found, read = self.pick(windows, {2: "bilibili.com/video/BV1", 3: "youtube.com"})
        self.assertEqual(found, "bilibili.com/video/BV1")
        self.assertEqual(read, [2])

    def test_process_names_are_matched_without_case(self):
        self.assertEqual(self.pick([window(1, "Firefox")], {1: "https://example.com/a"})[0], "https://example.com/a")

    def test_a_window_without_an_address_is_passed_over(self):
        # A new tab page shows an empty bar; an installed web app has no bar, and a text box on its page
        # may be what is found instead
        windows = [window(1, "chrome"), window(2, "chrome"), window(3, "chrome"), window(4, "chrome")]
        bars = {1: "", 2: "hello world", 3: "chrome://settings", 4: "news.example.org/today"}
        self.assertEqual(self.pick(windows, bars)[0], "news.example.org/today")

    def test_nothing_found_is_an_empty_address(self):
        self.assertEqual(self.pick([window(1, "Code")], {})[0], "")
        self.assertEqual(self.pick([window(1, "chrome")], {1: ""})[0], "")

    def test_what_counts_as_an_address(self):
        for text in ("youtube.com", "www.bilibili.com/video/BV1?p=2", "http://192.168.1.5:8080/x",
                     "https://example.com", "localhost:3000"):
            with self.subTest(text=text):
                self.assertTrue(browser.looks_like_address(text))
        for text in ("", "cats", "two words.com", "chrome://settings", "edge://newtab", "file:///C:/a.txt"):
            with self.subTest(text=text):
                self.assertFalse(browser.looks_like_address(text))


if __name__ == "__main__":
    unittest.main()
