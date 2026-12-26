#!/bin/sh
# Installs for the current user: the program under ~/.local/opt, a command and a menu entry.
# Every file is checked before and after it is copied: a library cut short by a full disk or an
# interrupted unpacking crashes the program with «Bus error», which says nothing to the user.
set -e
here=$(cd "$(dirname "$0")" && pwd)
data="${XDG_DATA_HOME:-$HOME/.local/share}"
mkdir -p "$data/../opt" "$HOME/.local/bin" "$data/applications"
opt=$(cd "$data/../opt" && pwd)
to="$opt/AlQaif"
stop() { printf '%s\n' "$@" >&2; exit 1; }
whole() { (cd "$1" && sha256sum --quiet -c "$here/files.sha256" >/dev/null 2>&1); }

if [ "$here/AlQaif" = "$to" ]; then stop "Unpack the archive in another folder and run install.sh from there."; fi
for p in /proc/[0-9]*/exe; do
    case "$(readlink "$p" 2>/dev/null || true)" in
        "$to"/*) stop "القائف يعمل الآن. أغلقه من زر «إغلاق البرنامج»، ثم أعد التثبيت." \
                      "Al-Qaif is running. Close it with «إغلاق البرنامج», then run this again.";;
    esac
done
echo "Checking the files…"
whole "$here/AlQaif" || stop "ملفات البرنامج ناقصة أو تالفة. احذف هذا المجلد، وتأكد من وجود مساحة على القرص، ثم فكّ الملف من جديد (وإن تكرر فنزّله من جديد)." \
    "The program's files are incomplete or damaged. Delete this folder, make sure the disk has room, and unpack the archive again (if it happens again, download it again)."
need=$(du -sk "$here/AlQaif" | cut -f1)
free=$(df -Pk "$opt" | awk 'NR==2 {print $4}')
if [ "$free" -lt $((need + 51200)) ]; then
    stop "لا توجد مساحة كافية: يحتاج التثبيت إلى $((need / 1024 + 50)) ميغابايت في $opt، والمتاح $((free / 1024))." \
         "Not enough room: installing needs $((need / 1024 + 50)) MB in $opt, and $((free / 1024)) are free."
fi
rm -rf "$to.new"
if ! cp -R "$here/AlQaif" "$to.new" || ! whole "$to.new"; then
    rm -rf "$to.new"
    stop "لم تُنسخ الملفات كاملة إلى $opt، فلم يتغير شيء. قد يكون القرص ممتلئًا أو فيه خلل." \
         "The files were not copied whole to $opt, so nothing was changed. The disk may be full or faulty."
fi
rm -rf "$to"                                       # the library is elsewhere and is not touched
mv "$to.new" "$to"
ln -sf "$to/alqaif-cli" "$HOME/.local/bin/alqaif"
cat > "$data/applications/alqaif.desktop" <<END
[Desktop Entry]
Type=Application
Name=Al-Qaif
Name[ar]=القائف
Exec="$to/AlQaif"
Icon=$to/icon.png
Categories=Education;Literature;
END
echo "Installed. Start it from the menu, or type: alqaif"
echo "You can delete the unpacked folder now."
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "(~/.local/bin is not on your PATH; add it to use the command)";; esac
