#!/bin/bash
# iTerm2 yan paneli: Claude Code'un durumuna göre 3D Grogu GIF'ini gösterir.
# Durumu claude-code-mascot-statusline hook'larının yazdığı dosyadan okur (en yeni oturum).
GIF="$HOME/Desktop/maskot/iterm/gif"
STATE="$HOME/.claude/plugins/claude-code-mascot-statusline/state"
last=""; cols=0; rows=0
printf '\033[?25l'                       # imleci gizle
trap 'printf "\033[?25h"; exit' INT TERM
show() {
  local f="$GIF/$1.gif"; [ -f "$f" ] || f="$GIF/idle.gif"
  printf '\033[2J\033[H'
  # dikeyde ortala: GIF kare, hücre ~1:2 → yükseklik ≈ genişlik/2 satır
  local h=$(( cols / 2 )); [ $h -gt $rows ] && h=$rows
  local pad=$(( (rows - h) / 2 )); [ $pad -gt 0 ] && printf '\n%.0s' $(seq $pad)
  printf '\033]1337;File=inline=1;width=100%%;preserveAspectRatio=1:%s\a' "$(base64 < "$f" | tr -d '\n')"
}
while true; do
  st=$(ls -t "$STATE"/*.json 2>/dev/null | head -1)
  cur=idle
  if [ -n "$st" ]; then
    cur=$(sed -n 's/.*"currentState" *: *"\([a-z_]*\)".*/\1/p' "$st" | head -1)
  fi
  case "$cur" in
    thinking) g=thinking ;;
    tool_running|subagent_running) g=tool ;;
    tool_success|done|auth_success) g=success ;;
    tool_failure) g=failure ;;
    question|permission) g=question ;;
    *) g=idle ;;
  esac
  c=$(tput cols); r=$(tput lines)
  if [ "$g" != "$last" ] || [ "$c" != "$cols" ] || [ "$r" != "$rows" ]; then
    cols=$c; rows=$r; show "$g"; last=$g
  fi
  sleep 0.5
done
