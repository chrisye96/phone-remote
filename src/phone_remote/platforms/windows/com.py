"""Windows: calling system COM interfaces through ctypes, without a third-party library.

Used for the volume (audio.py) and for reading a browser's address bar (browser.py).
"""
import ctypes
import threading
from ctypes import POINTER, byref, c_long, c_ulong, c_void_p

ole32 = ctypes.windll.ole32
ole32.CoCreateInstance.argtypes = [c_void_p, c_void_p, c_ulong, c_void_p, POINTER(c_void_p)]
CLSCTX_ALL = 23
RELEASE = 2  # IUnknown::Release, in every interface's table of methods


class GUID(ctypes.Structure):
    _fields_ = [("d1", c_ulong), ("d2", ctypes.c_ushort), ("d3", ctypes.c_ushort),
                ("d4", ctypes.c_ubyte * 8)]


def guid(text):
    value = GUID()
    ole32.CLSIDFromString(ctypes.c_wchar_p(text), byref(value))
    return value


def method(obj, index, *argtypes):
    """The method at position index in obj's table of methods, ready to call with obj first."""
    vtable = ctypes.cast(obj, POINTER(POINTER(c_void_p)))[0]
    return ctypes.WINFUNCTYPE(c_long, c_void_p, *argtypes)(vtable[index])


def release(*objs):
    for obj in objs:
        if obj:
            method(obj, RELEASE)(obj)


_thread = threading.local()


def init_thread():
    """COM must be started once in each thread that uses it; each request to the server runs in its own."""
    if not getattr(_thread, "ready", False):
        ole32.CoInitializeEx(None, 0)
        _thread.ready = True


def create(clsid, iid):
    """A new instance of the class clsid, as interface iid; None when the system does not have it."""
    init_thread()
    obj = c_void_p()
    if ole32.CoCreateInstance(byref(clsid), None, CLSCTX_ALL, byref(iid), byref(obj)) < 0:
        return None
    return obj
