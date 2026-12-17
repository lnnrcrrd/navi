#!/usr/bin/env bash
# Navi installer (WSL): `navi` command + Windows Start-menu shortcut with the jelly icon.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.local/bin && ln -sf "$here/navi" ~/.local/bin/navi
command -v tmux >/dev/null || { echo "needs tmux: sudo apt install tmux"; exit 1; }
lad="$(cmd.exe /c 'echo %LOCALAPPDATA%' 2>/dev/null | tr -d '\r')"
appdata="$(cmd.exe /c 'echo %APPDATA%' 2>/dev/null | tr -d '\r')"
mkdir -p "$(wslpath "$lad")/navi" && cp "$here/ui/assets/icon.ico" "$(wslpath "$lad")/navi/navi-jelly.ico"
lnk="$appdata\\Microsoft\\Windows\\Start Menu\\Programs\\Navi.lnk"
(cd /mnt/c && powershell.exe -NoProfile -Command "\$s=(New-Object -ComObject WScript.Shell).CreateShortcut('$lnk');
  \$s.TargetPath='C:\\Windows\\System32\\wsl.exe'; \$s.Arguments='-d $WSL_DISTRO_NAME -- $HOME/.local/bin/navi';
  \$s.WindowStyle=7; \$s.IconLocation='$lad\\navi\\navi-jelly.ico,0'; \$s.Description='Navi - Claude Code sessions'; \$s.Save()")
echo "Installed. Open Navi from the Start menu (pin it to the taskbar), or run: navi"

# start Navi's server hidden at Windows login, so the pinned app always works
startup="$(wslpath "$appdata")/Microsoft/Windows/Start Menu/Programs/Startup"
printf 'CreateObject("WScript.Shell").Run "wsl.exe -d %s -- %s --daemon", 0, False\r\n' "$WSL_DISTRO_NAME" "$HOME/.local/bin/navi" > "$startup/navi-server.vbs"
echo "Navi's server will start automatically when you log in to Windows."
