#!/usr/bin/env bash
# Hook MessageDisplay (lógica em hide_narration.py). Sem python3 sai calado e o texto original aparece.
command -v python3 >/dev/null 2>&1 || exit 0
exec python3 -I -B "$(dirname "$0")/hide_narration.py"
