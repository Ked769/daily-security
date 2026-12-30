#!/usr/bin/env bash
# Gets this repo going on Omarchy (or any Arch). Safe to run again.
#
#   bash linux/setup.sh
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

# only install what's missing
missing=()
for package in git github-cli python libnotify; do
    pacman -Q "$package" &>/dev/null || missing+=("$package")
done
if ((${#missing[@]})); then
    echo "Installing: ${missing[*]}"
    sudo pacman -S --needed "${missing[@]}"
fi

gh auth status &>/dev/null || gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git

# commit with GitHub's no-reply address, in this repo only
git -C "$repo" config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
if ! git -C "$repo" config user.name >/dev/null; then
    git -C "$repo" config user.name "$(gh api user --jq .login)"
fi

# 6 PM reminder. If the laptop was off at 6, it shows up at the next login.
mkdir -p "$units"
cat > "$units/daily-security.service" <<EOF
[Unit]
Description=Daily security practice reminder

[Service]
Type=oneshot
ExecStart=/usr/bin/env bash "$repo/linux/remind.sh"
EOF
cat > "$units/daily-security.timer" <<EOF
[Unit]
Description=Daily security practice reminder at 6 PM

[Timer]
OnCalendar=*-*-* 18:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now daily-security.timer

# send one now, so you can see that it works
systemctl --user start daily-security.service

echo
echo "All set. You should have just seen a notification."
echo "Start with: cd \"$repo\" && python daily.py new"
