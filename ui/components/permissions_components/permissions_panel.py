from ui.common.PySide6_Qt import *
from config.config_loader import load_config
from utils.shadow import apply_shadow
from utils.svg_icons import svg_icon
from utils.toggle_switch import ToggleSwitch

class PermissionsPanel(QFrame):
    save_requested = Signal(list)
    edit_requested = Signal()
    delete_requested = Signal()

    def __init__(self, parent):
        super().__init__(parent)

        self.setObjectName("permissionsPanel")

        self.checkboxes = {}
        self.permissions = []

        self.create_ui()
        apply_shadow(self)

    def create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()

        self.title = QLabel("Select a role")
        self.title.setObjectName("permissionsPanelTitle")

        subtitle = QLabel("Manage page access and permissions")
        subtitle.setObjectName("permissionsPanelSubtitle")

        content = QVBoxLayout()
        content.setSpacing(2)
        content.addWidget(self.title)
        content.addWidget(subtitle)

        self.edit_button = QPushButton("Edit")
        self.edit_button.setObjectName("editRoleButton")
        self.edit_button.clicked.connect(self.edit_requested.emit)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setObjectName("deleteRoleButton")
        self.delete_button.clicked.connect(self.delete_requested.emit)

        header.addLayout(content)
        header.addStretch()
        header.addWidget(self.edit_button)
        header.addWidget(self.delete_button)

        layout.addLayout(header)

        permissions_container = QFrame()
        permissions_container.setObjectName("permissionsContainer")

        permissions_layout = QVBoxLayout(permissions_container)
        permissions_layout.setContentsMargins(0, 0, 0, 0)
        permissions_layout.setSpacing(6)

        for page in load_config("sidebar.json")["sidebar"]:
            row = QFrame()
            row.setObjectName("permissionRow")
            row.setFixedHeight(40)

            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(12, 0, 12, 0)
            row_layout.setSpacing(10)

            icon = QLabel()
            icon.setFixedSize(18, 18)
            icon.setPixmap(
                svg_icon(page["icon"], "#64748B", 18).pixmap(18, 18)
            )

            label = QLabel(page["text"])
            label.setObjectName("permissionLabel")

            checkbox = ToggleSwitch()
            self.checkboxes[page["name"]] = checkbox

            row_layout.addWidget(icon)
            row_layout.addWidget(label)
            row_layout.addStretch()
            row_layout.addWidget(checkbox)

            permissions_layout.addWidget(row)

        permissions_layout.addStretch()
        layout.addWidget(permissions_container, 1)

        footer = QHBoxLayout()

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setObjectName("cancelPermissionsButton")
        self.cancel_button.clicked.connect(self.reset_permissions)

        self.save_button = QPushButton("Save Changes")
        self.save_button.setObjectName("savePermissionsButton")
        self.save_button.clicked.connect(self.save_permissions)

        footer.addStretch()
        footer.addWidget(self.cancel_button)
        footer.addWidget(self.save_button)

        layout.addLayout(footer)

        self.setEnabled(False)

    def set_role(self, role, permissions, full_access=False):
        self.setEnabled(True)
        self.title.setText(f"Selected Role: {role.capitalize()}")
        self.permissions = permissions.copy()

        for name, checkbox in self.checkboxes.items():
            checkbox.setChecked(full_access or name in permissions)
            checkbox.setEnabled(not full_access and name != "permissions")

        for button in (
            self.edit_button,
            self.delete_button,
            self.cancel_button,
            self.save_button
        ):
            button.setEnabled(not full_access)

    def reset_permissions(self):
        for name, checkbox in self.checkboxes.items():
            checkbox.setChecked(name in self.permissions)

    def save_permissions(self):
        self.save_requested.emit([
            name for name, checkbox in self.checkboxes.items()
            if checkbox.isChecked()
        ])