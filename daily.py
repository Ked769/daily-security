"""One CyLab challenge, one PortSwigger lab and one PoC a day.

    python daily.py new       make today's folders from the templates
    python daily.py status    what's done and what's left
    python daily.py post      check the finished ones and push them to GitHub
    python daily.py week      draft a LinkedIn post from the last seven days

Add --date yesterday (or 2027-01-15) to work on another day.
"""

import argparse
import re
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIECES = {"cylab": "CyLab", "portswigger": "PortSwigger", "poc": "PoC"}
BLANK = "FILL ME IN"
MAX_MB = 5

# Things that shouldn't end up in a public repo
FLAG = re.compile(r"\b\w*(?:ctf|flag|cylab|csa)\w*\{([^{}\n]+)\}", re.I)
LAB_URL = re.compile(r"\b(?:exploit-)?[0-9a-f]{24,}\.(?:web-security-academy|exploit-server)\.net", re.I)
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}|\bAKIA[0-9A-Z]{16}\b|\bsk-ant-[\w-]{20,}")


def git(*args, check=True):
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
    )
    if check and result.returncode:
        sys.exit(f"git {args[0]} failed:\n{result.stderr.strip()}")
    return result.stdout


def folder_for(day, piece):
    return ROOT / "entries" / day.isoformat() / piece


def files_in(folder):
    """Everything git would publish from this folder, so ignored files don't count."""
    listed = git("ls-files", "-z", "-co", "--exclude-standard", "--", str(folder))
    paths = [ROOT / name for name in listed.split("\0") if name]
    return [p for p in paths if p.is_file()]


def read(path):
    return path.read_bytes().decode("utf-8", errors="ignore")


def is_finished(folder):
    if not (folder / "README.md").exists():
        return False
    return not any(BLANK in read(path) for path in files_in(folder))


def find_leaks(folder):
    leaks = []
    for path in files_in(folder):
        name = path.relative_to(ROOT).as_posix()
        if path.stat().st_size > MAX_MB * 1024 * 1024:
            leaks.append(f"{name}: bigger than {MAX_MB} MB")
            continue
        for number, line in enumerate(read(path).splitlines(), 1):
            if any("redacted" not in m[1].lower() for m in FLAG.finditer(line)):
                leaks.append(f"{name}:{number}: looks like a real flag, write {{redacted}} instead")
            if LAB_URL.search(line):
                leaks.append(f"{name}:{number}: your own lab address, use YOUR-LAB-ID instead")
            if SECRET.search(line):
                leaks.append(f"{name}:{number}: looks like a private key or token")
    return leaks


def title_of(folder):
    for line in read(folder / "README.md").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return folder.name


def lesson_from(folder):
    text = read(folder / "README.md")
    found = re.search(r"^## What I learned\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return " ".join(found[1].split()) if found else ""


def posted():
    """{day: [pieces]} for everything git already knows about."""
    days = {}
    for name in git("ls-files", "-z", "--", "entries").split("\0"):
        parts = name.split("/")
        if len(parts) == 4 and parts[3] == "README.md" and parts[2] in PIECES:
            if (ROOT / name).exists():
                days.setdefault(date.fromisoformat(parts[1]), []).append(parts[2])
    return days


def full_days():
    return {day for day, pieces in posted().items() if len(pieces) == len(PIECES)}


def current_streak():
    done = full_days()
    day = date.today()
    if day not in done:  # today isn't over yet, so it doesn't break the streak
        day -= timedelta(days=1)
    streak = 0
    while day in done:
        streak += 1
        day -= timedelta(days=1)
    return streak


def update_log():
    """Rewrite the table in the README."""
    days = posted()
    rows = [f"Full days so far: **{len(full_days())}**", ""]
    rows += ["| Day | " + " | ".join(PIECES.values()) + " |", "|---" * (len(PIECES) + 1) + "|"]
    for day in sorted(days, reverse=True):
        cells = []
        for piece in PIECES:
            if piece in days[day]:
                title = re.sub(r"([|\[\]])", r"\\\1", title_of(folder_for(day, piece)))
                cells.append(f"[{title}](entries/{day}/{piece}/)")
            else:
                cells.append("")
        rows.append(f"| {day} | " + " | ".join(cells) + " |")

    readme = ROOT / "README.md"
    before, rest = read(readme).split("<!-- log -->")
    after = rest.split("<!-- /log -->")[1]
    log = "\n".join(rows)
    readme.write_text(
        f"{before}<!-- log -->\n{log}\n<!-- /log -->{after}", encoding="utf-8", newline="\n"
    )


def new(day):
    for piece in PIECES:
        folder = folder_for(day, piece)
        if folder.exists():
            print(f"{PIECES[piece]}: already there, left alone")
            continue
        shutil.copytree(ROOT / "templates" / piece, folder)
        print(f"{PIECES[piece]}: {folder / 'README.md'}")


def status(day):
    already = posted().get(day, [])
    print(day)
    for piece, label in PIECES.items():
        folder = folder_for(day, piece)
        changed = git("status", "--porcelain", "--", str(folder))
        if not folder.exists():
            state = "not started"
        elif not is_finished(folder):
            state = "still has blanks to fill in"
        elif find_leaks(folder):
            state = "finished, but something needs hiding (run post to see what)"
        elif piece in already and not changed:
            state = "committed"
        else:
            state = "finished, ready to post"
        print(f"  {label:<12} {state}")
    if git("remote").strip() and git("log", "--oneline", "@{u}..", check=False).strip():
        print("  Some commits haven't reached GitHub yet, run post again.")
    print(f"  Streak: {current_streak()}")


def post(day):
    ready = []
    leaks = []
    for piece, label in PIECES.items():
        folder = folder_for(day, piece)
        if not is_finished(folder):
            print(f"{label}: not finished, skipping")
            continue
        found = find_leaks(folder)
        leaks += found
        if not found:
            ready.append(piece)

    if leaks:
        print("\nNothing posted. Fix these first:")
        sys.exit("\n".join(f"  {leak}" for leak in leaks))
    if not ready:
        sys.exit("Nothing finished to post yet.")

    paths = [str(folder_for(day, piece)) for piece in ready]
    git("add", "--", *paths)
    update_log()
    paths.append(str(ROOT / "README.md"))
    git("add", "--", *paths)

    # name the paths so nothing else that happens to be staged goes along
    if git("status", "--porcelain", "--", *paths).strip():
        names = ", ".join(PIECES[piece] for piece in ready)
        git("commit", "-m", f"{day}: {names}", "--", *paths)

    if not git("remote").strip():
        print("Committed here. There's no GitHub remote to push to.")
        return
    git("push", "-u", "origin", "HEAD")
    print(f"On GitHub: {', '.join(PIECES[piece] for piece in ready)}. Streak: {current_streak()}")


def week(day):
    """Seven days ending the day before, so a Sunday draft doesn't miss Sunday evening's work."""
    end = day - timedelta(days=1)
    start = end - timedelta(days=6)
    days = posted()
    wanted = [d for d in sorted(days) if start <= d <= end]
    if not wanted:
        sys.exit(f"Nothing posted between {start} and {end}.")

    count = sum(len(days[d]) for d in wanted)
    lines = [f"This week in security practice: {count} writeup{'s' * (count != 1)}.", ""]
    for piece, label in PIECES.items():
        folders = [folder_for(d, piece) for d in wanted if piece in days[d]]
        if folders:
            lines.append(label)
            for folder in folders:
                lesson = lesson_from(folder)
                lines.append(f"- {title_of(folder)}" + (f": {lesson}" if lesson else ""))
            lines.append("")
    remote = git("remote", "get-url", "origin", check=False).strip().removesuffix(".git")
    if remote:
        lines += [f"Writeups: {remote}", ""]
    lines.append("#cybersecurity #infosec #ctf")

    draft = ROOT / "linkedin" / f"{end}.txt"
    if draft.exists():
        sys.exit(f"There's already a draft, delete it to start over: {draft}")
    draft.parent.mkdir(exist_ok=True)
    draft.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Draft saved: {draft}")


def parse_day(text):
    if text in ("today", "yesterday"):
        return date.today() - timedelta(days=text == "yesterday")
    return date.fromisoformat(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    commands = {"new": new, "status": status, "post": post, "week": week}
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("command", choices=commands)
    parser.add_argument("--date", type=parse_day, default="today")
    args = parser.parse_args()
    commands[args.command](args.date)
