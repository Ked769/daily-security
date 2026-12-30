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
