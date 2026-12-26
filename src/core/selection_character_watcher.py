import re

import cv2
import numpy as np
import pytesseract
from numpy import random
from PIL import Image

from common.common_qt import *
from core.game_screen_capturer import GameScreenCapturer
from core.image_processor import ImageProcessor
from core.open_cv_processor import OpenCVProcessor

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
LV_RE = re.compile(r"L[vV]\s*(\d{1,3})")


class SelectionCharacterWatcher(QObject):
    character_detected = Signal(int, str)  # hwnd, character name

    INTERVAL_MS = 1000
    STABLE_READS = 2
    SCALE = 4

    def __init__(self, ip: ImageProcessor, gsc: GameScreenCapturer, parent=None):
        super().__init__(parent)
        self._ip = ip
        self._gsc = gsc
        self._hwnds: set[int] = set()
        self._names: dict[int, str] = {}  # tên đã xác nhận
        self._pending: dict[int, tuple[str, int]] = {}  # hwnd -> (tên, số lần trùng)

        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVAL_MS)
        self._timer.timeout.connect(self._tick)
        self._opencv = OpenCVProcessor()

    def watch(self, hwnd: int):
        self._hwnds.add(hwnd)

    def unwatch(self, hwnd: int):
        self._hwnds.discard(hwnd)
        self._names.pop(hwnd, None)
        self._pending.pop(hwnd, None)

    def start(self):
        self._timer.start()

    def _tick(self):
        for hwnd in list(self._hwnds):
            self._check(hwnd)

    def _check(self, hwnd: int):
        fullImg = self._gsc.capture_game_client(hwnd)
        if fullImg is None:
            return  # minimize/đóng, bỏ qua lượt này
        character_roi = self._ip.crop_region(fullImg, CHARACTER_REGION_NAME)
        if not self.panel_visible(character_roi):
            self._pending.pop(hwnd, None)
            return

        processed_img = self._opencv.preprocess_text(character_roi)

        # full_text = pytesseract.image_to_string(
        #     processed_img, lang="vie+eng", config="--psm 6"
        # )

        list_str = self.read_lines(processed_img)
        character_info = " - ".join(list_str)
        character_name = self.get_character_name(list_str)

        # if character_name:
        #     self.character_detected.emit(hwnd, character_info)
        last, count = self._pending.get(hwnd, ("", 0))
        count = count + 1 if character_name == last else 1
        self._pending[hwnd] = (character_name, count)
        if (
            count >= self.STABLE_READS
            and self._names.get(hwnd) != character_name
            and character_name
        ):
            self._names[hwnd] = character_name
            self.character_detected.emit(hwnd, character_name)
            # self._ocv2.save_processed_img(processed_img, ASSETS_DIR / "character info")
        debugger = True

    def read_lines(self, panel: Image.Image) -> list[str]:
        t = time.perf_counter()
        text = pytesseract.image_to_string(panel, lang="vie", config="--psm 6")
        final_result = []
        lines = text.splitlines()
        for ln in lines:
            cleaned_line = ln.strip()
            if cleaned_line:
                final_result.append(cleaned_line)
        if len(final_result) >= 2:
            final_result[1] = re.sub(r"\s+", "", final_result[1])
        print(f"read_lines --- {(time.perf_counter() - t) * 1000:.0f} ms")
        return final_result

    def get_character_name(self, list_str: list[str]):
        if len(list_str) < 2:
            return None
        m = LV_RE.search(list_str[0])
        if not m:
            return None  # không có "Lv N" -> không phải khung nhân vật
        name = re.split(r"[(\[{（]", list_str[1], maxsplit=1)[0]
        return name

    def panel_visible(self, panel: Image.Image, min_ratio=0.02, max_ratio=0.35) -> bool:
        gray = np.asarray(panel.convert("L"))
        ratio = (gray > 170).mean()  # tỉ lệ pixel sáng (chữ trắng)
        result = min_ratio < ratio < max_ratio
        return result
