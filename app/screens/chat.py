import asyncio
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Static, Input, Button, ListView, Footer
from textual.containers import Container, Vertical, Horizontal
from textual.binding import Binding
from textual import on

from app.widgets.sidebar import ConversationList, ConversationItem
from app.widgets.message import MessageBubble


class ChatScreen(Screen):
    """Main chat screen with sidebar navigation and message area."""

    BINDINGS = [
        Binding("ctrl+n", "focus_sidebar", "Sidebar"),
        Binding("ctrl+r", "refresh", "Refresh"),
        Binding("ctrl+q", "logout", "Logout"),
        Binding("escape", "focus_input", "Input"),
    ]

    def __init__(self, instagram_service):
        super().__init__()
        self.service = instagram_service
        self.threads = []
        self.current_thread = None
        self.current_messages = []
        self.poll_task = None

    def compose(self) -> ComposeResult:
        with Container(id="chat-container"):
            with Vertical(id="sidebar"):
                with Container(id="sidebar-header"):
                    yield Static("✉  Conversations", id="sidebar-title")
                yield ConversationList(id="conversation-list")

            with Vertical(id="chat-area"):
                with Horizontal(id="chat-header"):
                    yield Static("Select a conversation", id="chat-user-name")
                    yield Button("Logout", variant="error", id="logout-btn")

                yield Vertical(id="messages-container")

                with Horizontal(id="message-input-area"):
                    yield Input(
                        placeholder="Type a message...", id="message-input"
                    )
                    yield Button("Send →", variant="primary", id="send-btn")

        yield Footer()

    def on_mount(self) -> None:
        if not self.service.is_logged_in():
            self.app.on_logout()
            return
        self._load_conversations()
        self.poll_task = asyncio.create_task(self._poll_messages())

    def _load_conversations(self):
        try:
            self.threads = self.service.get_threads()
            list_widget = self.query_one("#conversation-list", ConversationList)
            list_widget.clear()
            for thread in self.threads:
                list_widget.add_item(thread)
            list_widget.focus()
        except Exception as e:
            if "login" in str(e).lower() or "challenge" in str(e).lower():
                self.app.on_logout()
            else:
                self.notify(f"Error loading conversations: {e}", severity="error")

    @on(ListView.Selected)
    def on_conversation_selected(self, event: ListView.Selected):
        item = event.item
        if not isinstance(item, ConversationItem):
            return

        thread_id = item.thread_id
        self.current_thread = thread_id

        for conv_item in self.query(ConversationItem):
            conv_item.remove_class("-active")
            if conv_item is item:
                conv_item.add_class("-active")

        self._load_messages(thread_id)
        self.query_one("#message-input", Input).focus()

    def _load_messages(self, thread_id):
        try:
            self.current_messages = self.service.get_messages(thread_id)
            self._render_messages()

            for thread in self.threads:
                if thread["thread_id"] == thread_id:
                    self.query_one("#chat-user-name", Static).update(
                        f"@{thread['username']}"
                    )
                    break
        except Exception as e:
            self.notify(f"Error loading messages: {e}", severity="error")

    def _render_messages(self):
        container = self.query_one("#messages-container", Vertical)
        container.remove_children()

        if not self.current_messages:
            container.mount(
                Static(
                    "No messages yet — start the conversation!",
                    classes="empty-chat",
                )
            )
            return

        for msg in self.current_messages:
            bubble = MessageBubble(
                msg["text"], msg["timestamp"], msg["is_mine"]
            )
            container.mount(bubble)

        container.scroll_end(animate=False)

    @on(Input.Submitted)
    def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "message-input":
            self._send_message()

    @on(Button.Pressed)
    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "send-btn":
            self._send_message()
        elif event.button.id == "logout-btn":
            self.app.on_logout()

    def _send_message(self):
        if not self.current_thread:
            self.notify("Select a conversation first", severity="warning")
            return

        input_widget = self.query_one("#message-input", Input)
        text = input_widget.value.strip()

        if not text:
            return

        try:
            self.service.send_message(self.current_thread, text)
            input_widget.value = ""
            self._load_messages(self.current_thread)
        except Exception as e:
            self.notify(f"Error sending: {e}", severity="error")

    def action_focus_sidebar(self):
        self.query_one("#conversation-list", ConversationList).focus()

    def action_focus_input(self):
        self.query_one("#message-input", Input).focus()

    def action_refresh(self):
        self._load_conversations()

    def action_logout(self):
        self.app.on_logout()

    async def _poll_messages(self):
        while True:
            await asyncio.sleep(5)
            if not self.is_mounted:
                return
            if self.current_thread:
                try:
                    new_messages = self.service.get_messages(
                        self.current_thread
                    )
                    if new_messages != self.current_messages:
                        self.current_messages = new_messages
                        self._render_messages()
                except Exception as e:
                    if "login" in str(e).lower() or "challenge" in str(
                        e
                    ).lower():
                        self.app.on_logout()
                        return

    def on_unmount(self) -> None:
        if self.poll_task:
            self.poll_task.cancel()
