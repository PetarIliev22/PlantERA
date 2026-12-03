import asyncio
from importlib import import_module

class WindowRealtime:
    async def start_realtime(self):
        from services.supabase.supabase_auth import get_active_session
        from services.supabase.supabase_client import set_token_refresh_callback

        user = self.current_user

        if user is None or self.realtime is not None:
            return

        try:
            session = await get_active_session()

            if session is None or self.current_user is not user:
                return

            module = await asyncio.to_thread(
                import_module, "services.supabase.supabase_realtime"
            )

            if self.current_user is not user:
                return

            realtime = self.realtime = module.RealtimeService()
            await realtime.connect(session.access_token)

            if self.current_user is not user:
                await self.stop_realtime()
                return

            loop = asyncio.get_running_loop()

            set_token_refresh_callback(
                lambda token: loop.call_soon_threadsafe(
                    self.schedule_token_update, realtime, token
                )
            )

            await realtime.subscribe(
                name="user_changes",
                subscriptions=(
                    ("profiles", "UPDATE", f"id=eq.{user.id}"),
                    ("roles", "*", None)
                ),
                callback=self.on_realtime_changed
            )

        except Exception as error:
            print(f"Realtime connection failed: {error}")
            await self.stop_realtime()

    async def stop_realtime(self):
        from services.supabase.supabase_client import set_token_refresh_callback

        set_token_refresh_callback(None)

        realtime, self.realtime = self.realtime, None

        if realtime is None:
            return

        try:
            await realtime.disconnect()
        except Exception as error:
            print(f"Realtime disconnect failed: {error}")

    def schedule_token_update(self, realtime, access_token):
        if self.realtime is realtime:
            asyncio.create_task(
                self.update_realtime_token(realtime, access_token)
            )

    async def update_realtime_token(self, realtime, access_token):
        if self.realtime is not realtime:
            return

        try:
            await realtime.update_token(access_token)
        except Exception as error:
            print(f"Realtime token update failed: {error}")

    def on_user_status_changed(self, payload):
        if not self.current_user or not self.current_profile:
            return

        record = payload["data"]["record"]
        role = record.get("role")

        if record.get("is_blocked") is True:
            asyncio.create_task(self.handle_blocked_user())
            
        elif role and role != self.current_profile["role"]:
            self.current_profile["role"] = role
            self.page_manager.set_role(role)
            self.sidebar.set_role(role)
            self.sidebar.profile.role.setText(role.upper())
            
            home = self.page_manager.pages.get("home")

            if home is not None:
                home.banner.role.setText(role.capitalize())

    def on_roles_changed(self):
        if self.page_manager is None:
            return

        from ui.views.users_view import UsersView

        for page in self.page_manager.pages.values():
            if isinstance(page, UsersView):
                asyncio.create_task(page.load_users())
                break
    
    def on_realtime_changed(self, payload):
        handlers = {
            "profiles": self.on_user_status_changed,
            "roles": self.on_roles_changed
        }

        table = payload["data"]["table"]
        handler = handlers.get(table)

        if handler:
            handler(payload)
            