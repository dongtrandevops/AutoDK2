from dataclasses import dataclass


@dataclass
class GameClientModel:
    hwnd: int
    pid: int
    title: str
    width: int
    height: int
    character_name: str = ""


@dataclass
class GameProcessModel:
    pid: int
    name: str
    exe: str
    status: str
