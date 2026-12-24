#!/bin/sh
# Installs for the current user: the program under ~/.local/opt, a command and a menu entry.
set -e
here=$(cd "$(dirname "$0")" && pwd)
to="${XDG_DATA_HOME:-$HOME/.local/share}/../opt/ArabicStylometrics"
mkdir -p "$to" "$HOME/.local/bin" "${XDG_DATA_HOME:-$HOME/.local/share}/applications"
to=$(cd "$to" && pwd)
rm -rf "$to/_internal"
cp -r "$here/ArabicStylometrics/." "$to/"
ln -sf "$to/arabic-stylometrics-cli" "$HOME/.local/bin/arabic-stylometrics"
cat > "${XDG_DATA_HOME:-$HOME/.local/share}/applications/arabic-stylometrics.desktop" <<END
[Desktop Entry]
Type=Application
Name=Arabic Stylometrics
Name[ar]=محلّل الأسلوب العربي
Exec="$to/ArabicStylometrics"
Icon=$to/icon.png
Categories=Education;Literature;
END
echo "Installed. Start it from the menu, or type: arabic-stylometrics"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "(~/.local/bin is not on your PATH; add it to use the command)";; esac
