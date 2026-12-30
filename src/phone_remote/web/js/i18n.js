// Interface language. The page and the scripts are written in English; other languages are looked up
// here by the English text. A label missing from a table simply stays English.
import { store } from "./store.js";

const TABLES = {
  "zh-CN": {
    // header and connection
    "Remote": "遥控器",
    "Connecting…": "正在连接…",
    "Connected": "已连接",
    "Switch computer": "切换电脑",
    "Language": "语言",
    "Not paired yet: scan the QR code on the computer": "还没配对：请扫电脑上的二维码打开",
    "Pairing no longer valid: scan the QR code on the computer again": "配对失效：请重新扫电脑上的二维码",
    "Too many failed attempts: the computer ignores this device for 5 minutes": "错误次数太多：电脑暂时不接受这台设备的指令，5 分钟后再试",
    "Clocks don't match: reopen this page": "和电脑的时间对不上：请重新打开这个页面",
    "Can't reach the computer: check that the program is running and both are on the same Wi-Fi": "连不上电脑：检查程序是否开着、是否同一个 Wi-Fi",
    "Muted": "已静音",
    "Volume {n}": "音量 {n}",

    // touchpad
    "Slide to move, tap to click": "滑动移动鼠标　轻点单击",
    "Two fingers: tap to right-click, slide to scroll": "双指轻点右键　双指滑动滚动",
    "Hold, then slide to drag": "按住不动，再滑动是拖动",

    // play
    "Fullscreen": "全屏",
    "Exit": "退出",
    "OK": "确定",
    "General": "通用",
    "Bilibili": "B站",
    "Music": "音乐",
    "Video": "视频",
    "Back {n}s": "退 {n} 秒",
    "Fwd {n}s": "进 {n} 秒",
    "Back 10s": "退 10 秒",
    "Fwd 10s": "进 10 秒",
    "Skip intro": "跳片头",
    "Sleep timer": "定时暂停",
    "{n} min left": "剩 {n} 分钟",
    "Pausing in {n} min": "{n} 分钟后暂停",
    "Timer cancelled": "已取消定时",
    "Up": "上",
    "Down": "下",
    "Subtitles": "字幕",
    "Space": "空格",
    "Prev episode": "上一集",
    "Next episode": "下一集",
    "Danmaku": "弹幕",
    "Like": "点赞",
    "Player vol": "播放器音量",
    "Player volume down": "播放器音量减",
    "Player volume up": "播放器音量加",
    "Mute": "静音",
    "Favorite": "收藏",
    "Prev video": "上一个",
    "Next video": "下一个",
    "Theater": "影院模式",
    "Slower": "减速",
    "Faster": "加速",
    "Prev track": "上一首",
    "Next track": "下一首",
    "Volume down": "音量减",
    "Scroll up": "向上滚动",
    "Scroll down": "向下滚动",
    "Volume up": "音量加",
    "Rewind": "快退",
    "Play or pause": "播放或暂停",
    "Fast forward": "快进",

    // browse
    "Page": "页面",
    "Back": "后退",
    "Forward": "前进",
    "Reload": "刷新",
    "Zoom out": "缩小",
    "Zoom in": "放大",
    "Tabs": "标签页",
    "Prev tab": "上一个",
    "Next tab": "下一个",
    "New tab": "新建",
    "Close tab": "关闭",
    "Sites": "常用",
    "Hold one to edit it": "长按可以修改",
    "+ Add": "+ 添加",
    "Opened {name} on the computer": "已在电脑上打开 {name}",
    "Add shortcut": "添加快捷方式",
    "Edit shortcut": "修改快捷方式",
    "Address": "网址",
    "Name": "名称",
    "Leave empty to use the page's own title": "留空则自动读取网页名称",
    "Cancel": "取消",
    "Save": "保存",
    "Delete this shortcut": "删除这个快捷方式",
    "Enter an address first": "先填网址",
    "Reading the page…": "正在读取网页…",
    "Use the page open on the computer": "填入电脑上正在看的网页",
    "No web page found on the computer: open it in Chrome or Edge first": "电脑上没找到网页：先在 Chrome 或 Edge 里打开",
    "Can't save: the address should look like bilibili.com or https://…": "保存不了：网址要像 bilibili.com 或 https://… 这样",

    // type
    "Type here, or tap the mic on your keyboard to dictate": "在这里打字，或点键盘上的麦克风说话",
    "Type only": "只输入",
    "Type and press Enter": "输入并回车",
    "Type something above first": "先在上面输入文字",
    "Typed and pressed Enter": "已输入并回车",
    "Typed": "已输入",
    "Enter": "回车",
    "New line": "换行",
    "Backspace": "退格",
    "Select all": "全选",
    "Undo": "撤销",
    "Dictate on PC": "电脑听写",
    "Backspace on PC": "电脑退格",
    "New AI chat": "AI 新对话",
    "Editing": "编辑",
    "Control": "控制",
    "Close": "收起",
    "Address bar": "地址栏",

    // windows
    "Tap a window to bring it to the front": "点一下切换到那个窗口",
    "Current window": "当前窗口",
    "To other screen": "移到另一块屏幕",
    "Minimize": "最小化",
    "Maximize": "最大化",
    "Last window": "上一个窗口",
    "All windows": "全部窗口",
    "Page fullscreen": "网页全屏",
    "Can't read the window list": "读取不到窗口列表",
    "No open windows": "没有打开的窗口",
    "Current": "当前",

    // navigation
    "Play": "播放",
    "Browse": "浏览",
    "Type": "输入",
    "Windows": "窗口",

    // computers
    "Not paired": "未配对",
    "Add computer…": "添加电脑…",
    "Rename {name}…": "给 {name} 改名…",
    "Remove {name}": "移除 {name}",
    "Remove {name}? You will have to add it again to use it.": "移除 {name}？以后要用需要重新添加。",
    "Add computer": "添加电脑",
    "Rename this computer": "给这台电脑改名",
    "Add and switch": "添加并切换",
    "Address shown on that computer's QR page": "那台电脑二维码页面上的网址",
    "192.168.1.5:8765/#code": "192.168.1.5:8765/#配对码",
    "Take a photo of its QR code": "拍下那台电脑的二维码",
    "Reading the photo…": "正在识别照片…",
    "No QR code found in the photo: move closer so the code fills most of it, and try again":
      "照片里没找到二维码：靠近一些，让二维码占满大部分画面，再拍一次",
    "That QR code is not from a Phone Remote QR page": "这个二维码不是手机遥控器二维码页面上的",
    "Take a photo of the QR code on that computer's screen, or type the address shown under it. The address is stored only on this device.":
      "拍下那台电脑屏幕上的二维码，或者手动输入二维码下面显示的网址。网址只保存在这台设备上。",
    "Leave empty to use the computer's own name": "留空则用电脑自己的名字",
    "Incomplete address: it should look like 192.168.1.5:8765/#code, including the part after #": "网址不完整：要像 192.168.1.5:8765/#配对码 这样，# 后面的也要带上",
    "This computer is already added": "这台电脑已经添加过了",
    "Settings": "设置",
    "Touchpad side when the screen is wide": "横屏时触控板在哪一侧",
    "Left": "左边",
    "Right": "右边",
    "Right suits steering the pointer with your right thumb.": "放右边适合用右手拇指控制指针。",
    "Back and Fwd jump on the General tab": "通用页前进和后退的跳转时长",
    "5s": "5 秒",
    "10s": "10 秒",
    "15s": "15 秒",
    "30s": "30 秒",
    "Done": "完成",
    "Phone Remote {v} on {name}": "{name} 上的手机遥控器 {v}",
    // an old home screen icon
    "Keep this icon working": "让这个图标一直能用",
    "The router can give this computer a new address, and then this icon stops opening. Open the address that stays the same, add that page to your home screen, then delete this icon.": "路由器可能给这台电脑换地址，到时这个图标就打不开了。打开不会变的新地址，把那个页面添加到主屏幕，再删掉这个图标。",
    "Later": "以后再说",
    "Open new address": "打开新地址",
  },
  "zh-TW": {
    // header and connection
    "Remote": "遙控器",
    "Connecting…": "正在連線…",
    "Connected": "已連線",
    "Switch computer": "切換電腦",
    "Language": "語言",
    "Not paired yet: scan the QR code on the computer": "尚未配對：請掃描電腦上的 QR 碼",
    "Pairing no longer valid: scan the QR code on the computer again": "配對已失效：請重新掃描電腦上的 QR 碼",
    "Too many failed attempts: the computer ignores this device for 5 minutes": "失敗次數過多：電腦會忽略這部裝置 5 分鐘",
    "Clocks don't match: reopen this page": "和電腦的時間不一致：請重新開啟這個頁面",
    "Can't reach the computer: check that the program is running and both are on the same Wi-Fi": "連不上電腦：請確認程式正在執行，而且兩者連上同一個 Wi-Fi",
    "Muted": "已靜音",
    "Volume {n}": "音量 {n}",

    // touchpad
    "Slide to move, tap to click": "滑動可移動指標，輕點可點選",
    "Two fingers: tap to right-click, slide to scroll": "雙指輕點可按右鍵，滑動可捲動",
    "Hold, then slide to drag": "按住不動再滑動可拖曳",

    // play
    "Fullscreen": "全螢幕",
    "Exit": "離開",
    "OK": "確定",
    "General": "通用",
    "Bilibili": "Bilibili",
    "Music": "音樂",
    "Video": "影片",
    "Back {n}s": "倒轉 {n} 秒",
    "Fwd {n}s": "快轉 {n} 秒",
    "Back 10s": "倒轉 10 秒",
    "Fwd 10s": "快轉 10 秒",
    "Skip intro": "跳過片頭",
    "Sleep timer": "定時暫停",
    "{n} min left": "剩 {n} 分鐘",
    "Pausing in {n} min": "{n} 分鐘後暫停",
    "Timer cancelled": "已取消定時",
    "Up": "上",
    "Down": "下",
    "Subtitles": "字幕",
    "Space": "空白鍵",
    "Prev episode": "上一集",
    "Next episode": "下一集",
    "Danmaku": "彈幕",
    "Like": "按讚",
    "Player vol": "播放器音量",
    "Player volume down": "降低播放器音量",
    "Player volume up": "提高播放器音量",
    "Mute": "靜音",
    "Favorite": "收藏",
    "Prev video": "上一部",
    "Next video": "下一部",
    "Theater": "劇院模式",
    "Slower": "減速",
    "Faster": "加速",
    "Prev track": "上一首",
    "Next track": "下一首",
    "Volume down": "降低音量",
    "Scroll up": "向上捲動",
    "Scroll down": "向下捲動",
    "Volume up": "提高音量",
    "Rewind": "倒轉",
    "Play or pause": "播放或暫停",
    "Fast forward": "快轉",

    // browse
    "Page": "頁面",
    "Back": "上一頁",
    "Forward": "下一頁",
    "Reload": "重新整理",
    "Zoom out": "縮小",
    "Zoom in": "放大",
    "Tabs": "分頁",
    "Prev tab": "上個分頁",
    "Next tab": "下個分頁",
    "New tab": "新增分頁",
    "Close tab": "關閉分頁",
    "Sites": "常用網站",
    "Hold one to edit it": "長按可以編輯",
    "+ Add": "+ 新增",
    "Opened {name} on the computer": "已在電腦上開啟 {name}",
    "Add shortcut": "新增捷徑",
    "Edit shortcut": "編輯捷徑",
    "Address": "網址",
    "Name": "名稱",
    "Leave empty to use the page's own title": "留空則使用網頁本身的標題",
    "Cancel": "取消",
    "Save": "儲存",
    "Delete this shortcut": "刪除這個捷徑",
    "Enter an address first": "請先輸入網址",
    "Reading the page…": "正在讀取網頁…",
    "Use the page open on the computer": "填入電腦上開啟的網頁",
    "No web page found on the computer: open it in Chrome or Edge first": "在電腦上找不到網頁：請先用 Chrome 或 Edge 開啟",
    "Can't save: the address should look like bilibili.com or https://…": "無法儲存：網址要像 bilibili.com 或 https://… 這樣",

    // type
    "Type here, or tap the mic on your keyboard to dictate": "在這裡打字，或點鍵盤上的麥克風聽寫",
    "Type only": "只輸入",
    "Type and press Enter": "輸入並按 Enter",
    "Type something above first": "請先在上面輸入文字",
    "Typed and pressed Enter": "已輸入並按 Enter",
    "Typed": "已輸入",
    "Enter": "Enter",
    "New line": "換行",
    "Backspace": "倒退鍵",
    "Select all": "全選",
    "Undo": "復原",
    "Dictate on PC": "電腦聽寫",
    "Backspace on PC": "電腦上的倒退鍵",
    "New AI chat": "AI 新對話",
    "Editing": "編輯",
    "Control": "控制",
    "Close": "收合",
    "Address bar": "網址列",

    // windows
    "Tap a window to bring it to the front": "點一下視窗，把它切換到最前面",
    "Current window": "目前的視窗",
    "To other screen": "移到另一個螢幕",
    "Minimize": "最小化",
    "Maximize": "最大化",
    "Last window": "上一個視窗",
    "All windows": "所有視窗",
    "Page fullscreen": "網頁全螢幕",
    "Can't read the window list": "無法讀取視窗清單",
    "No open windows": "沒有開啟的視窗",
    "Current": "目前",

    // navigation
    "Play": "播放",
    "Browse": "瀏覽",
    "Type": "輸入",
    "Windows": "視窗",

    // computers
    "Not paired": "未配對",
    "Add computer…": "新增電腦…",
    "Rename {name}…": "重新命名 {name}…",
    "Remove {name}": "移除 {name}",
    "Remove {name}? You will have to add it again to use it.": "要移除 {name} 嗎？之後要使用就得重新新增。",
    "Add computer": "新增電腦",
    "Rename this computer": "重新命名這台電腦",
    "Add and switch": "新增並切換",
    "Address shown on that computer's QR page": "那台電腦的 QR 碼頁面上顯示的網址",
    "192.168.1.5:8765/#code": "192.168.1.5:8765/#配對碼",
    "Take a photo of its QR code": "拍下它的 QR 碼",
    "Reading the photo…": "正在辨識照片…",
    "No QR code found in the photo: move closer so the code fills most of it, and try again":
      "照片中找不到 QR 碼：請靠近一點，讓 QR 碼占滿大部分畫面，再試一次",
    "That QR code is not from a Phone Remote QR page": "這個 QR 碼不是來自手機遙控器的 QR 碼頁面",
    "Take a photo of the QR code on that computer's screen, or type the address shown under it. The address is stored only on this device.":
      "拍下那台電腦螢幕上的 QR 碼，或輸入 QR 碼下方顯示的網址。網址只會儲存在這部裝置上。",
    "Leave empty to use the computer's own name": "留空則使用電腦本身的名稱",
    "Incomplete address: it should look like 192.168.1.5:8765/#code, including the part after #": "網址不完整：要像 192.168.1.5:8765/#配對碼 這樣，包含 # 後面的部分",
    "This computer is already added": "這台電腦已經新增過了",
    "Settings": "設定",
    "Touchpad side when the screen is wide": "螢幕夠寬時，觸控板放在哪一側",
    "Left": "左側",
    "Right": "右側",
    "Right suits steering the pointer with your right thumb.": "放在右側適合用右手拇指操控指標。",
    "Back and Fwd jump on the General tab": "「通用」分頁上倒轉和快轉的秒數",
    "5s": "5 秒",
    "10s": "10 秒",
    "15s": "15 秒",
    "30s": "30 秒",
    "Done": "完成",
    "Phone Remote {v} on {name}": "{name} 上的手機遙控器 {v}",
    // an old home screen icon
    "Keep this icon working": "讓這個圖示一直能用",
    "The router can give this computer a new address, and then this icon stops opening. Open the address that stays the same, add that page to your home screen, then delete this icon.": "路由器可能會給這台電腦新的位址，到時這個圖示就打不開了。請開啟不會改變的網址，把那個頁面加到主畫面，再刪除這個圖示。",
    "Later": "稍後再說",
    "Open new address": "開啟新網址",
  },
};

// The language chosen in Settings. Before anyone has chosen, the phone's own language if there is a table for it.
// The line at the top of index.html that hides the page until it is translated asks the same question.
// Chinese is "zh-TW" where Traditional is written and "zh-CN" otherwise; the computer side (i18n.py) sorts it the
// same way. That also covers a plain "zh", which is how phones stored Simplified Chinese up to v0.11.2.
function supported(tag) {
  const parts = tag.toLowerCase().split(/[-_]/);
  const traditional = parts.includes("hant") || (!parts.includes("hans") && parts.some(p => ["tw", "hk", "mo"].includes(p)));
  const code = parts[0] !== "zh" ? parts[0] : traditional ? "zh-TW" : "zh-CN";
  return TABLES[code] ? code : "en";
}
export const lang = supported(store.get("lang") || navigator.language || "");
const table = TABLES[lang] || {};

// Translates one piece of text; {name} style placeholders are filled in from values
export function t(text, values) {
  let result = table[text] || text;
  for (const key in values || {}) result = result.replace("{" + key + "}", values[key]);
  return result;
}

// Translates what is written in index.html: visible text, placeholders and labels for screen readers
function translatePage() {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const text = node.nodeValue.trim();
    if (table[text]) node.nodeValue = node.nodeValue.replace(text, table[text]);
  }
  ["placeholder", "aria-label"].forEach(attribute => document.querySelectorAll("[" + attribute + "]").forEach(el => {
    el.setAttribute(attribute, t(el.getAttribute(attribute)));
  }));
  document.title = t(document.title);
  document.documentElement.lang = lang;
}

// The language itself is chosen in Settings (settings.js)
export function initLanguage() {
  if (lang !== "en") translatePage();
  document.documentElement.classList.remove("translating");
}
