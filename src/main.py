from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow

app = QApplication([])
mainWindow = MainWindow()
mainWindow.show()
app.exec()
