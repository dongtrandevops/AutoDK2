# from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from common.common_qt import *
from ui.account_detail import AccountDetail
from ui.account_list import AccountList


class CentralContent(QWidget):
    def __init__(self):
        super().__init__()

        rowContainer = QVBoxLayout()
        row1 = QWidget()

        colContainer = QHBoxLayout()

        colContainer.addWidget(AccountList(), 4)
        colContainer.addWidget(AccountDetail(), 6)

        row1.setLayout(colContainer)

        rowContainer.addWidget(row1)

        self.setLayout(rowContainer)
