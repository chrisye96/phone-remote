"""Interface language for what the computer shows: tray menu, QR page, console output.

The code is written in English; other languages are looked up here by the English text.
The phone page has its own table in web/js/i18n.js.
"""
import locale
import subprocess
import sys

LANGUAGES = {"en": "English", "zh-CN": "简体中文", "zh-TW": "繁體中文"}
DEFAULT = "en"

_TABLES = {
    "zh-CN": {
        "Phone Remote": "手机遥控器",
        # tray menu
        "Show QR code": "显示二维码",
        "Start at login": "开机自动启动",
        "Re-pair (unpairs every phone)": "重新配对（已配对的手机全部失效）",
        "Language": "语言",
        "Quit": "退出",
        "About (v%s)": "关于（v%s）",
        "Support this project": "支持这个项目",
        "Update available: v%s (opens the download page)": "有新版本 v%s（点击打开下载页）",
        "A newer version is available: v%s": "有新版本可用：v%s",
        # console
        "Port %d is already in use. Phone Remote is probably running already.": "端口 %d 已被占用，程序可能已经在运行。",
        "Port %d is blocked or reserved on this computer, so Phone Remote could not start.":
            "端口 %d 在这台电脑上被禁用或保留了，手机遥控器无法启动。",
        "To use another port, change the port number in this file to one between 1024 and 49151, "
        "then start Phone Remote again and scan the new QR code: %s":
            "要换一个端口，请把这个文件里的端口号改成 1024 到 49151 之间的数字，然后重新启动手机遥控器，再扫一次新的二维码：%s",
        "Phone Remote is running. Open this address on your phone, or scan the QR code that just opened:":
            "手机遥控器已启动。手机打开这个网址（或扫电脑上弹出的二维码）：",
        "No permission to control this computer yet. Open System Settings > Privacy & Security > Accessibility,":
            "还没有控制权限：打开 系统设置 > 隐私与安全性 > 辅助功能，",
        "turn on the app that runs this program, then start it again.": "把运行本程序的应用打开，然后重新启动本程序。",
        "Feature switches are in this file: %s": "功能开关在这个文件里：%s",
        "Keep this window open while you use the remote. Closing it quits.": "用的时候保持这个窗口开着，关掉窗口就是退出。",
        "Only Windows and macOS are supported.": "只支持 Windows 和 macOS。",
        # QR page
        "Scan with your phone's camera": "用手机相机扫码",
        "Your phone and this computer need to be on the same Wi-Fi.": "手机和这台电脑需要连在同一个 Wi-Fi 上。",
        "Can't scan? Open this address in your phone's browser:": "扫不了？在手机浏览器里打开这个地址：",
        "Copy": "复制",
        "Add the page to your home screen to open it like an app next time.":
            "打开后“添加到主屏幕”，下次像 App 一样点图标就能用。",
        "This code is the key to this computer, so keep it to yourself. If it gets out, choose Re-pair in the tray menu.":
            "这个二维码是这台电脑的钥匙，不要发给别人。万一泄露，在托盘菜单里点“重新配对”。",
        "This code is the key to this computer, so keep it to yourself. If it gets out, restart with --reset-pairing.":
            "这个二维码是这台电脑的钥匙，不要发给别人。万一泄露，加上 --reset-pairing 重新启动。",
        "You can close this page. Phone Remote keeps running in the system tray; right-click its icon to see this page again or to quit.":
            "这个页面可以关掉。程序留在任务栏右下角的托盘里，右键它的图标可以再次打开这个页面，或者退出。",
        "You can close this page. Phone Remote keeps running in the menu bar; click its icon to see this page again or to quit.":
            "这个页面可以关掉。程序留在屏幕顶部的菜单栏里，点它的图标可以再次打开这个页面，或者退出。",
        "You can close this page, but keep the Phone Remote terminal window open.":
            "这个页面可以关掉，但不要关闭遥控器的命令行窗口。",
        "One more step on a Mac": "在 Mac 上还差一步",
        "Phone Remote is not allowed to press keys or move the mouse on this Mac yet. "
        "Open System Settings > Privacy & Security > Accessibility and turn on %s "
        "(use the + button if it is not in the list). Then quit Phone Remote and open it again.":
            "手机遥控器现在还不能在这台 Mac 上按键或移动鼠标。打开 系统设置 > 隐私与安全性 > 辅助功能，"
            "把 %s 打开（列表里没有就点 + 号添加），然后退出手机遥控器并重新打开。",
        "Terminal": "终端",
    },
    "zh-TW": {
        "Phone Remote": "手機遙控器",
        # tray menu
        "Show QR code": "顯示 QR 碼",
        "Start at login": "登入時自動啟動",
        "Re-pair (unpairs every phone)": "重新配對（所有已配對的手機都會失效）",
        "Language": "語言",
        "Quit": "結束",
        "About (v%s)": "關於（v%s）",
        "Support this project": "贊助這個專案",
        "Update available: v%s (opens the download page)": "有新版本 v%s（點一下開啟下載頁面）",
        "A newer version is available: v%s": "有較新的版本：v%s",
        # console
        "Port %d is already in use. Phone Remote is probably running already.": "連接埠 %d 已被占用，手機遙控器可能已經在執行。",
        "Port %d is blocked or reserved on this computer, so Phone Remote could not start.":
            "連接埠 %d 在這台電腦上被封鎖或保留，因此手機遙控器無法啟動。",
        "To use another port, change the port number in this file to one between 1024 and 49151, "
        "then start Phone Remote again and scan the new QR code: %s":
            "若要改用其他連接埠，請把這個檔案裡的連接埠號碼改成 1024 到 49151 之間的數字，再重新啟動手機遙控器並掃描新的 QR 碼：%s",
        "Phone Remote is running. Open this address on your phone, or scan the QR code that just opened:":
            "手機遙控器正在執行。請在手機上開啟這個網址，或掃描剛才開啟的 QR 碼：",
        "No permission to control this computer yet. Open System Settings > Privacy & Security > Accessibility,":
            "還沒有控制這台電腦的權限。請開啟「系統設定 > 隱私權與安全性 > 輔助使用」，",
        "turn on the app that runs this program, then start it again.": "允許執行這個程式的應用程式，再重新啟動本程式。",
        "Feature switches are in this file: %s": "功能開關在這個檔案裡：%s",
        "Keep this window open while you use the remote. Closing it quits.": "使用遙控器時請讓這個視窗保持開啟，關閉視窗就會結束程式。",
        "Only Windows and macOS are supported.": "只支援 Windows 和 macOS。",
        # QR page
        "Scan with your phone's camera": "用手機相機掃描",
        "Your phone and this computer need to be on the same Wi-Fi.": "手機和這台電腦需要連上同一個 Wi-Fi。",
        "Can't scan? Open this address in your phone's browser:": "無法掃描？請在手機的瀏覽器中開啟這個網址：",
        "Copy": "複製",
        "Add the page to your home screen to open it like an app next time.":
            "把頁面加到主畫面，下次就能像 App 一樣開啟。",
        "This code is the key to this computer, so keep it to yourself. If it gets out, choose Re-pair in the tray menu.":
            "這個 QR 碼是這台電腦的鑰匙，請不要給別人看。萬一外流，請在系統匣選單中選擇「重新配對」。",
        "This code is the key to this computer, so keep it to yourself. If it gets out, restart with --reset-pairing.":
            "這個 QR 碼是這台電腦的鑰匙，請不要給別人看。萬一外流，請加上 --reset-pairing 重新啟動。",
        "You can close this page. Phone Remote keeps running in the system tray; right-click its icon to see this page again or to quit.":
            "這個頁面可以關閉。手機遙控器會繼續在系統匣中執行；在它的圖示上按右鍵，可以再次顯示這個頁面或結束程式。",
        "You can close this page. Phone Remote keeps running in the menu bar; click its icon to see this page again or to quit.":
            "這個頁面可以關閉。手機遙控器會繼續在選單列中執行；點一下它的圖示，可以再次顯示這個頁面或結束程式。",
        "You can close this page, but keep the Phone Remote terminal window open.":
            "這個頁面可以關閉，但請讓手機遙控器的終端機視窗保持開啟。",
        "One more step on a Mac": "在 Mac 上還差一步",
        "Phone Remote is not allowed to press keys or move the mouse on this Mac yet. "
        "Open System Settings > Privacy & Security > Accessibility and turn on %s "
        "(use the + button if it is not in the list). Then quit Phone Remote and open it again.":
            "手機遙控器目前還不能在這台 Mac 上按鍵或移動滑鼠。請開啟「系統設定 > 隱私權與安全性 > 輔助使用」，"
            "允許「%s」（如果不在清單中，請按 + 按鈕加入），然後結束手機遙控器並重新開啟。",
        "Terminal": "終端機",
    },
}

language = DEFAULT


def _supported(name):
    """The language of a locale name such as zh_CN or zh-Hans_US, if there is a table for it; English otherwise.

    Chinese is "zh-TW" where Traditional is written and "zh-CN" otherwise; the phone page (web/js/i18n.js) sorts
    it the same way.
    """
    parts = (name or "").strip().lower().replace("_", "-").split("-")
    code = parts[0]
    if code == "zh":
        # cht is what Python calls the Traditional Chinese of a Windows without a region
        traditional = "hans" not in parts and not {"hant", "cht", "tw", "hk", "mo"}.isdisjoint(parts)
        code = "zh-TW" if traditional else "zh-CN"
    return code if code in LANGUAGES else DEFAULT


def system_language():
    """The language the computer itself is set to, for the first start, before anyone has chosen one."""
    try:
        if sys.platform == "win32":
            import ctypes
            name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
        elif sys.platform == "darwin":
            # An app opened from the Finder is given no LANG, so ask the system settings instead
            name = subprocess.run(["defaults", "read", "-g", "AppleLocale"],
                                  capture_output=True, text=True, timeout=2).stdout
        else:
            name = locale.getlocale()[0]
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        name = None
    return _supported(name)


def set_language(code):
    global language
    language = code if code in LANGUAGES else DEFAULT


def t(text, code=None):
    """The text in the chosen language, or in the language named by code."""
    return _TABLES.get(code or language, {}).get(text, text)
