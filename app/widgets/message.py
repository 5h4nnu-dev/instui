from datetime import datetime
from textual.widgets import Static
from textual.containers import Container, Horizontal


class MessageBubble(Static):
    """A single chat bubble with text and timestamp."""

    def __init__(self, text: str, timestamp, is_mine: bool):
        super().__init__()
        self.msg_text = text
        self.timestamp = timestamp
        self.is_mine = is_mine

    def compose(self):
        row_cls = "msg-row msg-row-mine" if self.is_mine else "msg-row msg-row-theirs"
        bubble_cls = "msg-bubble msg-mine" if self.is_mine else "msg-bubble msg-theirs"
        time_str = self._format_time(self.timestamp)
        content = self.msg_text if self.msg_text else "[Media]"

        with Container(classes=row_cls):
            with Container(classes=bubble_cls):
                yield Static(content, classes="msg-content")
                yield Static(time_str, classes="msg-time")

    def _format_time(self, timestamp) -> str:
        if isinstance(timestamp, str):
            try:
                dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                return dt.strftime("%H:%M")
            except Exception:
                return ""
        elif isinstance(timestamp, datetime):
            return timestamp.strftime("%H:%M")
        return ""