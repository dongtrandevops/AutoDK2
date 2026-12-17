from common.common_qt import *
from core.game_client import GameClient
from model.game_client_model import GameClientModel


class AccountList(QWidget):
    def __init__(self, gc: GameClient):
        super().__init__()
        rowContainer = QVBoxLayout(self)

        self.account_list = QListWidget()
        rowContainer.addWidget(self.account_list, 1)
        self._items: dict[int, QListWidgetItem] = {}

        gc.client_added.connect(self._add)
        gc.client_removed.connect(self._remove)

    def _add(self, g):
        item = QListWidgetItem(self._text(g))
        item.setData(Qt.ItemDataRole.UserRole, g)
        self.account_list.addItem(item)
        self._items[g.hwnd] = item

    def _remove(self, hwnd):
        if item := self._items.pop(hwnd, None):
            self.account_list.takeItem(self.account_list.row(item))

    @staticmethod
    def _text(g: GameClientModel):
        return f"HWND: {g.hwnd}, PID: {g.pid}, Title: {g.title}"
