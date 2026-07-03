# Instagram TUI

A terminal-based Instagram messaging application built with Python and Textual.

## Features

- Login with username/password or session ID
- View all DM conversations
- Send and receive messages
- Real-time message polling
- Keyboard navigation

## Installation

```bash
cd instagram-tui
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

### Login Options

1. **Username/Password**: Enter your Instagram username and password
2. **Session ID**: Use a session ID (more reliable, bypasses 2FA)

To get a session ID:
1. Open Instagram in a browser
2. Open Developer Tools (F12)
3. Go to Application > Cookies > instagram.com
4. Copy the `sessionid` value

### Controls

- **Arrow keys**: Navigate conversations
- **Enter**: Select conversation / Send message
- Type message in input field and press Enter or click Send

## Getting Session ID

If login fails due to 2FA, use session ID:

1. Log into Instagram in your browser
2. Open browser DevTools (F12)
3. Go to Application tab > Cookies > instagram.com
4. Copy the `sessionid` cookie value
5. Use that as the password when logging in with "Login with Session ID"

## Tech Stack

- **Textual** - Modern TUI framework
- **instagrapi** - Unofficial Instagram API

## ⚠️ Warning

This uses unofficial Instagram APIs. Use responsibly - automated messaging may violate Instagram's Terms of Service.