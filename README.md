# MYMSG — Decentralized LAN Messenger

MYMSG is a peer-to-peer messaging application written in Python. It allows devices on the same local network to discover one another, establish connections, exchange messages, and transfer files without relying on a central server.

The project currently provides two interfaces:

- **GUI:** A desktop graphical interface built with PySide6.
- **TUI:** A terminal interface built with Python's `curses` module.

Both interfaces use the same networking backend and local message storage.

## Features

- Automatic peer discovery over a local network using UDP broadcast.
- Connection requests that users can accept or reject.
- Direct messaging between paired peers over TCP.
- Separate conversations for individual peers.
- Persistent message history using SQLite.
- Previously paired peers and conversations remain available after restarting the application.
- Offline peers remain listed, with their online status updated through discovery.
- File sharing between paired peers.
- File transfers are encrypted and streamed in chunks rather than loading entire files into memory.
- Received files are saved to the user's `~/Downloads` directory. Existing filenames are preserved by adding a numbered suffix when necessary.
- GUI and TUI share the same networking components and message database.

## How It Works

MYMSG uses a decentralized architecture. Each running instance acts as both a sender and a receiver. There is no central messaging server, account service, or external message broker.

### Network architecture

The application uses two network ports:

| Port | Protocol | Purpose |
|---|---|---|
| `9900` | UDP | Peer discovery |
| `9999` | TCP | Messages, pairing requests, and file transfers |

Peer discovery uses UDP broadcasts. Clients periodically announce their presence and respond to discovery requests.

When a user requests a connection, the receiving client can accept or reject it. Once paired, the clients can exchange messages and files directly over TCP.

Messages and file transfers use separate protocol prefixes over the same TCP listening port.

### Encryption

The project currently implements its own encryption and authentication mechanism in `crypto.py`, using SHA-256, HMAC, and a generated nonce.

File transfers are encrypted independently in chunks. A SHA-256 digest is also used to verify the integrity of the completed file.

**Security note:** This is an experimental implementation, not a professionally audited cryptographic protocol. It should not be relied upon for sensitive communications.

## File Sharing

File sharing is currently available through the TUI.

1. Select a paired peer in the peer list.
2. Press `F` to open the file picker.
3. Select a file.
4. MYMSG starts the transfer in a background thread.
5. The receiving client decrypts and verifies the file before saving it to `~/Downloads`.

Transfers use the existing TCP message port. Files are sent in chunks, allowing large files to be transferred without reading the entire file into memory.

## Project Structure

| File | Responsibility |
|---|---|
| `GUI_Mode.py` | PySide6 graphical interface |
| `tui_mode.py` | Curses-based terminal interface |
| `fmout.py` | Terminal file picker |
| `discovery.py` | LAN peer discovery |
| `receiver.py` | Accepts incoming connections and dispatches requests |
| `destination.py` | Sends messages and pairing requests |
| `file_transfer.py` | Handles encrypted file transfers |
| `crypto.py` | Encryption and authentication functions |
| `chat_store.py` | Stores conversations and paired peers using SQLite |
| `config.py` | Application name and network configuration |

The networking components are independent of the user interface. This allows different interfaces to reuse the same communication logic.

## Requirements

- Python 3
- PySide6 (GUI only)
- A local network connection shared with other participating devices
- `curses` support (included with most Unix-like Python installations)

On Windows, the TUI may require:

```bash
python3 -m pip install windows-curses
```

Install PySide6 for the GUI:

```bash
python3 -m pip install PySide6
```

No additional third-party packages are required for the networking backend.

## Configuration

Application settings are stored in `config.py`.

The relevant settings include:

- `NAME`: Name advertised to other clients during discovery.
- `DISCOVERY_PORT`: UDP discovery port.
- `MESSAGE_PORT`: TCP communication port.
- `MESSAGE_KEY`: Shared encryption key used by communicating clients.

All participating clients must use the same `MESSAGE_KEY` to communicate.

Generate a 32-byte key with:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Convert the generated hexadecimal value into bytes in `config.py`:

```python
MESSAGE_KEY = bytes.fromhex("YOUR_GENERATED_HEX_KEY")
```

Use the same key on every participating device.

## Running the Application

Run the commands from the project directory.

**Graphical interface:**

```bash
python3 GUI_Mode.py
```

**Terminal interface:**

```bash
python3 tui_mode.py
```

Keep all project Python files in the same directory so the modules can import one another.

## Data Storage

Chat history and paired-peer information are stored locally in an SQLite database.

The database belongs to each individual client. It is not hosted on a server and is not automatically synchronized between devices.

Received files are saved separately in the user's `~/Downloads` directory.

## Limitations

- Clients must be reachable over the same local network for automatic discovery and direct communication.
- Network configuration and firewall rules may prevent discovery or TCP connections.
- The GUI and TUI do not currently expose identical functionality; file sharing is available through the TUI.
- There is no cloud synchronization or centralized account system.
- The encryption implementation is experimental and has not undergone a security audit.

## About

MYMSG is a small project exploring decentralized networking, peer discovery, TCP communication, encryption, file transfer, and multiple user interfaces using Python.