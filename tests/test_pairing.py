import unittest

from unittest import mock

import phone_remote
from phone_remote import i18n, pairing


class PairPageTest(unittest.TestCase):
    URL = "http://192.168.1.5:8765/#abc123"

    def test_shows_the_url_and_a_qr_code(self):
        page = pairing.pair_page(self.URL)
        self.assertIn(self.URL, page)
        self.assertTrue("<svg" in page or "qrcode" in page)

    def test_hint_matches_how_the_program_runs(self):
        self.assertIn("Re-pair in the tray menu", pairing.pair_page(self.URL, tray_mode=True))
        self.assertIn("terminal window", pairing.pair_page(self.URL, tray_mode=False))

    def test_page_follows_the_chosen_language(self):
        self.assertIn("Scan with your phone", pairing.pair_page(self.URL))
        i18n.set_language("zh-CN")
        self.addCleanup(i18n.set_language, i18n.DEFAULT)
        page = pairing.pair_page(self.URL, tray_mode=True)
        self.assertIn("用手机相机扫码", page)
        self.assertIn("重新配对", page)
        self.assertIn('lang="zh-CN"', page)
        self.assertNotRegex(page, r"__[A-Z]+__")  # every mark in the template was filled in
        i18n.set_language("zh-TW")
        page = pairing.pair_page(self.URL, tray_mode=True)
        self.assertIn("用手機相機掃描", page)
        self.assertIn('lang="zh-TW"', page)

    def test_page_shows_the_version_and_where_the_project_lives(self):
        page = pairing.pair_page(self.URL)
        self.assertIn("Phone Remote v" + phone_remote.__version__, page)
        self.assertIn('href="https://github.com/chrisye96/phone-remote"', page)

    def test_support_link_shows_only_when_one_is_set(self):
        with mock.patch.object(pairing, "SUPPORT_URL", ""):
            self.assertNotIn("Support this project", pairing.pair_page(self.URL))
        with mock.patch.object(pairing, "SUPPORT_URL", "https://example.com/tip?a=1&b=2"):
            page = pairing.pair_page(self.URL)
        self.assertIn('href="https://example.com/tip?a=1&amp;b=2"', page)
        self.assertIn("Support this project", page)

    def test_address_can_be_copied_with_one_click(self):
        page = pairing.pair_page(self.URL)
        self.assertIn('id="copy"', page)
        self.assertIn("/js/pair.js", page)
        self.assertIn("icons.svg#copy", page)

    def test_says_how_to_allow_control_only_when_it_is_missing(self):
        self.assertNotIn("Accessibility", pairing.pair_page(self.URL))
        page = pairing.pair_page(self.URL, needs_permission=True)
        self.assertIn("Privacy &amp; Security &gt; Accessibility", page)
        self.assertNotRegex(page, r"__[A-Z]+__")

    def test_the_permission_steps_come_in_english_first_and_then_in_chinese(self):
        # Whatever language is chosen: on a first start nobody has found the language switch yet
        for code in i18n.LANGUAGES:
            i18n.set_language(code)
            self.addCleanup(i18n.set_language, i18n.DEFAULT)
            page = pairing.pair_page(self.URL, needs_permission=True)
            english, chinese = page.index("Privacy &amp; Security &gt; Accessibility"), page.index("隐私与安全性 &gt; 辅助功能")
            self.assertLess(english, chinese)
            self.assertLess(page.index("</div>", english), chinese)  # one whole block after the other, not line by line

    def test_the_permission_steps_name_the_app_to_allow(self):
        import sys
        self.assertIn("turn on Terminal", pairing.pair_page(self.URL, needs_permission=True))
        with mock.patch.object(sys, "frozen", True, create=True):
            page = pairing.pair_page(self.URL, needs_permission=True)
        self.assertIn("turn on PhoneRemote", page)
        self.assertIn("把 PhoneRemote 打开", page)

    def test_url_is_escaped(self):
        page = pairing.pair_page('http://x/#"><script>alert(1)</script>')
        self.assertNotIn("<script>alert(1)</script>", page)

    def test_phone_url_has_port_and_token(self):
        self.assertRegex(pairing.phone_url(8765, "tok"), r"^http://[\d.]+:8765/#tok$")


class LocalNameTest(unittest.TestCase):
    def test_name_that_works_in_an_address(self):
        for computer, expected in (("Dianna", "dianna.local"), ("DESKTOP-4K2", "desktop-4k2.local"),
                                   ("Chriss-MacBook.local", "chriss-macbook.local"), ("mac.lan", "mac.local")):
            with self.subTest(computer=computer), mock.patch("socket.gethostname", return_value=computer):
                self.assertEqual(pairing.local_name(), expected)

    def test_no_name_when_it_cannot_be_part_of_an_address(self):
        for computer in ("", "小明的电脑", "my_pc", "-pc", "pc-", "x" * 64):
            with self.subTest(computer=computer), mock.patch("socket.gethostname", return_value=computer):
                self.assertEqual(pairing.local_name(), "")


if __name__ == "__main__":
    unittest.main()
