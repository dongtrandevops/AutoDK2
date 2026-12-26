import ctypes

import numpy as np
import win32con
import win32gui
import win32ui
from PIL import Image, ImageDraw

from common.common_qt import *
from model.game_roi_model import RegionModel


class ImageProcessor:
    def get_anchors(
        self,
        left: int,
        top: int,
        right: int,
        bottom: int,
        w: int,
        h: int,
    ):
        return {
            "dx_left": left - w / 2,
            "dx_right": right - w / 2,
            "gap_bottom": h - bottom,
            "box_h": bottom - top,
            "w": w,
            "h": h,
        }

    def region_box(
        self, name: str, w: int, h: int, pad: int | None = None
    ) -> tuple[int, int, int, int]:
        region = REGIONS[name]
        a = region.smal_anchor if h < SMALL_HEIGHT_LIMIT else region.nomal_anchor
        p = region.pad if pad is None else pad

        cx = w / 2
        bottom = h - a.gap_bottom

        left = round(cx + a.dx_left) - p
        right = round(cx + a.dx_right) + p
        top = round(bottom - a.box_h) - p
        bottom = round(bottom) + p

        return max(left, 0), max(top, 0), min(right, w), min(bottom, h)

    def crop_region(
        self, img: Image.Image, name: str, pad: int | None = None
    ) -> Image.Image:
        return img.crop(self.region_box(name, *img.size, pad))

    def crop_regions(self, img: Image.Image, *names: str) -> dict[str, Image.Image]:
        return {n: self.crop_region(img, n) for n in names}

    def print_character_anchor(self):
        print(
            self.get_anchors(
                CHARACTER_CARD_ROI_800_600[0],
                CHARACTER_CARD_ROI_800_600[1],
                CHARACTER_CARD_ROI_800_600[2],
                CHARACTER_CARD_ROI_800_600[3],
                CHARACTER_CARD_ROI_800_600[4],
                CHARACTER_CARD_ROI_800_600[5],
            )
        )
        print(
            self.get_anchors(
                CHARACTER_CARD_ROI_1024_768[0],
                CHARACTER_CARD_ROI_1024_768[1],
                CHARACTER_CARD_ROI_1024_768[2],
                CHARACTER_CARD_ROI_1024_768[3],
                CHARACTER_CARD_ROI_1024_768[4],
                CHARACTER_CARD_ROI_1024_768[5],
            )
        )
        print(
            self.get_anchors(
                CHARACTER_CARD_ROI_1920_1080[0],
                CHARACTER_CARD_ROI_1920_1080[1],
                CHARACTER_CARD_ROI_1920_1080[2],
                CHARACTER_CARD_ROI_1920_1080[3],
                CHARACTER_CARD_ROI_1920_1080[4],
                CHARACTER_CARD_ROI_1920_1080[5],
            )
        )
        print(
            self.get_anchors(
                CHARACTER_CARD_ROI_2560_1377[0],
                CHARACTER_CARD_ROI_2560_1377[1],
                CHARACTER_CARD_ROI_2560_1377[2],
                CHARACTER_CARD_ROI_2560_1377[3],
                CHARACTER_CARD_ROI_2560_1377[4],
                CHARACTER_CARD_ROI_2560_1377[5],
            )
        )
