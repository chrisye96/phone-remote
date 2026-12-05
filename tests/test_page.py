"""The phone page for people who do not use it by touch and sight: screen readers, keyboards, switches."""
import base64
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

WEB = Path(__file__).parent.parent / "src" / "phone_remote" / "web"

# Each case is the events one button receives, as [type, time in ms], and how often it should act
PRESS_CASES = [
    ([["pointerdown", 0], ["pointerup", 90], ["click", 95]], 1),             # a tap acts once, on the way down
    ([["pointerdown", 0], ["pointerup", 5000], ["click", 5004]], 1),         # so does a long hold
    ([["click", 0]], 1),                                                     # keyboard, switch or screen reader
    ([["pointerdown", 0], ["click", 9000]], 2),                              # finger slid off, later a keyboard click
    ([["click", 0], ["click", 40]], 2),                                      # Enter held down on a repeating key
]


# A held key repeats. Each case is what happens, as [event, time in ms, finger], and how many presses the
# computer gets in all: a repeat must never outlive the hold, or a seek key keeps jumping on its own
HOLD_CASES = [
    ([["pointerdown", 0, 1], ["pointerup", 90, 1]], 1),                        # a tap
    ([["pointerdown", 0, 1], ["pointerup", 1000, 1]], 5),                      # held 1 s: repeats at 530, 660, 790, 920
    ([["pointerdown", 0, 1], ["pointerdown", 50, 2], ["pointerup", 100, 2],   # a second finger lands on the key
      ["pointerup", 120, 1]], 2),
    ([["pointerdown", 0, 1], ["pointerdown", 300, 2], ["pointerup", 1000, 2],
      ["pointerup", 1010, 1]], 4),                                             # the second restarts it: 830, 960
    ([["pointerdown", 0, 1], ["hidden", 1000, 0]], 5),                         # the phone locks with the key held
]


def seek_steps():
    """The jump lengths offered in Settings."""
    page = (WEB / "index.html").read_text(encoding="utf-8")
    return re.findall(r'data-value="(\d+)"', re.search(r'id="setseek".*', page).group())


class PageTest(unittest.TestCase):
    def test_every_button_has_a_name_a_screen_reader_can_say(self):
        page = (WEB / "index.html").read_text(encoding="utf-8")
        buttons = re.findall(r"<button\b([^>]*)>(.*?)</button>", page, re.S)
        self.assertGreater(len(buttons), 80)
        for attributes, inside in buttons:
            with self.subTest(button=attributes.strip()):
                self.assertTrue("aria-label=" in attributes or re.sub(r"<[^>]+>", "", inside).strip())

    @unittest.skipUnless(shutil.which("node"), "needs Node.js to run the page's JavaScript")
    def test_a_button_acts_once_however_it_is_pressed(self):
        script = ((WEB / "js" / "press.js").read_text(encoding="utf-8").replace("export function", "function") + """
const counts = %s.map(events => {
  const listeners = {}, element = { addEventListener(type, fn) { listeners[type] = fn; } };
  let count = 0;
  onPress(element, () => count++);
  events.forEach(([type, timeStamp]) => listeners[type]({ type, timeStamp }));
  return count;
});
console.log(JSON.stringify(counts));""" % json.dumps([events for events, _ in PRESS_CASES]))
        result = subprocess.run(["node", "--input-type=module", "-"], input=script.encode("utf-8"),
                                capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout), [count for _, count in PRESS_CASES])

    @unittest.skipUnless(shutil.which("node"), "needs Node.js to run the page's JavaScript")
    def test_a_held_key_stops_repeating_when_let_go(self):
        modules = "".join(re.sub(r"^import .*$", "", (WEB / "js" / name).read_text(encoding="utf-8"), flags=re.M)
                          .replace("export ", "") for name in ("press.js", "buttons.js"))
        script = ("""function run(events) {
  let now = 0, timers = [], nextId = 1, sent = 0;
  const later = (fn, ms, every) => { const id = nextId++; timers.push({ id, at: now + ms, fn, every }); return id; };
  const setTimeout = (fn, ms) => later(fn, ms, 0), setInterval = (fn, ms) => later(fn, ms, ms);
  const clearTimeout = id => { timers = timers.filter(t => t.id !== id); }, clearInterval = clearTimeout;
  const advance = to => {
    for (;;) {
      const due = timers.filter(t => t.at <= to).sort((a, b) => a.at - b.at)[0];
      if (!due) break;
      now = due.at;
      if (due.every) due.at += due.every; else clearTimeout(due.id);
      due.fn();
    }
    now = to;
  };
  const listeners = {}, on = (type, fn) => { (listeners[type] = listeners[type] || []).push(fn); };
  const emit = (type, e) => (listeners[type] || []).forEach(fn => fn(e));
  const key = { dataset: { k: "right" }, hasAttribute: name => name === "data-repeat", addEventListener: on,
                classList: { add() {}, remove() {} } };
  const document = { hidden: false, querySelectorAll: () => [key], addEventListener: on };
  const env = { platform: "win" }, send = () => { sent++; return Promise.resolve(null); };
  const performance = { now: () => now };
""" + modules + """
  initButtons();
  for (const [type, time, pointerId] of events) {
    advance(time);
    if (type === "hidden") { document.hidden = true; emit("visibilitychange", {}); }
    else emit(type, { type, timeStamp: time, pointerId, preventDefault() {} });
  }
  advance(10000);
  return sent;
}
console.log(JSON.stringify(%s.map(run)));""" % json.dumps([events for events, _ in HOLD_CASES]))
        result = subprocess.run(["node", "--input-type=module", "-"], input=script.encode("utf-8"),
                                capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout), [count for _, count in HOLD_CASES])

    @unittest.skipUnless(shutil.which("node"), "needs Node.js to run the page's JavaScript")
    def test_each_tap_of_fwd_15s_moves_the_video_about_15s(self):
        # However the browser reports a jump (late, reading 0 while it reloads, a wobbling length),
        # tapping on must not send the video minutes away from where it is
        result = subprocess.run(["node", str(Path(__file__).parent / "media_sim.mjs"), str(WEB / "js" / "media.js")],
                                capture_output=True, check=True)
        for browser, moves in json.loads(result.stdout).items():
            with self.subTest(browser=browser):
                self.assertEqual(len(moves), 10)
                self.assertTrue(all(abs(move - 15) <= 3 for move in moves), moves)

    def test_every_seek_step_on_offer_has_its_icons(self):
        # The number is drawn into the icon, so a step without one would leave the key blank
        icons = (WEB / "icons.svg").read_text(encoding="utf-8")
        for step in seek_steps():
            for direction in ("backward", "forward"):
                with self.subTest(step=step, direction=direction):
                    self.assertIn('id="rewind-%s-%s"' % (direction, step), icons)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js to run the page's JavaScript")
    def test_general_tab_jumps_by_the_step_chosen_in_settings(self):
        # What is stored on the phone -> seconds the key jumps; 15 unless a step on offer was chosen
        cases = [(None, "15"), ("5", "5"), ("10", "10"), ("15", "15"), ("30", "30"), ("7", "15"), ("", "15")]
        module = (WEB / "js" / "settings.js").read_text(encoding="utf-8")
        module = re.sub(r"^import .*$", "", module, flags=re.M).replace("export ", "")
        script = ("""function jump(stored, direction) {
  const use = { setAttribute(name, value) { this.href = value; } }, span = {};
  const key = { dataset: { step: direction }, querySelector: selector => (selector === "use" ? use : span) };
  const children = %s.map(value => ({ dataset: { value } }));
  const document = { getElementById: () => ({ children, querySelectorAll: () => children }), querySelectorAll: () => [key] };
  const store = { get: () => stored }, choose = () => {}, t = (text, values) => text.replace("{n}", values.n);
""" % json.dumps(seek_steps()) + module + """
  applySeekStep();
  return [String(key.dataset.rel), use.href, span.textContent];   // a real dataset holds strings
}
console.log(JSON.stringify(%s.flatMap(stored => [jump(stored, "backward"), jump(stored, "forward")])));"""
                  % json.dumps([stored for stored, _ in cases]))
        result = subprocess.run(["node", "--input-type=module", "-"], input=script.encode("utf-8"),
                                capture_output=True, check=True)
        expected = []
        for _, step in cases:
            expected.append(["-" + step, "icons.svg#rewind-backward-" + step, "Back %ss" % step])
            expected.append([step, "icons.svg#rewind-forward-" + step, "Fwd %ss" % step])
        self.assertEqual(json.loads(result.stdout), expected)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js to run the page's JavaScript")
    def test_bundled_reader_reads_the_qr_code_the_computer_shows(self):
        # Adding a computer from a photo depends on web/vendor/jsQR.js understanding what pairing.py draws
        import io

        import segno
        from PIL import Image

        from phone_remote.pairing import phone_url

        url = phone_url(8765, "0123456789abcdef0123456789abcdef")
        drawn = io.BytesIO()
        segno.make(url, error="m").save(drawn, kind="png", scale=6, border=4)
        image = Image.open(drawn).convert("RGBA").rotate(7, expand=True, fillcolor="white")  # held a little crooked
        script = ((WEB / "vendor" / "jsQR.js").read_text(encoding="utf-8") + """
const pixels = new Uint8ClampedArray(Buffer.from(%s, "base64"));
const found = module.exports(pixels, %d, %d);
console.log(JSON.stringify(found && found.data));""" % (json.dumps(base64.b64encode(image.tobytes()).decode()), *image.size))
        result = subprocess.run(["node", "-"], input=script.encode("utf-8"), capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout), url)


if __name__ == "__main__":
    unittest.main()
