from common.common_qt import *
from core.game_client import GameClient


class AccountList(QWidget):
    def __init__(self):
        super().__init__()
        rowContainer = QVBoxLayout(self)

        account_list = QListWidget()

        gc = GameClient()
        game_clients = gc.scan_game_clients()
        for g in game_clients:
            text = f"HWND: {g.hwnd}, PID: {g.pid}, Title: {g.title}"

            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, g)
            account_list.addItem(item)
        rowContainer.addWidget(account_list, 1)
