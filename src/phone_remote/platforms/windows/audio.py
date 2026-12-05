"""Windows：读系统音量。直接调用系统音频接口（Core Audio），不依赖第三方库。"""
from ctypes import POINTER, byref, c_float, c_int, c_ulong, c_void_p

from .com import CLSCTX_ALL, GUID, create, guid, method, release

CLSID_DEVICE_ENUMERATOR = guid("{BCDE0395-E52F-467C-8E3D-C4579291692E}")
IID_DEVICE_ENUMERATOR = guid("{A95664D2-9614-4F35-A746-DE8DB63617E6}")
IID_ENDPOINT_VOLUME = guid("{5CDF2C82-841E-4546-9722-0CF74078229A}")

# 各接口里用到的方法在虚函数表中的位置
GET_DEFAULT_ENDPOINT = 4   # IMMDeviceEnumerator
ACTIVATE = 3               # IMMDevice
GET_VOLUME_SCALAR = 9      # IAudioEndpointVolume
GET_MUTE = 15


def read_volume():
    """返回 (音量 0-100, 是否静音)；读不到（比如没有输出设备）时返回 None。可以从任何线程调用。"""
    enumerator = create(CLSID_DEVICE_ENUMERATOR, IID_DEVICE_ENUMERATOR)
    device, volume = c_void_p(), c_void_p()
    try:
        if not enumerator:
            return None
        # 每次都重新取默认设备，这样切换耳机和扬声器后读到的是新设备
        if method(enumerator, GET_DEFAULT_ENDPOINT, c_int, c_int, POINTER(c_void_p))(
                enumerator, 0, 1, byref(device)) < 0:
            return None
        if method(device, ACTIVATE, POINTER(GUID), c_ulong, c_void_p, POINTER(c_void_p))(
                device, byref(IID_ENDPOINT_VOLUME), CLSCTX_ALL, None, byref(volume)) < 0:
            return None
        level, muted = c_float(), c_int()
        if method(volume, GET_VOLUME_SCALAR, POINTER(c_float))(volume, byref(level)) < 0:
            return None
        if method(volume, GET_MUTE, POINTER(c_int))(volume, byref(muted)) < 0:
            return None
        return round(level.value * 100), bool(muted.value)
    finally:
        release(volume, device, enumerator)
