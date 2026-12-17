from PySide6.QtWidgets import QMainWindow

from core.game_client import GameClient

from .central_content import CentralContent
from .menu_bar import MenuBar
from .status_bar import StatusBar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.game_client = GameClient(self)

        self.setWindowTitle("Auto DK2")
        self.setFixedSize(1024, 1024)

        # Menu Bar
        self.setMenuBar(MenuBar())

        # Central Widget
        self.setCentralWidget(CentralContent(self.game_client))
        # Status Bar
        self.setStatusBar(StatusBar())

        self.game_client.start()
