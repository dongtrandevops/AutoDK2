from common.common_qt import *
from model.game_client_model import GameClientModel, GameProcessModel

GAME_PROCESS_NAME = "dj2.exe"


class GameClient:
    def scan_game_clients(self) -> list[GameClientModel]:
        gameProcess = self.scan_game_processes()
        rs: list[GameClientModel] = []
        for gp in gameProcess:
            gc = self.get_game_windows_by_pid(gp.pid)
            if gc is not None:
                rs.append(gc)
        return rs

    def get_game_windows_by_pid(self, target_pid: int) -> GameClientModel | None:
        found_game_window: GameClientModel | None = None

        def enum_callback(hwnd, _thread_id):
            nonlocal found_game_window
            if not win32gui.IsWindow(hwnd):
                return
            if not win32gui.IsWindowVisible(hwnd):
                return
            if win32gui.GetParent(hwnd) != 0:
                return

            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            width = right - left
            height = bottom - top

            if width <= 0 or height <= 0:
                return

            _thread_id, pid = win32process.GetWindowThreadProcessId(hwnd)
            if pid != target_pid:
                return

            found_game_window = GameClientModel(
                pid=pid,
                hwnd=hwnd,
                title=win32gui.GetWindowText(hwnd),
            )

        win32gui.EnumWindows(enum_callback, None)
        return found_game_window

    def scan_game_processes(self) -> list[GameProcessModel]:
        gamePorcesses: list[GameProcessModel] = []
        attrs = [
            "pid",
            "name",
            "exe",
            "create_time",
            "memory_info",
            "cpu_percent",
            "status",
        ]
        for process in psutil.process_iter(attrs=attrs, ad_value=None):
            processInfo = process.info
            processName = processInfo.get("name")
            if processName and processName.lower() == GAME_PROCESS_NAME:
                gameClient = GameProcessModel(
                    name=processInfo["name"], pid=processInfo["pid"], exe="", status=""
                )
                gamePorcesses.append(gameClient)

        return gamePorcesses
