import asyncio
from ui.common.PySide6_Qt import *
from ui.components.permissions_components.roles_list import RolesList
from ui.components.permissions_components.permissions_panel import PermissionsPanel
from utils.shadow import apply_shadow

class PermissionsView(QFrame):
    def __init__(self, parent):
        super().__init__(parent)

        self.setObjectName("permissionsView")
        self.roles = {}

        self.create_ui()
        apply_shadow(self)

        asyncio.create_task(self.load_roles())

    def create_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        self.roles_list = RolesList(self)
        self.permissions_panel = PermissionsPanel(self)

        self.roles_list.role_selected.connect(self.select_role)

        layout.addWidget(self.roles_list, 1)
        layout.addWidget(self.permissions_panel, 2)

    async def load_roles(self):
        from services.supabase.supabase_queries import get_role_permissions

        try:
            roles = await get_role_permissions()

            self.roles = {
                role["name"]: {
                    "permissions": role["permissions"],
                    "full_access": role["full_access"]
                }
                for role in roles
            }

            self.permissions_panel.setEnabled(False)
            self.roles_list.set_roles(list(self.roles))

        except Exception as error:
            QMessageBox.warning(self, "Error", str(error))

    def select_role(self, role):
        if role in self.roles:
            self.permissions_panel.set_role(role, **self.roles[role])