import json
from pathlib import Path

from instagrapi import Client


class InstagramService:
    def __init__(self):
        self.client = Client()
        self._configure_client()
        self.session_path = Path.home() / ".instagram-tui" / "session.json"
        self._load_session()

    def _configure_client(self):
        self.client.set_user_agent(
            "Instagram 269.0.0.18.85 Android (28/9; 420dpi; 1080x1920; "
            "samsung; SM-G960F; starlte; samsungexynos9810; en_US; 321743286)"
        )
        self.client.set_device({
            "app_version": "269.0.0.18.85",
            "android_version": 28,
            "android_release": "9.0",
            "manufacturer": "samsung",
            "device": "SM-G960F",
            "model": "starlte",
            "dpi": "420dpi",
            "resolution": "1080x1920",
            "chipset": "exynos9810",
        })
        self.client.set_locale("en_US")
        self.client.set_timezone_offset(-18000)
        self.client.set_country_code(1)
        self.client.delay_range = [1, 3]

    def _apply_settings(self, settings):
        if settings:
            self.client.set_settings(settings)

    def _load_session(self):
        if self.session_path.exists():
            try:
                data = json.loads(self.session_path.read_text())
                self._apply_settings(data)
                return True
            except:
                return False
        return False

    def _save_session(self):
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        self.session_path.write_text(json.dumps(self.client.get_settings()))

    def login(self, username, password):
        self.client.login(username, password)
        self._save_session()
        return True

    def login_with_session(self, session_id):
        self.client.login_by_sessionid(session_id)
        self._save_session()
        return True

    def logout(self):
        try:
            self.client.logout()
        except:
            pass
        if self.session_path.exists():
            self.session_path.unlink()

    def is_logged_in(self):
        try:
            self.client.user_info(self.client.user_id)
            return True
        except:
            return False

    def get_threads(self):
        threads = self.client.direct_threads()
        result = []
        for thread in threads:
            users = thread.users
            if users:
                username = users[0].username
                full_name = users[0].full_name or ""
                profile_pic = users[0].profile_pic_url
            else:
                username = "Unknown"
                full_name = ""
                profile_pic = None

            last_message = thread.messages[0] if thread.messages else None
            last_message_text = ""
            if last_message:
                if hasattr(last_message, 'text') and last_message.text:
                    last_message_text = last_message.text[:50]
                elif hasattr(last_message, 'text'):
                    last_message_text = "[Media]"

            result.append({
                "thread_id": thread.id,
                "username": username,
                "full_name": full_name,
                "profile_pic": profile_pic,
                "last_message": last_message_text,
                "timestamp": thread.last_activity_at
            })
        return result

    def get_messages(self, thread_id, amount=50):
        messages = self.client.direct_messages(thread_id, amount)
        result = []
        for msg in messages:
            result.append({
                "message_id": msg.id,
                "text": msg.text or "",
                "user_id": msg.user_id,
                "timestamp": msg.timestamp,
                "is_mine": msg.user_id == self.client.user_id
            })
        return list(reversed(result))

    def send_message(self, thread_id, text):
        return self.client.direct_send(text, thread_ids=[thread_id])

    def get_user_info(self):
        user = self.client.user_info(self.client.user_id)
        return {
            "username": user.username,
            "full_name": user.full_name,
            "profile_pic": user.profile_pic_url
        }

    def get_current_user_id(self):
        return self.client.user_id