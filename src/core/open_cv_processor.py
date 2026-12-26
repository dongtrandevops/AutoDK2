import ctypes
from pathlib import Path

import cv2
import numpy as np
import win32con
import win32gui
import win32ui
from PIL import Image

from common.common_qt import *

SCALE = 4


class OpenCVProcessor:
    def preprocess_text1(self, img: Image.Image):
        rgb_img = np.array(img.convert("RGB"))
        gray_img = cv2.cvtColor(rgb_img, cv2.COLOR_BGR2GRAY)
        denoised_img = cv2.bilateralFilter(gray_img, d=5, sigmaColor=50, sigmaSpace=50)
        scaled_img = cv2.resize(
            denoised_img, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_CUBIC
        )
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(scaled_img)

        thresh = cv2.adaptiveThreshold(
            enhanced,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            blockSize=15,
            C=4,
        )
        result = cv2.bitwise_not(thresh)
        return result

    def preprocess_text(self, img: Image.Image):
        t = time.perf_counter()
        rgb_img = np.array(img.convert("RGB"))
        gray_img = cv2.cvtColor(rgb_img, cv2.COLOR_BGR2GRAY)
        scaled_img = cv2.resize(
            gray_img, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_CUBIC
        )
        _, bw = cv2.threshold(
            scaled_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )  # Threshold
        bw = cv2.bitwise_not(bw)
        print(f"preprocess_text --- {(time.perf_counter() - t) * 1000:.0f} ms")
        return bw

    def save_processed_img(self, bw, path):
        now_time = datetime.now().strftime("%Y-%m-%d, %H-%M-%S")
        cv2.imwrite(path / f"processed_img_{now_time}.png", bw)
