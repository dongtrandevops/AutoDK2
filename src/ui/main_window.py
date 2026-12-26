from PySide6.QtWidgets import QMainWindow

from core.game_client import GameClient
from core.game_screen_capturer import GameScreenCapturer
from core.image_processor import ImageProcessor
from core.selection_character_watcher import SelectionCharacterWatcher

from .central_content import CentralContent
from .menu_bar import MenuBar
from .status_bar import StatusBar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.game_client = GameClient(self)
        self.game_screen_capture = GameScreenCapturer()
        self.image_processor = ImageProcessor()
        self.selection_character_watcher = SelectionCharacterWatcher(
            self.image_processor, self.game_screen_capture, self
        )
        self.game_client.client_added.connect(
            lambda m: self.selection_character_watcher.watch(m.hwnd)
        )
        self.game_client.client_removed.connect(
            self.selection_character_watcher.unwatch
        )

        self.setWindowTitle("Auto DK2")
        self.setFixedSize(1024, 1024)

        # Menu Bar
        self.setMenuBar(MenuBar())

        # Central Widget
        self.setCentralWidget(
            CentralContent(self.game_client, self.selection_character_watcher)
        )
        # Status Bar
        self.setStatusBar(StatusBar())

        self.game_client.start()
        self.selection_character_watcher.start()
