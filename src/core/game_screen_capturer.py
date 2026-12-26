import ctypes
from pathlib import Path

import numpy as np
import win32con
import win32gui
import win32ui
from PIL import Image

from common.common_qt import *

# capture only the game client area, excluding the title bar and window borders
PW_CLIENTONLY = 1

# capture full window game client
PW_RENDERFULLCONTENT = 2
_user32 = ctypes.windll.user32


class GameScreenCapturer:
    def capture_game_client(self, hwnd: int) -> Image.Image | None:
        if not win32gui.IsWindow(hwnd):
            return None
        if win32gui.IsIconic(hwnd):
            return None

        left, top, right, bottom = win32gui.GetClientRect(hwnd)

        width = right - left
        height = bottom - top

        if width <= 0 or height <= 0:
            return None

        hwnd_dc = win32gui.GetDC(hwnd)

        if not hwnd_dc:
            return None

        game_client_dc = bitmap = memory_dc = None

        try:
            game_client_dc = win32ui.CreateDCFromHandle(hwnd_dc)
            bitmap = win32ui.CreateBitmap()
            bitmap.CreateCompatibleBitmap(game_client_dc, width, height)
            memory_dc = game_client_dc.CreateCompatibleDC()
            old = memory_dc.SelectObject(bitmap)

            result = _user32.PrintWindow(hwnd, memory_dc.GetSafeHdc(), PW_CLIENTONLY)
            if not result:
                return None

            bitmap_data = bitmap.GetBitmapBits(True)
            memory_dc.SelectObject(old)
            img = Image.frombuffer(
                "RGB", (width, height), bitmap_data, "raw", "BGRX", 0, 1
            )

            # check the img is black
            # if img.getextrema() == ((0, 0), (0, 0), (0, 0)):
            #     return None

        finally:
            if bitmap is not None:
                win32gui.DeleteObject(bitmap.GetHandle())
            if memory_dc is not None:
                memory_dc.DeleteDC()
            if game_client_dc is not None:
                game_client_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwnd_dc)
        return img
