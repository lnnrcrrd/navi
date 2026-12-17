# Navi

<img src="navi/ui/assets/mascot.png" width="120" align="right" alt="Navi mascot: a one-eyed pink jelly">

*Hey, listen!* A tiny one-eyed jelly that keeps all your [Claude Code](https://claude.com/claude-code) sessions in one window.

Navi is a light desktop app (WSL + Windows) for finding, resuming and running Claude Code sessions. Sessions run **inside the app**, in tabs or a grid, and keep running when you close the window.

![Navi: sidebar of workspaces and repos next to a 2x2 grid of Claude Code sessions](navi/docs/grid.png)

<sub>Screenshots use made-up sessions (`python3 navi/tools/demo.py`).</sub>

## Features

- **Every session, organized, no config.** Reads `~/.claude/projects` and groups sessions into **Workspaces** (`~/workspaces/*`), **Repos** (by git root, worktrees included) and **Folders**, plus **Pinned** and **Archive**.
- **Sessions run in the app.** Each one is a real terminal (xterm.js) backed by a hidden tmux session, so closing the window doesn't stop it; reopening reattaches. Tabs, or **Alt+G** for a 2×2 grid.
- **Double-click to resume**, ▶ to open, ★ pin, ✎ rename, ⌫ archive. Transcripts are never touched.
- **Know when a session needs you.** A finished session gets a DONE badge, a soft chime (🔔 mutes) and a desktop notification.
- **Start anywhere.** New session (**Alt+N**) opens a folder browser starting at `~/code`, with breadcrumbs, search, Tab to descend, and a Windows folder picker.
- **Automatic git worktrees.** Starting a second session in a repo that's already open gives it its own worktree (`claude -w`), so parallel work never collides. Also works for workspace sessions focused on one repo.
- **Links open in Chrome**, including pages Claude opens itself (logins, docs).
- **Installs as an app** (Chrome or Edge) with its own taskbar icon; starts with Windows so the pinned icon always works.

| Start screen | New session |
|---|---|
| ![Start screen with workspace cards and recent sessions](navi/docs/home.png) | ![New session dialog with folder browser and worktree options](navi/docs/new.png) |

## Install

Requirements: WSL2, Python 3.8+ (stdlib only), tmux ≥ 3.2, `claude` on your `PATH`, Chrome or Edge on Windows.

```bash
git clone https://github.com/lnnrcrrd/navi.git
cd navi/navi && ./install.sh   # `navi` command, Start-menu shortcut, start at Windows login
navi                           # opens the app
```

Then click **⤓** in Navi's sidebar to install it as an app and pin it to the taskbar.

```bash
navi --stop    # stop the background server (sessions keep running in tmux)
```

## Keys

| Key | Action |
|---|---|
| Alt+N | New session |
| Alt+K | Search sessions |
| Alt+B | Toggle sidebar |
| Alt+G | Single / grid view |
| Alt+1…9, Ctrl+Tab, Alt+[ ] | Switch session |
| Alt+W | End session (resumable later) |
| Ctrl+C / Ctrl+V | Copy selection / paste |

## Workspaces

A workspace is any folder under `~/workspaces/`. Titles and descriptions come from an optional `~/engineering-brain/_meta/domains.json`:

```json
{"domains": {"payments": {"title": "Payments", "specialty": "Checkout and billing.", "repos": ["~/code/checkout-api"]}}}
```

Picking a workspace in New session shows a **Repo** dropdown: the session starts in the workspace (so its notes and memory apply) but works in its own worktree of that repo.

## Built with

No frameworks, no build step, no npm/pip installs.

| Layer | Tools |
|---|---|
| Server | Python 3 standard library only: `http.server` (HTTP), a hand-written WebSocket (RFC 6455), `pty` |
| Sessions | [tmux](https://github.com/tmux/tmux) (hidden server, one session per terminal) and the [Claude Code](https://claude.com/claude-code) CLI |
| Terminal in the app | [xterm.js](https://xtermjs.org) 5.5 with the fit and web-links addons (vendored) |
| UI | One HTML file: plain JavaScript and CSS, Web Audio (chime), Notifications API |
| App shell | Chrome or Edge as an installed web app (PWA: web manifest + service worker) |
| Git | `git worktree` / `claude -w` for parallel sessions in one repo |
| Windows glue | WSL interop: `wslpath`, PowerShell (folder picker, shortcuts), a Startup `.vbs` script |

## How it stays light

- One Python stdlib process on `127.0.0.1:7377` (~20 MB); one HTML file plus vendored xterm.js (MIT).
- Terminals are tmux sessions on their own socket (`tmux -L ccm2`), bridged over a WebSocket; your normal tmux is untouched.
- Session index cached by file mtime in `~/.cache/navi/`; pins, aliases and archive in `~/.config/navi/meta.json`.
- New sessions start in ~0.1 s: your login shell's environment is captured once and reused.

## Classic ccm

The original terminal-only version (tmux + curses picker) still lives in [`bin/ccm`](bin/ccm). See [docs/ccm.md](docs/ccm.md).

## Third-party

xterm.js and its addons are vendored under the MIT license ([navi/ui/vendor/LICENSE-xterm](navi/ui/vendor/LICENSE-xterm)).
