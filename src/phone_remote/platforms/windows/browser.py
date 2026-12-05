"""Windows: the address of the page open in a browser, read from its address bar through UI Automation.

UI Automation is the system interface screen readers use, so this needs no browser extension and sends
no keys: the page, the clipboard and a fullscreen video are left alone. Chrome, Edge and other Chromium
browsers show the address without "https://" (bilibili.com/video/...); saving a shortcut adds it back.
"""
import ctypes
from ctypes import POINTER, byref, c_int, c_ushort, c_void_p

from . import com
from .windows import list_windows

# Process names of the browsers whose windows are read, without ".exe"
BROWSERS = {"chrome", "msedge", "brave", "vivaldi", "opera", "firefox"}

CLSID_UIAUTOMATION = com.guid("{FF48DBA4-60EF-4201-AA87-54103EEF594E}")
IID_UIAUTOMATION = com.guid("{30CBE57D-D9D0-452A-AB13-7AC5AC4825EE}")
# Positions in the tables of methods
ELEMENT_FROM_HANDLE = 6          # IUIAutomation
CREATE_PROPERTY_CONDITION = 23   # IUIAutomation
FIND_FIRST = 5                   # IUIAutomationElement
GET_CURRENT_PROPERTY_VALUE = 10  # IUIAutomationElement
TREE_SCOPE_DESCENDANTS = 4
CONTROL_TYPE_PROPERTY = 30003
EDIT_CONTROL_TYPE = 50004
VALUE_PROPERTY = 30045
VT_I4, VT_BSTR = 3, 8

oleaut32 = ctypes.windll.oleaut32


class VARIANT(ctypes.Structure):
    # Type tag, padding, then room for the largest value (two pointers) on 64-bit Windows
    _fields_ = [("vt", c_ushort), ("pad1", c_ushort), ("pad2", c_ushort), ("pad3", c_ushort),
                ("value", c_void_p), ("value2", c_void_p)]


def looks_like_address(text):
    """A web address as an address bar shows it: with http(s):// or without, never a browser's own page."""
    if not text or any(ch.isspace() for ch in text):
        return False
    if "://" in text:
        return text.startswith(("http://", "https://"))
    host = text.split("/", 1)[0]
    return "." in host or host.split(":", 1)[0] == "localhost"


def pick(windows, read):
    """The address in the frontmost browser window that shows one; "" when none does.

    windows are front to back, as list_windows gives them; read(hwnd) is that window's address bar text.
    A window passed over shows an empty bar (a new tab), a browser page of its own (settings), or has
    no bar at all (an installed web app, where the first text box found is on the page).
    """
    for window in windows:
        if window["app"].lower() in BROWSERS:
            text = read(window["id"])
            if looks_like_address(text):
                return text
    return ""


def read_address_bar(hwnd, uia):
    """The text in the first text box of the window: the address bar, in a browser. "" when there is none."""
    window, condition, box = c_void_p(), c_void_p(), c_void_p()
    value = VARIANT()
    try:
        if com.method(uia, ELEMENT_FROM_HANDLE, c_void_p, POINTER(c_void_p))(uia, hwnd, byref(window)) < 0:
            return ""
        edit = VARIANT(vt=VT_I4, value=EDIT_CONTROL_TYPE)
        if com.method(uia, CREATE_PROPERTY_CONDITION, c_int, VARIANT, POINTER(c_void_p))(
                uia, CONTROL_TYPE_PROPERTY, edit, byref(condition)) < 0:
            return ""
        if com.method(window, FIND_FIRST, c_int, c_void_p, POINTER(c_void_p))(
                window, TREE_SCOPE_DESCENDANTS, condition, byref(box)) < 0 or not box:
            return ""
        if com.method(box, GET_CURRENT_PROPERTY_VALUE, c_int, POINTER(VARIANT))(
                box, VALUE_PROPERTY, byref(value)) < 0:
            return ""
        return ctypes.wstring_at(value.value).strip() if value.vt == VT_BSTR and value.value else ""
    finally:
        oleaut32.VariantClear(byref(value))
        com.release(box, condition, window)


def current_page():
    """The address of the page in the frontmost browser window, or "" when there is none to read."""
    uia = com.create(CLSID_UIAUTOMATION, IID_UIAUTOMATION)
    if not uia:
        return ""
    try:
        return pick(list_windows(), lambda hwnd: read_address_bar(hwnd, uia))
    finally:
        com.release(uia)
