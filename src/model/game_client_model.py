from dataclasses import dataclass


@dataclass
class GameClientModel:
    hwnd: int
    pid: int
    title: str
    width: int
    height: int


@dataclass
class GameProcessModel:
    pid: int
    name: str
    exe: str
    status: str
