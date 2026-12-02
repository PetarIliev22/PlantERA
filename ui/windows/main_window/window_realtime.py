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
                import_module,
                "services.supabase.supabase_realtime"
            )

            if self.current_user is not user:
                return

            self.realtime = module.RealtimeService()

            await self.realtime.connect(session.access_token)

            if self.current_user is not user:
                await self.stop_realtime()
                return

            loop = asyncio.get_running_loop()
            realtime = self.realtime

            def on_token_refreshed(access_token):
                loop.call_soon_threadsafe(
                    self.schedule_token_update,
                    realtime,
                    access_token
                )

            set_token_refresh_callback(on_token_refreshed)

            await self.realtime.subscribe(
                name="user_status",
                table="profiles",
                event="UPDATE",
                row_filter=f"id=eq.{user.id}",
                callback=self.on_user_status_changed
            )

        except Exception as error:
            print(f"Realtime connection failed: {error}")
            await self.stop_realtime()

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
            print("[REALTIME] Token update completed")

        except Exception as error:
            print(f"Realtime token update failed: {error}")

    async def stop_realtime(self):
        from services.supabase.supabase_client import set_token_refresh_callback

        set_token_refresh_callback(None)

        realtime = self.realtime
        self.realtime = None

        if realtime is not None:
            try:
                await realtime.disconnect()
            except Exception as error:
                print(f"Realtime disconnect failed: {error}")

    def on_user_status_changed(self, payload):
        if self.current_user is None or self.current_profile is None:
            return

        record = payload.get("data", {}).get("record", {})
        role = record.get("role")

        if record.get("is_blocked") is True:
            asyncio.create_task(self.handle_blocked_user())
        elif role and role != self.current_profile["role"]:
            self.current_profile["role"] = role
            self.show_main_ui()