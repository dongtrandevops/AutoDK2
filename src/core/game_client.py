from common.common_qt import *
from core.game_screen_capturer import GameScreenCapturer
from model.game_client_model import GameClientModel, GameProcessModel

GAME_PROCESS_NAME = "dj2.exe"


class GameClient(QObject):
    client_added = Signal(GameClientModel)
    client_removed = Signal(int)

    SCAN_INTERVAL_MS = 1500

    def __init__(self, parent=None):
        super().__init__(parent)

        self._game_clients: dict[int, GameClientModel] = {}

        self._timer = QTimer(self)
        self._timer.setInterval(self.SCAN_INTERVAL_MS)
        self._timer.timeout.connect(self.update_game_client)

    def update_game_client(self):
        # t = time.perf_counter()
        self.scan_game_clients()
        # print(f"all {(time.perf_counter() - t) * 1000:.0f} ms")

        current_game_clients = {gc.hwnd: gc for gc in self.scan_game_clients()}

        for hwnd in current_game_clients.keys() - self._game_clients.keys():
            self.client_added.emit(current_game_clients[hwnd])

        for hwnd in self._game_clients.keys() - current_game_clients.keys():
            self.client_removed.emit(hwnd)

        # for hwnd in current_game_clients.keys() & self._clients.keys():
        #     if current_game_clients[hwnd] != self._clients[hwnd]:
        #         self.client_updated.emit(current_game_clients[hwnd])

        self._game_clients = current_game_clients

    def start(self):
        self.update_game_client()
        self._timer.start()

    def scan_game_clients(self) -> list[GameClientModel]:
        # t = time.perf_counter()
        gameProcess = self.scan_game_processes()
        # print(f"gameProcess {(time.perf_counter() - t) * 1000:.0f} ms")

        rs: list[GameClientModel] = []
        for gp in gameProcess:
            gc = self.get_game_windows_by_pid(gp.pid)
            if gc is not None:
                rs.append(gc)
        return rs

    def get_game_windows_by_pid(self, target_pid: int) -> GameClientModel | None:
        found_game_window: GameClientModel | None = None
        largest_window_area = 0

        def enum_callback(hwnd, _thread_id):
            nonlocal found_game_window, largest_window_area
            if not win32gui.IsWindowVisible(hwnd):
                return True
            if win32gui.GetParent(hwnd) != 0:
                return True

            thread_id, pid = win32process.GetWindowThreadProcessId(hwnd)
            if pid != target_pid:
                return True

            if not win32gui.GetWindowText(hwnd):
                return True

            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            width = right - left
            height = bottom - top

            # Identify the main game window, assuming it is the last largest window
            window_area = (right - left) * (bottom - top)
            if window_area > largest_window_area:
                largest_window_area = window_area
                found_game_window = GameClientModel(
                    pid=pid,
                    hwnd=hwnd,
                    title=win32gui.GetWindowText(hwnd),
                    width=width,
                    height=height,
                )

            title = win32gui.GetWindowText(hwnd)
            if not title:
                return True

        win32gui.EnumWindows(enum_callback, None)
        return found_game_window

    def scan_game_processes(self) -> list[GameProcessModel]:
        gamePorcesses: list[GameProcessModel] = []

        # For optimizing performance
        # do not retrieving  "memory_info", "cpu_percent","status" fields
        attrs = [
            "pid",
            "name",
            # "exe",
            # "create_time",
            # "memory_info",
            # "cpu_percent",
            # "status",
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
