from PySide6.QtWidgets import QStatusBar


class StatusBar(QStatusBar):
    def __init__(self):
        super().__init__()
        self.showMessage("ver 1.0.0")
