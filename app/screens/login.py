from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Input, Button, Static, Label, Footer
from textual.containers import Container, Vertical, Horizontal
from textual.binding import Binding
from textual import on

from app.services.instagram import InstagramService


class LoginScreen(Screen):
    """Login screen with clean text-based branding."""

    BINDINGS = [
        Binding("ctrl+p", "switch_password", "Password"),
        Binding("ctrl+e", "switch_session", "Session"),
        Binding("escape", "quit", "Quit"),
    ]

    def __init__(self, instagram_service: InstagramService):
        super().__init__()
        self.service = instagram_service
        self.login_method = "password"

    def compose(self) -> ComposeResult:
        with Container(id="login-screen-wrap"):
            with Vertical(classes="login-card"):
                yield Static("InsTUI", id="brand-title")
                yield Static("Terminal Instagram Client", id="brand-subtitle")
                yield Static("─" * 40, id="divider-line")

                with Horizontal(id="method-toggle"):
                    yield Button("Password", variant="primary", id="btn-password")
                    yield Button("Session ID", variant="default", id="btn-session")

                with Vertical(id="credentials-fields"):
                    yield Label("Username", id="lbl-username")
                    yield Input(placeholder="Enter username", id="username")
                    yield Label("Password", id="lbl-password")
                    yield Input(
                        placeholder="Enter password",
                        password=True,
                        id="password",
                    )

                yield Button("Login →", variant="primary", id="login-btn")
                yield Static("", id="error-msg")
                yield Static("", id="loading-msg")

        yield Footer()

    def on_mount(self) -> None:
        self._update_fields()

    @on(Input.Submitted)
    def on_input_submitted(self, event: Input.Submitted):
        if event.input.id in ("username", "password"):
            self._do_login()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-password":
            self.login_method = "password"
            self._update_fields()
        elif event.button.id == "btn-session":
            self.login_method = "session"
            self._update_fields()
        elif event.button.id == "login-btn":
            self._do_login()

    def action_switch_password(self):
        self.login_method = "password"
        self._update_fields()

    def action_switch_session(self):
        self.login_method = "session"
        self._update_fields()

    def action_quit(self):
        self.app.exit()

    def _update_fields(self):
        is_password = self.login_method == "password"

        btn_pass = self.query_one("#btn-password", Button)
        btn_sess = self.query_one("#btn-session", Button)

        btn_pass.variant = "primary" if is_password else "default"
        btn_sess.variant = "primary" if not is_password else "default"

        self.query_one("#lbl-username", Label).display = is_password
        self.query_one("#username", Input).display = is_password
        self.query_one("#lbl-password", Label).update(
            "Password" if is_password else "Session ID"
        )
        self.query_one("#password", Input).password = is_password
        placeholder = "Enter password" if is_password else "Enter session ID"
        self.query_one("#password", Input).placeholder = placeholder

    def _do_login(self):
        if self.login_method == "password":
            username = self.query_one("#username", Input).value
            password = self.query_one("#password", Input).value
            if not username or not password:
                self._show_error("Please enter username and password")
                return
            self._login(username, password, lambda u, p: self.service.login(u, p))
        else:
            session_id = self.query_one("#password", Input).value
            if not session_id:
                self._show_error("Please enter session ID")
                return
            self._login(
                session_id, None, lambda s, _: self.service.login_with_session(s)
            )

    def _login(self, arg1, arg2, login_func):
        self._show_loading("Logging in...")
        try:
            login_func(arg1, arg2)
            self._hide_error()
            self.app.on_login_success()
        except Exception as e:
            error_msg = str(e)
            if "challenge" in error_msg.lower():
                self._show_error("2FA required — use Session ID instead.")
            else:
                self._show_error(f"Login failed: {error_msg}")
            self._hide_loading()

    def _show_error(self, msg: str):
        error = self.query_one("#error-msg", Static)
        error.update(f"⚠  {msg}")
        error.display = True

    def _hide_error(self):
        self.query_one("#error-msg", Static).display = False

    def _show_loading(self, msg: str):
        loading = self.query_one("#loading-msg", Static)
        loading.update(f"⏳ {msg}")
        loading.display = True
        self.query_one("#login-btn", Button).disabled = True

    def _hide_loading(self):
        self.query_one("#loading-msg", Static).display = False
        self.query_one("#login-btn", Button).disabled = False
