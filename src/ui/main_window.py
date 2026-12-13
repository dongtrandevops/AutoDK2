from PySide6.QtWidgets import QMainWindow

from .central_content import CentralContent
from .menu_bar import MenuBar
from .status_bar import StatusBar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Auto DK2")
        self.setFixedSize(1024, 1024)

        # Menu Bar
        self.setMenuBar(MenuBar())

        # Central Widget
        self.setCentralWidget(CentralContent())

        # Status Bar
        self.setStatusBar(StatusBar())
