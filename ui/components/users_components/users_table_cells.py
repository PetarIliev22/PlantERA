from ui.common.PySide6_Qt import *
from utils.avatar import set_avatar
from utils.svg_icons import svg_icon

def create_user_cell(user):
    container = QWidget()

    avatar = QLabel()
    avatar.setObjectName("usersTableAvatar")
    avatar.setFixedSize(40, 40)
    avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
    set_avatar(avatar, user, user.get("avatar"), QSize(36, 36))

    name = QLabel(f"{user['first_name']} {user['last_name']}".strip())
    name.setObjectName("usersTableName")
    name.setTextFormat(Qt.TextFormat.PlainText)

    layout = QHBoxLayout(container)
    layout.setContentsMargins(10, 0, 10, 0)
    layout.setSpacing(10)
    layout.addWidget(avatar)
    layout.addWidget(name, 1)

    return container

def create_role_cell(user, is_self, role_requested):
    combo = QComboBox()
    combo.setObjectName("usersRoleCombo")

    # TODO: Load available roles from Supabase
    for role in ("administrator", "operator", "user"):
        combo.addItem(role.capitalize(), role)

    combo.setCurrentIndex(combo.findData(user["role"]))
    combo.setEnabled(not is_self)
    
    arrow = QLabel(combo)
    arrow.setPixmap(svg_icon("chevron-down.svg", "#64748B", 14).pixmap(14, 14))
    arrow.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    layout = QHBoxLayout(combo)
    layout.setContentsMargins(0, 0, 12, 0)
    layout.addStretch()
    layout.addWidget(arrow)

    combo.activated.connect(
        lambda index: (
            combo.setCurrentIndex(combo.findData(user["role"])),
            role_requested.emit(user, combo.itemData(index))
        ) if combo.itemData(index) != user["role"] else None
    )
    
    return combo

def create_actions_cell(user, is_self, block_requested, delete_requested):
    container = QWidget()
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(8)
    layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

    blocked = user["is_blocked"]

    actions = (
        (
            "unlock.svg" if blocked else "lock.svg",
            "#16A34A" if blocked else "#D97706",
            "Unblock user" if blocked else "Block user",
            block_requested
        ),
        ("trash.svg", "#DC2626", "Delete user", delete_requested)
    )

    for icon, color, tooltip, signal in actions:
        button = QPushButton()
        button.setObjectName("usersActionButton")
        button.setFixedSize(34, 34)
        button.setIcon(svg_icon(icon, color, 18))
        button.setIconSize(QSize(18, 18))
        button.setToolTip(tooltip)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setEnabled(not is_self)
        button.clicked.connect(lambda checked=False, s=signal: s.emit(user))

        layout.addWidget(button)

    return container
