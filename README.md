# Daily security practice

Every day: one CyLab challenge, one PortSwigger Web Security Academy lab, and one proof of concept for a known, patched CVE. Each comes with a writeup.

Flags are redacted, and every exploit runs against a vulnerable copy on my own machine.

<!-- log -->
Nothing posted yet.
<!-- /log -->

## How it works

```sh
python daily.py new      # today's folders, from the templates
python daily.py status   # what's done and what's left
python daily.py post     # check the finished ones and push them
python daily.py week     # draft a LinkedIn post from the last seven days
```

Replace every `FILL ME IN`, delete sections that don't apply, and drop screenshots or scripts in the same folder. `post` skips anything with blanks left, and stops if it spots a flag, a lab address or a key. It can't read screenshots, so look those over yourself.

Finished after midnight? Add `--date yesterday`.

## On Linux

For Omarchy, or anything else based on Arch:

```sh
git clone https://github.com/Ked769/daily-security.git ~/daily-security
bash ~/daily-security/linux/setup.sh
```

It installs what's missing, signs in to GitHub, and sets up a 6 PM desktop reminder. On Sundays the reminder also makes the LinkedIn draft. To turn it off: `systemctl --user disable --now daily-security.timer`.

Switching between computers? Run `git pull` before you start.
