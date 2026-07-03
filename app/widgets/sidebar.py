from textual.widgets import Static, ListView, ListItem


class ConversationItem(ListItem):
    """A single conversation entry in the sidebar."""

    def __init__(self, thread_data: dict):
        super().__init__()
        self.thread_id = thread_data["thread_id"]
        self.username = thread_data["username"]
        self.full_name = thread_data["full_name"]
        self.last_message = thread_data["last_message"]
        self.timestamp = thread_data["timestamp"]

    def compose(self):
        display_name = self.full_name if self.full_name else f"@{self.username}"
        preview = (
            self.last_message[:30] + "…"
            if self.last_message and len(self.last_message) > 30
            else (self.last_message or "No messages")
        )
        yield Static(display_name, classes="conv-name")
        yield Static(preview, classes="conv-preview")


class ConversationList(ListView):
    """Scrollable list of conversations in the sidebar.
    Supports keyboard navigation via Up/Down arrows and Enter to select.
    """

    def __init__(self, id: str | None = None):
        super().__init__(id=id)

    def add_item(self, thread_data: dict):
        self.append(ConversationItem(thread_data))
