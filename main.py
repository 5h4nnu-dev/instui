from textual.app import App
from app.screens.login import LoginScreen
from app.screens.chat import ChatScreen
from app.services.instagram import InstagramService


class InstagramTUI(App):
    CSS_PATH = "app/styles.tcss"

    def __init__(self):
        super().__init__()
        self.instagram_service = InstagramService()
        self.is_logged_in = False

    def on_mount(self) -> None:
        self.push_screen(LoginScreen(self.instagram_service))

    def on_login_success(self):
        self.is_logged_in = True
        self.push_screen(ChatScreen(self.instagram_service))

    def on_logout(self):
        self.is_logged_in = False
        self.instagram_service.logout()
        self.switch_screen(LoginScreen(self.instagram_service))


if __name__ == "__main__":
    app = InstagramTUI()
    app.run()