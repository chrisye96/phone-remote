// 常用网页：点一下在电脑上打开，长按修改或删除，最后一格是“添加”
import { send } from "./api.js";
import { t } from "./i18n.js";
import { toast } from "./status.js";

// The Browse screen has the row of shortcuts; on a tablet the Play screen shows the same row
const boxes = document.querySelectorAll(".shortcuts");
const sheet = document.getElementById("sheet"), form = document.getElementById("sheetform");
const title = document.getElementById("sheettitle"), error = document.getElementById("sheeterror");
const urlInput = document.getElementById("sheeturl"), nameInput = document.getElementById("sheetname");
const saveButton = document.getElementById("sheetsave"), deleteButton = document.getElementById("sheetdelete");
const currentButton = document.getElementById("sheetcurrent");   // removed by main.js on a computer that cannot read it
const LONG_PRESS = 550;
let shortcuts = [], max = 4, editing = null;   // editing：正在改第几个，null 表示新增

// focus puts the cursor in the address box; without it a finger's hold does not bring up the on-screen keyboard
function openSheet(index, focus = index === null) {
  editing = index;
  const item = index === null ? { url: "", name: "" } : shortcuts[index];
  title.textContent = index === null ? t("Add shortcut") : t("Edit shortcut");
  urlInput.value = item.url;
  nameInput.value = item.name;
  error.textContent = "";
  deleteButton.hidden = index === null;
  if (currentButton) currentButton.hidden = index !== null;
  sheet.hidden = false;
  if (focus) urlInput.focus();
}
function closeSheet() {
  sheet.hidden = true;
  document.activeElement && document.activeElement.blur();
}

function tile(item, index) {
  const btn = document.createElement("button");
  btn.className = "shortcut";
  btn.style.setProperty("--site", item.color);
  btn.appendChild(document.createElement("em"));
  btn.appendChild(document.createTextNode(item.name));
  let timer = 0, held = false;   // timer is set for as long as a finger is down
  function edit() {
    held = !!timer;   // a finger is still down, and the click it makes on lifting must not open the site
    clearTimeout(timer);
    btn.classList.remove("on");
    openSheet(index, !held);
  }
  btn.addEventListener("pointerdown", () => {
    held = false;
    btn.classList.add("on");
    timer = setTimeout(edit, LONG_PRESS);
  });
  ["pointerup", "pointercancel", "pointerleave"].forEach(t => btn.addEventListener(t, () => { clearTimeout(timer); timer = 0; btn.classList.remove("on"); }));
  // What a hold is to a keyboard (the menu key, or Shift+F10) and to a screen reader's own long press.
  // Android sends it for a finger's hold as well, which then simply edits a moment sooner.
  btn.addEventListener("contextmenu", edit);
  // A click and not pointerup, so that a keyboard or a screen reader can open it too
  btn.addEventListener("click", () => {
    if (held) { held = false; return; }   // the hold already opened the editing sheet
    send({ a: "open", i: index }).then(ok => { if (ok) toast(t("Opened {name} on the computer", { name: item.name })); });
  });
  return btn;
}

export function renderShortcuts(list, limit) {
  shortcuts = list;
  if (limit) max = limit;
  boxes.forEach(box => {
    box.textContent = "";
    list.forEach((item, index) => box.appendChild(tile(item, index)));
    if (list.length < max) {
      const add = document.createElement("button");
      add.className = "shortcut add";
      add.textContent = t("+ Add");
      add.addEventListener("click", () => openSheet(null));
      box.appendChild(add);
    }
  });
}

export function initShortcuts() {
  form.addEventListener("submit", e => {
    e.preventDefault();
    const url = urlInput.value.trim();
    if (!url) { error.textContent = t("Enter an address first"); return; }
    const message = { a: "shortcut_save", url, name: nameInput.value.trim() };
    if (editing !== null) message.i = editing;
    saveButton.disabled = true;
    saveButton.textContent = t("Reading the page…");
    send(message).then(list => {
      saveButton.disabled = false;
      saveButton.textContent = t("Save");
      if (Array.isArray(list)) { renderShortcuts(list); closeSheet(); }
      else error.textContent = t("Can't save: the address should look like bilibili.com or https://…");
    });
  });
  // Fills in the address only: the user still sees it, can name it, and saves it through the usual checks
  if (currentButton) currentButton.addEventListener("click", () => {
    currentButton.disabled = true;
    send({ a: "current_page" }).then(page => {
      currentButton.disabled = false;
      if (!page) return;   // send already says why the computer could not be reached
      if (page.url) { urlInput.value = page.url; error.textContent = ""; }
      else error.textContent = t("No web page found on the computer: open it in Chrome or Edge first");
    });
  });
  urlInput.addEventListener("input", () => { error.textContent = ""; });
  deleteButton.addEventListener("click", () => {
    send({ a: "shortcut_delete", i: editing }).then(list => { if (Array.isArray(list)) { renderShortcuts(list); closeSheet(); } });
  });
  document.getElementById("sheetcancel").addEventListener("click", closeSheet);
  sheet.addEventListener("pointerdown", e => { if (e.target === sheet) closeSheet(); });
}
