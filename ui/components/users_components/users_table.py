from ui.common.PySide6_Qt import *
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from ui.components.users_components.users_table_cells import create_user_cell, create_role_cell, create_actions_cell
from utils.shadow import apply_shadow
from utils.svg_icons import svg_icon

class UsersTable(QFrame):
    block_requested = Signal(dict)
    delete_requested = Signal(dict)
    role_requested = Signal(dict, str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("usersTableCard")
        self.create_ui()
        apply_shadow(self)

    def create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addLayout(self.create_header())
        layout.addWidget(self.create_table(), 1)

    def create_header(self):
        layout = QHBoxLayout()
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        icon = QLabel()
        icon.setFixedSize(24, 24)
        icon.setPixmap(svg_icon("user.svg", "#1687F8", 24).pixmap(24, 24))

        title = QLabel("All Users")
        title.setObjectName("usersTableTitle")

        layout.addWidget(icon, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(title, 0, Qt.AlignmentFlag.AlignVCenter)

        return layout

    def create_table(self):
        self.table = QTableWidget(0, 5)
        self.table.setObjectName("usersTable")
        self.table.setHorizontalHeaderLabels(["User", "Email", "Role", "Status", "Actions"])

        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        vertical = self.table.verticalHeader()
        vertical.hide()
        vertical.setDefaultSectionSize(64)

        header = self.table.horizontalHeader()
        header.setFixedHeight(45)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)

        for column, width in ((2, 160), (3, 120), (4, 120)):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)

        for column in (0, 1):
            self.table.horizontalHeaderItem(column).setTextAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )

        return self.table

    def set_users(self, users, roles):
        self.table.setRowCount(len(users))
        current_user_id = str(self.window().current_user.id)

        for row, user in enumerate(users):
            blocked = user["is_blocked"]
            is_self = current_user_id == str(user["id"])

            status = QTableWidgetItem("Blocked" if blocked else "Active")
            status.setForeground(QColor("#DC2626" if blocked else "#16A34A"))
            status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self.table.setCellWidget(row, 0, create_user_cell(user))
            self.table.setItem(row, 1, QTableWidgetItem(user["email"]))
            self.table.setCellWidget(row, 2, create_role_cell(user, roles, is_self, self.role_requested))
            self.table.setItem(row, 3, status)
            self.table.setCellWidget(row, 4, create_actions_cell(user, is_self, self.block_requested, self.delete_requested))