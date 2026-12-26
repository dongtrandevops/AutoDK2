from dataclasses import dataclass


@dataclass
class RegionModel:
    # top: int
    # left: int
    # right: int
    # bottom: int
    # width: int
    # height: int
    smal_anchor: AnchorModel  # noqa: F821
    nomal_anchor: AnchorModel  # noqa: F821
    pad: int = 6


@dataclass
class AnchorModel:
    dx_left: int
    dx_right: int
    gap_bottom: int
    box_h: int
