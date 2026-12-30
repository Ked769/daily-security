#!/usr/bin/env bash
# Shows what's left today. On Sundays it also makes the LinkedIn draft.
# The timer from setup.sh runs this at 6 PM.
cd "$(dirname "$0")/.." || exit 1

notify() {
    # right after login the notification service may not be up yet
    for _ in {1..12}; do
        notify-send --app-name="Daily security" "$1" "$2" && return
        sleep 5
    done
    return 1
}

notify "Security practice" "$(/usr/bin/python3 daily.py status 2>&1)"

if [[ $(date +%u) == 7 ]]; then
    notify "LinkedIn draft" "$(/usr/bin/python3 daily.py week 2>&1)"
fi
