import ctypes

import numpy as np
import win32con
import win32gui
import win32ui
from PIL import Image

from common.common_qt import *

GRAPHICS_DLLS = {
    "d3d9.dll": "DirectX 9",
    "d3d10.dll": "DirectX 10",
    "d3d10_1.dll": "DirectX 10.1",
    "d3d11.dll": "DirectX 11",
    "d3d12.dll": "DirectX 12",
    "opengl32.dll": "OpenGL",
    "vulkan-1.dll": "Vulkan",
    "gdi32.dll": "GDI ()",
}

PW_RENDERFULLCONTENT = 0x00000002


class CheckGraphicsGameClient:
    def detect_graphics_api(self, pid: int) -> list[str]:
        found = []
        try:
            mm = psutil.Process(pid).memory_maps()
            for m in mm:
                name = m.path.lower().rsplit("\\", 1)[-1]
                if name in GRAPHICS_DLLS:
                    found.append(GRAPHICS_DLLS[name])
        except psutil.Error:
            pass
        return sorted(set(found))

    def capture_window(self, hwnd: int) -> Image.Image | None:
        left, top, right, bottom = win32gui.GetClientRect(hwnd)
        w, h = right - left, bottom - top
        if w <= 0 or h <= 0:
            return None

        hwnd_dc = win32gui.GetWindowDC(hwnd)
        src_dc = win32ui.CreateDCFromHandle(hwnd_dc)
        mem_dc = src_dc.CreateCompatibleDC()
        bmp = win32ui.CreateBitmap()
        bmp.CreateCompatibleBitmap(src_dc, w, h)
        mem_dc.SelectObject(bmp)

        ctypes.windll.user32.PrintWindow(
            hwnd, mem_dc.GetSafeHdc(), PW_RENDERFULLCONTENT
        )

        info = bmp.GetInfo()
        data = bmp.GetBitmapBits(True)
        img = Image.frombuffer(
            "RGB", (info["bmWidth"], info["bmHeight"]), data, "raw", "BGRX", 0, 1
        )

        win32gui.DeleteObject(bmp.GetHandle())
        mem_dc.DeleteDC()
        src_dc.DeleteDC()
        win32gui.ReleaseDC(hwnd, hwnd_dc)
        return img
