#!/bin/sh
# Installs for the current user: the program under ~/.local/opt, a command and a menu entry.
set -e
here=$(cd "$(dirname "$0")" && pwd)
to="${XDG_DATA_HOME:-$HOME/.local/share}/../opt/AlQaif"
mkdir -p "$to" "$HOME/.local/bin" "${XDG_DATA_HOME:-$HOME/.local/share}/applications"
to=$(cd "$to" && pwd)
rm -rf "$to/_internal"
cp -r "$here/AlQaif/." "$to/"
ln -sf "$to/alqaif-cli" "$HOME/.local/bin/alqaif"
cat > "${XDG_DATA_HOME:-$HOME/.local/share}/applications/alqaif.desktop" <<END
[Desktop Entry]
Type=Application
Name=Al-Qaif
Name[ar]=القائف
Exec="$to/AlQaif"
Icon=$to/icon.png
Categories=Education;Literature;
END
echo "Installed. Start it from the menu, or type: alqaif"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "(~/.local/bin is not on your PATH; add it to use the command)";; esac
