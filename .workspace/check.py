#!/usr/bin/env python3
"""Do the map, the notes, the links and the tool list still fit the project? Exit 0 if they do, else 1 with one line for each fault.

It fails when
- a path in backticks in MAP.md does not exist, or the map grows past 16 KB
- a folder that MAP.md promises to name is not named: `every: src/*/` in an HTML comment there makes it check each of them
- a link in the documents or notes leads nowhere, its heading included
- a note lies in no group, has no row for its group in notes/INDEX.md, no title, no line "Answers: ...", or a name that exists twice
- notes/TOOLS.md is not what ./ws tools prints, or a tool does not start with a line that says what it does
- the board gives a pod to a worker whose brief ./ws pod refuses
- the start hook fails, or a FILL IN or a file ending in .new is left from the setup

It cannot tell whether what a row says is true. When a row led you wrong, correct it.
Paths that start with / or ~ are outside the project and are not checked.
"""
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "notes"
LIMIT = 16_000  # bytes: every session reads the map
DOCUMENTS = ("AGENTS.md", "STATE.md", "MAP.md", "BOARD.md", "notes/INDEX.md")


def read(path):
    return path.read_text(encoding="utf-8")


def of_setup():
    faults = [f"{d} still has a FILL IN" for d in DOCUMENTS if (ROOT / d).exists() and "FILL IN" in read(ROOT / d)]
    new = [p for d in (".", "pods", "pods/briefs", "pods/reports", "pods/handoffs", "pods/work") for p in (ROOT / d).glob("*.new")]
    new += [p for d in (".claude", ".workspace", "notes") for p in (ROOT / d).rglob("*.new")]
    return faults + [f"{p.relative_to(ROOT)} has to be merged into the file beside it" for p in sorted(new)]


def named(path, text):
    """Is the path itself in the text, or something inside it? src/auth-v2 does not name src/auth."""
    return re.search(rf"(?<![\w./-])(?:\./)?{re.escape(path)}(?![\w-]|\.\w)", text)


def of_map():
    text, faults = read(ROOT / "MAP.md"), []
    shown = re.sub(r"(?s)<!--.*?-->", "", text)
    for token in re.findall(r"`([^`\n]+)`", shown):
        for word in token.split():
            if re.search(r"[<=:]", word) or word[0] in "-/~@$" or "..." in word:
                continue
            if ("/" in word or re.search(r"\.(md|py|sh|js|ts|json|toml|ya?ml)$", word)) and not (any(ROOT.glob(word)) if "*" in word else (ROOT / word).exists() or any(NOTES.glob(f"*/{word}"))):
                faults.append(f"MAP.md: {word} does not exist")
    for rule in re.findall(r"(?m)\bevery: (\S+)", " ".join(re.findall(r"(?s)<!--(.*?)-->", text))):
        found = sorted(p for p in ROOT.glob(rule.rstrip("/")) if p.is_dir() or not rule.endswith("/"))
        faults += [f"MAP.md does not name {p.relative_to(ROOT)}" for p in found if p.name[0] != "." and not named(p.relative_to(ROOT).as_posix(), shown)]
        faults += [] if found else [f"MAP.md: `every: {rule}` matches nothing"]
    if len(text.encode()) > LIMIT:
        faults.append(f"MAP.md has {len(text.encode())} bytes, more than {LIMIT}: it holds places, not results")
    return faults


def headings(path, seen={}):
    """The anchors of a document, made as GitHub makes them."""
    if path not in seen:
        text, seen[path], count = read(path), set(), {}
        for h in re.findall(r"(?m)^#+ (.+)$", text):
            h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"[`*]", "", h.strip().lower()))
            h = re.sub(r"[^\w\- ]", "", h).replace(" ", "-")
            seen[path].add(f"{h}-{count[h]}" if h in count else h)
            count[h] = count.get(h, 0) + 1
        seen[path] |= set(re.findall(r'(?:id|name)="([^"]+)"', text))
    return seen[path]


def of_links():
    faults = []
    for doc in [*sorted(ROOT.glob("*.md")), *sorted(NOTES.rglob("*.md"))]:
        if doc.is_symlink():
            continue
        text = re.sub(r"(?ms)^```.*?^```|`[^`\n]*`(?!\])", "", read(doc))  # links in code are examples
        for link in re.findall(r"\]\(<?([^)>\s]+)>?\)", text):
            path, _, heading = link.partition("#")
            path, heading = unquote(path.partition("?")[0]), unquote(heading)
            if re.match(r"[a-z][\w+.-]*:|/|~", link):
                continue
            to = doc.parent / path if path else doc
            if not to.exists():
                faults.append(f"{doc.relative_to(ROOT)}: the link {link} leads nowhere")
            elif heading and to.suffix == ".md" and heading not in headings(to):
                faults.append(f"{doc.relative_to(ROOT)}: {link} names a heading that is not there")
    return faults


def of_notes():
    faults, names = [], {}
    index = read(NOTES / "INDEX.md")
    groups = {g.name for g in NOTES.iterdir() if g.is_dir() and g.name[0] != "."}
    listed = set(re.findall(r"(?m)^\| \[[^\]]+\]\(([^)/]+)/\)", index))
    faults += [f"notes/{g}/ has no row in notes/INDEX.md" for g in sorted(groups - listed)]
    faults += [f"notes/INDEX.md has a row for {g}/, which does not exist" for g in sorted(listed - groups)]
    faults += [f"{n.relative_to(ROOT)} is in no group" for n in sorted(NOTES.glob("*.md")) if n.name not in ("INDEX.md", "TOOLS.md")]
    for note in sorted(NOTES.glob("*/**/*.md")):
        text = read(note)
        if not text.startswith("# ") or not re.search(r"(?m)^Answers: \S", text):
            faults.append(f'{note.relative_to(ROOT)} needs a title and a line "Answers: ..." that says when to open it')
        if note.name in names:
            faults.append(f"{note.name} exists twice, in {names[note.name]}/ and {note.parent.relative_to(ROOT)}/")
        names[note.name] = note.parent.relative_to(ROOT)
    return faults


def of_tools():
    made = subprocess.run([sys.executable, str(ROOT / ".workspace/find.py"), "--tools"], capture_output=True, text=True, check=True).stdout
    kept = NOTES / "TOOLS.md"
    faults = [f"{b} needs a first line that says what it does" for b in re.findall(r"`([^`]+)`: NO DESCRIPTION", made)]
    if not kept.exists() or read(kept) != made:
        faults.append("notes/TOOLS.md is out of date: ./ws tools > notes/TOOLS.md")
    return faults


def of_board():
    if not (ROOT / "BOARD.md").exists():
        return []
    ran = subprocess.run([sys.executable, str(ROOT / ".workspace/pod.py"), "check"], capture_output=True, text=True)
    return ran.stderr.strip().splitlines() if ran.returncode else []


def of_start():
    ran = subprocess.run([sys.executable, str(ROOT / ".claude/hooks/start.py")], input="{}", capture_output=True, text=True)
    return [f".claude/hooks/start.py: {ran.stderr.strip()[-300:]}"] if ran.returncode else []


def main():
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    faults = of_setup() + of_map() + of_links() + of_notes() + of_tools() + of_board() + of_start()
    print("\n".join(faults) if faults else "PASS map, notes, links and tool list fit the project")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
