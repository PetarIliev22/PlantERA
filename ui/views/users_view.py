import asyncio
from qasync import asyncSlot
from ui.common.PySide6_Qt import *
from ui.dialogs.confirmation_dialog import ConfirmationDialog, UserAction
from ui.components.users_components.users_summary import UsersSummary
from ui.components.users_components.users_table import UsersTable

class UsersView(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dialog = None
        self.load_lock = asyncio.Lock()
        
        self.setObjectName("usersView")
        self.create_ui()
        self.connect_signals()

        asyncio.create_task(self.load_users())

    def create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)

        self.users_summary = UsersSummary()
        self.users_table = UsersTable(self)

        layout.addLayout(self.users_summary)
        layout.addWidget(self.users_table, 1)

    def connect_signals(self):
        self.users_table.block_requested.connect(self.handle_block)
        self.users_table.delete_requested.connect(self.handle_delete)
        self.users_table.role_requested.connect(self.handle_role)

    async def load_users(self):
        from services.supabase.supabase_queries import get_users

        async with self.load_lock:
            try:
                data = await get_users()
                users = data["users"]

                self.users_summary.update_summary(users)
                self.users_table.set_users(users, data["roles"])

            except Exception as error:
                QMessageBox.warning(
                    self, "Users", f"Failed to load users:\n{error}"
                )

    @asyncSlot(dict)
    async def handle_block(self, user):
        from services.supabase.supabase_queries import manage_user

        blocked = not user["is_blocked"]
        action = UserAction.BLOCK if blocked else UserAction.UNBLOCK

        await self.execute_action(
            action, user, manage_user,
            user["id"], user["role"], blocked
        )

    @asyncSlot(dict, str)
    async def handle_role(self, user, role):
        from services.supabase.supabase_queries import manage_user

        if role == user["role"]:
            return

        await self.execute_action(
            UserAction.CHANGE_ROLE, user, manage_user,
            user["id"], role, user["is_blocked"],
            new_role=role
        )
    
    @asyncSlot(dict)
    async def handle_delete(self, user):
        from services.supabase.supabase_queries import delete_user

        await self.execute_action(
            UserAction.DELETE, user, delete_user,user["id"]
        )

    async def execute_action(self, action, user, operation, *args, new_role=None):
        if not self.users_table.isEnabled():
            return

        self.users_table.setEnabled(False)

        try:
            if await self.confirm_action(action, user, new_role):
                await operation(*args)
                await self.load_users()

        except Exception as error:
            QMessageBox.warning(self, action.value, str(error))

        finally:
            self.users_table.setEnabled(True)

    async def confirm_action(self, action, user, new_role=None):
        dialog = self.dialog = ConfirmationDialog(action, user, self, new_role=new_role)
        future = asyncio.get_running_loop().create_future()

        def on_finished(result):
            if not future.done():
                future.set_result(result)

        dialog.finished.connect(on_finished)
        dialog.open()

        try:
            result = await future
            return result == QDialog.DialogCode.Accepted

        finally:
            self.dialog = None
            dialog.hide()
            dialog.deleteLater()
            
    def hideEvent(self, event):
        super().hideEvent(event)

        if self.dialog is not None:
            self.dialog.reject()