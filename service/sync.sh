#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
DIR=/opt/config/mod_data/spoolman-sync
PY=/root/moonraker-env/bin/python3
URL=http://127.0.0.1:7125/server/spoolman/spool_id
LOG=/tmp/spoolman-sync.log
last=''
ticks=30
while true; do
    response=$(curl -fs --max-time 3 "$URL" 2>/dev/null) || response=''
    response=$(printf '%s' "$response" | tr -d '[:space:]')
    id=${response##*\"spool_id\":}
    case "$id" in
        null*) id=null ;;
        [0-9]*) id=${id%%[!0-9]*} ;;
        *) id='' ;;
    esac
    if [ -z "$id" ]; then
        last=''
    elif [ "$id" != "$last" ] || [ "$ticks" -ge 30 ]; then
        # Bound temporary log size; no persistent flash logging.
        if [ -f "$LOG" ] && [ "$(wc -c < "$LOG")" -gt 16384 ]; then
            : > "$LOG"
        fi
        if "$PY" "$DIR/sync.py" >> "$LOG" 2>&1; then
            last="$id"
            ticks=0
        fi
    fi
    if [ "$ticks" -lt 30 ]; then ticks=$((ticks + 1)); fi
    sleep 10
done
