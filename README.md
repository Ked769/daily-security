# Daily security practice

Every day: one CyLab challenge, one PortSwigger Web Security Academy lab, and one proof of concept for a known, patched CVE. Each comes with a writeup.

Flags are redacted, and every exploit runs against a vulnerable copy on my own machine.

<!-- log -->
Full days so far: **3**

| Day | Done | Activities |
|---|---|---|
| 2027-01-01 | 3/3 | PortSwigger: [portswigger](entries/2027-01-01/portswigger/) · CyLab: [Low Level Binary LEARNING PATH](entries/2027-01-01/cylab/) · ICS research: [REVIEW](entries/2027-01-01/icsres/) |
| 2026-12-31 | 3/3 | PortSwigger: [FILE UPLOAD VULNERABILITIES](entries/2026-12-31/portswigger/) · CyLab: [FORMAT STRING 0](entries/2026-12-31/cylab/) · ICS research: [REVIEW](entries/2026-12-31/icsres/) |
| 2026-12-30 | 3/3 | PortSwigger: [Path Traversal](entries/2026-12-30/portswigger/) · CVE PoC: [PATH TRAVERSAL FLAW IN APACHE 2.4.49](entries/2026-12-30/poc/) · CyLab: [Credential Stuffing](entries/2026-12-30/cylab/) |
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
