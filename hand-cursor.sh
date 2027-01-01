#!/bin/sh
# The pointing hand over buttons: off by default (the arrow, as desktop apps usually do; links keep their hand).
#   ./hand-cursor.sh on|off      Run it again after reinstalling the theme. Apps that are open change when reopened.
case "$1" in
  on)  shape=PointingHandCursor; touch "$HOME/.config/turbodesktop-hand" ;;   # the widget style looks for this file
  off) shape=ArrowCursor; rm -f "$HOME/.config/turbodesktop-hand" ;;
  *)   echo "usage: $0 on|off"; exit 1 ;;
esac
# only the lines marked turbo-hand, in the installed QML controls and widgets
grep -rl 'turbo-hand' "$HOME/.local/lib/turbo-qml" "$HOME"/.local/share/plasma/plasmoids/turbo.* 2>/dev/null |
  xargs -r sed -i "s#Qt\.[A-Za-z]*Cursor /\*turbo-hand\*/#Qt.$shape /*turbo-hand*/#g"
systemctl --user restart plasma-plasmashell.service
