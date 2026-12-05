// 通用按钮：按下立即触发，带 data-repeat 的长按连发
import { env, send } from "./api.js";
import { onPress } from "./press.js";

// data-cmd name -> function that builds the message, for commands that carry more than their name
export const commands = {};
const replyListeners = [];

// Called with what the computer answered to a button, and when the button sent it (a volume key's answer is the new volume)
export function onReply(fn) { replyListeners.push(fn); }

function command(btn) {
  if (btn.dataset.cmd) return commands[btn.dataset.cmd] ? commands[btn.dataset.cmd]() : { a: btn.dataset.cmd };
  if (btn.dataset.scroll) return { a: "scroll", dy: Number(btn.dataset.scroll) };
  if (btn.dataset.open) return { a: "open", url: btn.dataset.open };
  return { a: "key", k: (env.platform === "mac" && btn.dataset.mac) || btn.dataset.k };
}

export function initButtons() {
  const stops = [];
  // A locked phone or a switched app sends no pointerup, and the repeat would carry on once the page is back
  document.addEventListener("visibilitychange", () => { if (document.hidden) stops.forEach(stop => stop()); });
  document.querySelectorAll("button[data-k], button[data-cmd], button[data-scroll], button[data-open]").forEach(btn => {
    let delay, repeat;
    const fire = () => {
      const sent = performance.now();
      send(command(btn)).then(reply => replyListeners.forEach(fn => fn(reply, sent)));
    };
    const stop = () => { clearTimeout(delay); clearInterval(repeat); btn.classList.remove("on"); };
    stops.push(stop);
    onPress(btn, e => {
      fire();
      if (e.type !== "pointerdown") return;   // a keyboard or screen reader click: nothing is being held down
      e.preventDefault();
      // A second finger landing before the first lifts would otherwise leave the first repeat with no way to
      // stop it, and a seek key would keep jumping on its own until pressed again
      stop();
      btn.classList.add("on");
      if (btn.hasAttribute("data-repeat")) delay = setTimeout(() => { repeat = setInterval(fire, 130); }, 400);
    });
    ["pointerup", "pointercancel", "pointerleave"].forEach(t => btn.addEventListener(t, stop));
  });
}
