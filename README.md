# Vault Explorer

A local web interface for browsing and searching an [Obsidian](https://obsidian.md/) vault — built for Firefox, no extensions required.

![screenshot placeholder](https://i.imgur.com/placeholder.png)

## Features

- **Full-text search** across all markdown files — Smart / Exact / Regex modes
- **Scope bar** to filter by category (Web, Infra, RedTeam, HackTricks, etc.)
- **Tree view** with folder path filter (click a folder → scopes search to it)
- **Markdown preview** with syntax highlighting, tables, code blocks + one-click copy
- **Note color theming** — auto-applies the category color to headings/links/code in the preview; 4 manual presets
- **TOC panel** — auto-generated table of contents for the open note
- **In-file search** (Ctrl+F) with match navigation
- **Command palette** (Ctrl+P) — fuzzy file open
- **Bookmarks & Recent files** — persisted in localStorage, shown on idle screen
- **Edit mode** — inline markdown editor with Ctrl+S save; writes directly to disk (Obsidian picks up changes instantly)
- **Open in new tab** — right-click any result to open it in a separate browser tab
- **Collapsible panels** — hide the tree or results column

## Requirements

- Python 3.x (stdlib only, no pip installs)
- Firefox (or any modern browser)

## Usage

**Windows:**
```
Double-click vault_server.bat
```

**Linux / macOS / WSL:**
```bash
bash vault_server.sh
```

**Manual:**
```bash
python vault_server.py          # default port 7777
python vault_server.py 8888     # custom port
```

Then open `http://localhost:7777` in your browser.

## How it works

`vault_server.py` is a minimal stdlib HTTP server that:
- Serves `vault-explorer.html` at `/`
- Exposes `/api/index` — scans the vault directory and returns all file paths + content as JSON
- Exposes `/api/file?p=<path>` — returns a single file's content
- Exposes `POST /api/save` — writes edited content back to disk

The HTML is a single self-contained file with no external dependencies.

## Setup

Place all 4 files in the **root of your Obsidian vault** and run the server from there. The server auto-detects the vault directory as its own parent folder.

```
YourVault/
├── vault-explorer.html
├── vault_server.py
├── vault_server.sh
├── vault_server.bat
└── ... your notes ...
```

## Folder color mapping

The scope bar and note theme colors are mapped to top-level folders. Edit `SC_COLOR` in `vault-explorer.html` to match your vault structure.
