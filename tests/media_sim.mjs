// Runs web/js/media.js against a simulated browser and a person tapping Fwd 15s, and prints, for each way of
// reporting, how far each tap moved the video from where it really was. Used by test_page.py.
//
// The browser reports what Windows hears from it. A well-behaved one reports the truth; a less common video
// site's player may report a jump late, read 0 while it reloads the stream, or wobble the length by 0.1 s
// as pieces arrive. None of that may turn one tap into a jump of minutes.
import { readFileSync } from "node:fs";

const module = readFileSync(process.argv[2], "utf8").replace(/^import .*$/gm, "").replace(/^export /gm, "");
const LENGTH = 2400;
// Taps in bursts with pauses between, as a person makes them, in ms
const TAPS = [2000, 2500, 3000, 3500, 8000, 8600, 9200, 15000, 15400, 22000];

// Each takes the time and what really happened, and says what the computer would answer
const wobble = t => LENGTH + (Math.floor(t / 1500) % 2 ? 0.1 : 0);
const truthful = (t, v) => ({ pos: v.at(t), dur: LENGTH, rate: 1 });
const late = (t, v) => (v.jump && t - v.jump.t < 4000   // the jump shows only 4 s later
  ? { pos: v.jump.from + (t - v.jump.t) / 1000, dur: LENGTH, rate: 1 } : truthful(t, v));
const reload = (t, v) => (v.jump && t - v.jump.t < 1500 ? { pos: 0, dur: LENGTH, rate: 0 } : truthful(t, v));
const BROWSERS = {
  truthful,
  late,
  reload,
  reloadWobble: (t, v) => ({ ...reload(t, v), dur: wobble(t) }),
  lateWobble: (t, v) => ({ ...late(t, v), dur: wobble(t) }),
};

async function tapAway(browser) {
  let now = 0, timers = [], nextId = 1;
  const later = (fn, ms, every) => { const id = nextId++; timers.push({ id, at: now + ms, fn, every }); return id; };
  const setTimeout = (fn, ms) => later(fn, ms, 0), setInterval = (fn, ms) => later(fn, ms, ms);
  const clearTimeout = id => { timers = timers.filter(x => x.id !== id); }, clearInterval = clearTimeout;
  const performance = { now: () => now };

  // The video as it really is: playing at normal speed
  let start = { pos: 600, t: 0 };
  const video = { at: t => start.pos + (t - start.t) / 1000, jump: null };
  const moves = [];

  const send = msg => {
    if (msg.a === "state") {
      const s = browser(now, video);
      return Promise.resolve({ playing: true, title: "Video", artist: "", kind: "video", app: "Chrome",
                               ...s, pos: Math.round(s.pos * 10) / 10 });
    }
    if (msg.a === "seek") {
      moves.push(Math.round((msg.to - video.at(now)) * 10) / 10);
      later(() => { video.jump = { t: now, from: video.at(now) }; start = { pos: msg.to, t: now }; }, 150, 0);
    }
    return Promise.resolve(null);
  };
  const token = "x", commands = {}, onReply = () => {}, t = text => text;
  const onPress = (el, fn) => el.addEventListener("pointerdown", fn);

  const element = () => {
    const listeners = {};
    return { listeners, dataset: {}, style: {}, isConnected: true, firstChild: { getAttribute() {}, setAttribute() {} },
             classList: { toggle() {}, add() {}, remove() {} }, setAttribute() {}, toggleAttribute() {}, appendChild() {},
             addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
             getBoundingClientRect: () => ({ left: 0, width: 100 }), setPointerCapture() {} };
  };
  const forward = element();
  forward.dataset.rel = "15";
  const found = {};
  const document = { hidden: false, body: element(), createElement: element, addEventListener() {},
                     getElementById: id => (found[id] = found[id] || element()),
                     querySelectorAll: selector => (selector === "button[data-rel]" ? [forward] : []) };

  eval(module + "\ninitMedia();");

  const advance = async to => {
    for (;;) {
      const due = timers.filter(x => x.at <= to).sort((a, b) => a.at - b.at)[0];
      if (!due) break;
      now = due.at;
      if (due.every) due.at += due.every; else clearTimeout(due.id);
      due.fn();
      for (let i = 0; i < 5; i++) await null;   // let the answers land before the next timer
    }
    now = to;
  };
  for (const tap of TAPS) {
    await advance(tap);
    forward.listeners.pointerdown.forEach(fn => fn({ type: "pointerdown" }));
  }
  await advance(TAPS[TAPS.length - 1] + 3000);
  return moves;
}

const result = {};
for (const [name, browser] of Object.entries(BROWSERS)) result[name] = await tapAway(browser);
console.log(JSON.stringify(result));
