# MYMSG — Decentralized LAN Messenger

MYMSG is a peer-to-peer messaging application written in Python. It allows devices connected to the same local network to discover one another, establish connections, exchange messages, and transfer files without relying on a central messaging server.

The project provides two interfaces:

- **GUI:** A desktop graphical interface built with PySide6.
- **TUI:** A terminal interface built using Python's `curses` module.

Both interfaces use the same networking backend and local message storage.

## Features

- **Automatic peer discovery:** Discovers other MYMSG clients on the local network using UDP broadcast.
- **Connection requests:** Users can request connections and accept or reject incoming requests.
- **Direct messaging:** Exchanges messages between peers over TCP.
- **Multiple conversations:** Maintains separate conversations for individual peers.
- **Persistent storage:** Saves messages and paired-peer information using SQLite.
- **Peer persistence:** Previously paired peers remain listed even when offline.
- **Message history:** Conversations are restored when the application restarts.
- **File sharing:** Transfers files between peers using encrypted, chunked transmission.
- **File integrity verification:** Uses SHA-256 to verify received files.
- **Multiple interfaces:** GUI and TUI share the same communication and storage components.

## How It Works

MYMSG uses a decentralized architecture. Each running instance acts as both a sender and a receiver. There is no central server, account service, or external message broker.

### Network Architecture

The application uses two network ports:

| Port | Protocol | Purpose |
|---|---|---|
| `9900` | UDP | Peer discovery |
| `9999` | TCP | Messaging, pairing and file transfers |

**Peer discovery**

Clients periodically broadcast discovery packets over UDP. Other MYMSG clients respond with their advertised name and the discovery token.

Discovered peers are identified by their IP addresses.

**Connection and messaging**

When a user requests a connection, the receiving client can accept or reject the request. Once accepted, the clients can exchange messages directly over TCP.

Messages are encrypted before transmission and decrypted by the receiving client.

**File transfer**

File transfers use the same TCP listening port as messaging but employ a separate protocol prefix.

Files are transmitted in chunks rather than being loaded entirely into memory. The receiving client decrypts the chunks, calculates the file's SHA-256 digest and compares it against the sender's digest.

Successfully received files are saved to `~/Downloads`. If a filename already exists, a numbered suffix is added.

## Encryption

MYMSG currently implements its own encryption and message authentication mechanism in `crypto.py`.

The implementation uses:

- SHA-256 for key derivation and keystream generation.
- HMAC-SHA256 for message authentication.
- Random nonces for individual encryption operations.
- Constant-time authentication tag comparison.

File transfers are encrypted independently in chunks. A separate SHA-256 digest verifies the integrity of the completed file.

**Security warning:** The current cryptographic implementation is experimental and has not undergone a professional security audit. The repository also contains a hardcoded shared key in `config.py`. This key is not independently generated for each installation.

Consequently, MYMSG should not be used for sensitive communications or considered secure against malicious network participants.

## Project Structure

| File | Responsibility |
|---|---|
| `GUI_Mode.py` | PySide6 graphical interface |
| `tui_mode.py` | Curses-based terminal interface |
| `fmout.py` | Terminal file picker |
| `discovery.py` | LAN peer discovery and online status tracking |
| `receiver.py` | TCP listener and incoming packet handling |
| `destination.py` | Outgoing messages, connection requests and discovery utility |
| `file_transfer.py` | Encrypted file transmission and reception |
| `crypto.py` | Encryption and authentication functions |
| `chat_store.py` | SQLite-based conversation and peer storage |
| `config.py` | Application name, network ports and shared key configuration |

The networking components are independent of the user interface. This allows different interfaces to reuse the same communication logic without duplicating the networking implementation.

## Requirements

- Python 3
- PySide6 (GUI only)
- A local network connection shared with other participating devices
- Python `curses` support (TUI)

Most networking and storage functionality uses Python's standard library.

### Installing Dependencies

For the graphical interface:

```bash
python3 -m pip install PySide6
```

On Windows, the TUI may require:

```bash
python3 -m pip install windows-curses
```

No additional third-party packages are required by the networking backend.

## Configuration

Application configuration is located in `config.py`.

```python
NAME = "USER"

DISCOVERY_PORT = 9900
MESSAGE_PORT = 9999

MESSAGE_KEY = b"random-key-or-smth"
```

The configuration options are:

| Setting | Description |
|---|---|
| `NAME` | Name advertised to other clients during discovery |
| `DISCOVERY_PORT` | UDP port used for peer discovery |
| `MESSAGE_PORT` | TCP port used for communication |
| `MESSAGE_KEY` | Shared key used by the current encryption implementation |

All participating clients must use the same `MESSAGE_KEY` to communicate.

**Important:** The default key is hardcoded in the repository. Changing it requires updating every participating client. This configuration is not a secure key-management system.

## Running the Application

Clone the repository:

```bash
git clone https://github.com/Swarit3/MYMSG.git
cd MYMSG
```

Run the graphical interface:

```bash
python3 GUI_Mode.py
```

Run the terminal interface:

```bash
python3 tui_mode.py
```

Keep all project Python files in the same directory so the modules can import one another.

### File Sharing (TUI)

File sharing is currently available through the terminal interface.

1. Select a paired peer from the peer list.
2. Press `F` to open the file picker.
3. Select the file to send.
4. MYMSG starts the transfer in a background thread.
5. The receiving client decrypts and verifies the file before saving it.

Received files are stored in `~/Downloads`.

## Data Storage

MYMSG uses SQLite for local persistence.

The database contains:

- Known peers and their pairing status.
- Message contents.
- Sender information.
- Message timestamps.

By default, the database is created as `messages.db` in the project directory.

Each installation maintains its own database. Conversations are not synchronized between devices or stored on a central server.

Received files are stored separately in `~/Downloads`.

## Limitations

- Automatic discovery relies on IPv4 UDP broadcast.
- Devices must be reachable over the same local network.
- Firewall rules may prevent discovery or direct TCP communication.
- Peer records are identified by IP address rather than persistent cryptographic identities.
- The GUI and TUI do not currently expose identical functionality.
- File sharing is currently available through the TUI.
- There is no cloud synchronization or centralized account system.
- The encryption implementation is experimental and has not been independently audited.

## About

MYMSG is a project exploring decentralized communication, LAN peer discovery, direct TCP messaging, encryption, file transfer, persistent storage and multiple user interfaces using Python.

**Repository:** https://github.com/Swarit3/MYMSG
