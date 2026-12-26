from common.common_qt import *
from core.game_client import GameClient
from core.game_screen_capturer import GameScreenCapturer
from core.image_processor import ImageProcessor
from core.selection_character_watcher import SelectionCharacterWatcher
from model.game_client_model import GameClientModel

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


class AccountList(QWidget):
    def __init__(self, gc: GameClient, scw: SelectionCharacterWatcher):
        super().__init__()
        rowContainer = QVBoxLayout(self)

        self.account_list = QListWidget()
        rowContainer.addWidget(self.account_list, 1)
        self._items: dict[int, QListWidgetItem] = {}

        gc.client_added.connect(self._add)
        gc.client_removed.connect(self._remove)
        scw.character_detected.connect(self._set_character_name)

    def _set_character_name(self, hwnd: int, name: str):
        item = self._items.get(hwnd)
        if item is None:
            return
        g: GameClientModel = item.data(Qt.ItemDataRole.UserRole)
        g.character_name = name  # cập nhật model
        item.setData(Qt.ItemDataRole.UserRole, g)
        item.setText(self._text(g))

    def _add(self, g: GameClientModel):
        item = QListWidgetItem(self._text(g))
        item.setData(Qt.ItemDataRole.UserRole, g)
        self.account_list.addItem(item)
        self._items[g.hwnd] = item

        gsc = GameScreenCapturer()
        img = gsc.capture_game_client(g.hwnd)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        img.save(ASSETS_DIR / f"{g.hwnd}_{timestamp}.png")

        ip = ImageProcessor()
        croped_img = ip.crop_region(img, CHARACTER_REGION_NAME)
        croped_img.save(
            ASSETS_DIR / "character info" / f"{g.hwnd}_{timestamp}_croped.png"
        )

    def _remove(self, hwnd):
        if item := self._items.pop(hwnd, None):
            self.account_list.takeItem(self.account_list.row(item))

    @staticmethod
    def _text(g: GameClientModel):
        name = g.character_name or "(chưa đọc tên)"
        return f"{name}  |  HWND: {g.hwnd}, PID: {g.pid}"
        # return f"HWND: {g.hwnd}, PID: {g.pid}, Title: {g.title}"
