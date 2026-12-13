from PySide6.QtWidgets import QMenuBar


class MenuBar(QMenuBar):
    def __init__(self):
        super().__init__()
        file_menu = self.addMenu("File")
        file_menu.addAction("Save")
        self.addMenu("Help")
