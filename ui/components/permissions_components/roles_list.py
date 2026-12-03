from ui.common.PySide6_Qt import *
from utils.svg_icons import svg_icon

class RolesList(QFrame):
    role_selected = Signal(str)
    add_requested = Signal()

    def __init__(self, parent):
        super().__init__(parent)

        self.setObjectName("rolesList")
        self.setMinimumWidth(280)
        self.setMaximumWidth(300)

        self.create_ui()

    def create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        header = QHBoxLayout()
        header.setSpacing(12)

        title = QLabel("Manage Roles")
        title.setObjectName("rolesListTitle")

        icon = QLabel()
        icon.setPixmap(
            svg_icon("manage_user.svg", "#1687F8", 22).pixmap(22, 22)
        )

        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)
        title_layout.addWidget(icon)
        title_layout.addWidget(title)
        title_layout.addStretch()

        subtitle = QLabel("Manage available user roles")
        subtitle.setObjectName("rolesListSubtitle")

        content = QVBoxLayout()
        content.setSpacing(2)
        content.addLayout(title_layout)
        content.addWidget(subtitle)

        add_button = QPushButton()
        add_button.setObjectName("addRoleButton")
        add_button.setIcon(svg_icon("plus.svg", "#FFFFFF", 18))
        add_button.setIconSize(QSize(18, 18))
        add_button.setFixedSize(30, 30)
        add_button.setCursor(Qt.CursorShape.PointingHandCursor)
        add_button.clicked.connect(self.add_requested.emit)

        header.addLayout(content)
        header.addStretch()
        header.addWidget(add_button)

        divider = QFrame()
        divider.setObjectName("rolesListDivider")
        divider.setFixedHeight(1)

        self.roles = QListWidget()
        self.roles.setObjectName("rolesListWidget")
        self.roles.setSpacing(2)
        self.roles.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.roles.setCursor(Qt.CursorShape.PointingHandCursor)
        self.roles.currentItemChanged.connect(
            lambda current, _: self.role_selected.emit(
                current.data(Qt.ItemDataRole.UserRole)
            ) if current else None
        )

        layout.addLayout(header)
        layout.addWidget(divider)
        layout.addWidget(self.roles)

    def set_roles(self, roles):
        self.roles.clear()

        for role in roles:
            item = QListWidgetItem(role.capitalize())
            item.setData(Qt.ItemDataRole.UserRole, role)
            self.roles.addItem(item)

        if roles:
            self.roles.setCurrentRow(0)