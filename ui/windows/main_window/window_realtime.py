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

    async def on_user_status_changed(self, payload):
        from services.supabase.supabase_queries import get_role_permissions

        if not self.current_user or not self.current_profile:
            return

        record = payload["data"]["record"]
        role = record.get("role")

        if record.get("is_blocked"):
            await self.handle_blocked_user()
            return

        if not role or role == self.current_profile["role"]:
            return

        profile = self.current_profile
        data = await get_role_permissions(role)

        if self.current_profile is not profile:
            return

        profile.update(data, role=role)

        self.page_manager.set_role(**data)
        self.sidebar.set_permissions(**data)
        self.sidebar.profile.role.setText(role.upper())

        home = self.page_manager.pages.get("home")

        if home is not None:
            home.banner.role.setText(role.capitalize())

    async def on_roles_changed(self, payload):
        if self.page_manager is None or not self.current_profile:
            return

        record = payload["data"].get("record") or {}

        if record.get("name") == self.current_profile["role"]:
            data = {key: record[key] for key in ("permissions", "full_access")}

            self.current_profile.update(data)
            self.page_manager.set_role(**data)
            self.sidebar.set_permissions(**data)

        page = self.page_manager.pages.get("users")

        if page is not None and page.isEnabled():
            await page.load_users()
            
    def on_realtime_changed(self, payload):
        handlers = {
            "profiles": self.on_user_status_changed,
            "roles": self.on_roles_changed
        }

        handler = handlers.get(payload["data"]["table"])

        if handler:
            asyncio.create_task(handler(payload))
   