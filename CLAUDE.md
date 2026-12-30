# Daily security practice

One CyLab challenge, one PortSwigger lab and one proof of concept for a known, patched CVE every day, each with a writeup. This repo is public.

## Commands

```sh
python daily.py new      # today's folders, from templates/
python daily.py status   # what's done and what's left
python daily.py post     # check the finished ones, commit and push
python daily.py week     # rough LinkedIn draft from the last seven days
```

`--date yesterday` or `--date 2027-01-15` works with all of them. For `week`, the seven days end the day before that date.

## Where things are

- `entries/<date>/{cylab,portswigger,poc}/README.md`: the writeups. Screenshots and scripts sit next to them.
- `templates/`: what `new` copies. `FILL ME IN` marks a blank, and `post` skips an entry while any are left.
- `linkedin/`: weekly drafts, not in git.
- `linux/`: setup for Omarchy and the 6 PM reminder.
- The table between the `log` markers in `README.md` is written by `post`. Don't edit it by hand.

## Helping with the daily work

- This is practice, so give hints and explain ideas first. Give a full solution only when I ask for one.
- Writeups are mine. Fix wording and point out gaps, but don't invent steps, output or lessons. If something is missing, ask me.
- PoCs are for public, already patched CVEs, and run only against a vulnerable copy on this machine or a local VM or container. Keep the local address check in `exploit.py`.
- Nothing from a competition that's still running.

## Before anything goes public

- Finished entries here are also published by my personal site (Ked769/Ked769.github.io), which rebuilds from this repo and runs the same leak checks. Once that site is hosted, a push here ends up on it too.

- Flags become `picoCTF{redacted}`, and lab addresses become `YOUR-LAB-ID.web-security-academy.net`.
- No keys, tokens or passwords in any file here. The Anthropic API key stays in the environment, never in this repo.
- Run `post` only when I ask. If it stops on a leak, fix the file; don't loosen the check or commit around it.
- `post` can't read screenshots, so remind me to look them over.

## The weekly LinkedIn post

When I ask for it, run `python daily.py week`, read the writeups it lists, and rewrite the draft file:

- 120 to 200 words, first person, plain everyday words, like a student sharing what they learned
- the two or three most interesting things, not a list of everything
- plain text, the repo link, at most three hashtags, no hype and no emoji
- only what the writeups say, with no flags or working payloads

Show me the text. I post it myself.

## Code style

Write code and comments the way a person would: natural, short and easy to work with. `daily.py` uses only the standard library, so keep it that way. It has to work on both Windows and Linux.
