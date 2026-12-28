#!/usr/bin/env python3
"""Is it there, was it tried? Searches everything the project wrote down or built.

./ws find <word>...         tools, notes, map, state, rules, reports, briefs and source. All words have to occur.
./ws find --all <word>...   the same without the limit of a few lines each
./ws notes [group]          the notes of a group, or of all, with what each answers
./ws tools                  every tool with one line: this makes notes/TOOLS.md

login-timeout, login_timeout, "login timeout" and logintimeout are one word here. Exit 1 when nothing is found.
Nobody calls a thing missing or untried before this has been run with two different words for it.
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "notes"

# Change these to fit the project.
TOOL_FOLDERS = ("tools", "scripts")  # every script in them is listed as a tool
COMMANDS = {"find": "find.py", "check": "check.py", "pod": "pod.py", "docs": "docs.sh"}  # ./ws <command>: its file in .workspace/
SCRIPTS = (".py", ".sh", ".js", ".mjs", ".ts", ".rb", ".pl")
DOCUMENTS = ("MAP.md", "STATE.md", "AGENTS.md", "BOARD.md")
RECORDS = ("pods/reports/**/*.md", "pods/briefs/*/*.md", "pods/handoffs/*.md")


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def describe(path):
    """The first sentence of the comment or docstring a file starts with."""
    text = read(path)
    lines = []
    if path.suffix == ".py" or re.match(r"#!.*python", text):
        try:
            lines = (ast.get_docstring(ast.parse(text)) or "").splitlines()
        except SyntaxError:
            pass
    lines = lines or comment(text)
    end = next((i for i, l in enumerate(lines) if not l.strip()), len(lines))
    words = " ".join(" ".join(lines[:end]).split())
    first = re.match(r"(.{25,}?[.!?])(?:\s|$)", words)
    said = (first[1] if first else words).rstrip(".:,")
    return said if len(said) <= 180 else said[:177].rsplit(" ", 1)[0] + " ..."


def comment(text):
    lines = []
    for line in text.splitlines():
        found = re.match(r"\s*(?:#(?!!)|//[/!]?|/?\*+(?!/))\s?(.*?)(?:\*/)?\s*$", line)
        if found:
            lines.append(found[1])
        elif lines or (line.strip() and not line.startswith("#!")):
            break
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines


def repositories():
    """The Git repositories to search: this folder and those directly below it."""
    return [p for p in [ROOT, *sorted(c for c in ROOT.iterdir() if c.is_dir())] if (p / ".git").exists()]


def tools():
    """(heading, path, description) of every tool. Tests are left out."""
    for name, file in COMMANDS.items():
        if (ROOT / ".workspace" / file).is_file():
            yield "Commands of the workspace", f"./ws {name}", describe(ROOT / ".workspace" / file)
    for base in dict.fromkeys([ROOT, *repositories()]):
        for folder in TOOL_FOLDERS:
            for p in sorted((base / folder).rglob("*")):
                rel = p.relative_to(ROOT).as_posix()
                if not p.is_file() or p.name == "__init__.py" or re.search(r"(^|/)(node_modules|__pycache__|\.venv|tests?|testdata)/", rel) or re.search(r"(^|/)test_|[._]test\.", rel):
                    continue
                if p.suffix in SCRIPTS or (not p.suffix and read(p)[:2] == "#!"):
                    yield (base / folder).relative_to(ROOT).as_posix() + "/", rel, describe(p)


def tool_list():
    print("# Every tool, one line each\n\nAnswers: which tools exist. Made by `./ws tools > notes/TOOLS.md` "
          "from the first sentence of each file, so change that sentence and not this list.")
    last = None
    for heading, rel, said in tools():
        if heading != last:
            print(f"\n## {heading}\n")
            last = heading
        print(f"- `{rel}`: {said or 'NO DESCRIPTION'}")


def notes(group=None):
    for p in sorted(NOTES.glob(f"{group or '*'}/**/*.md")):
        text = read(p)
        answers = re.search(r"(?m)^Answers: (.+)$", text)
        yield p, text.partition("\n")[0].lstrip("# "), answers[1] if answers else ""


def pattern(word):
    return "[-_ ]?".join(re.escape(part) for part in re.split(r"[-_ ]+", word.lower()) if part) or re.escape(word)


class Search:
    def __init__(self, words, everything):
        self.words = [re.compile(pattern(w), re.I) for w in words]
        self.whole = [re.compile(rf"(?<![a-z0-9]){pattern(w)}(?:e?s)?(?![a-z0-9])", re.I) for w in words]  # `star` also finds `start`, but comes first
        self.few = (lambda n: 10**6) if everything else (lambda n: n)
        self.found = 0

    def hits(self, text):
        return all(w.search(text) for w in self.words)

    def exact(self, text):
        return all(w.search(text) for w in self.whole)

    def clip(self, line, size=190):
        line = " ".join(line.split())
        at = max(0, min((m.start() for m in (w.search(line) for w in (self.whole if self.exact(line) else self.words)) if m), default=0) - 60)
        return ("..." if at else "") + line[at : at + size] + ("..." if at + size < len(line) else "")

    def show(self, heading, entries, few):
        self.found += len(entries)
        if entries:
            print(f"{heading} ({len(entries)})")
            print("\n".join(entries[: self.few(few)]))
            if len(entries) > self.few(few):
                print(f"  ... {len(entries) - self.few(few)} more with --all")
            print()

    def lines(self, path):
        return [(i, l) for i, l in enumerate(read(path).splitlines(), 1) if self.hits(l)]

    def ranked(self, files):
        """Files that hold every word, those that name them at the top first, each with its best line."""
        rows = []
        for p, title, answers in files:
            text = f"{p.stem} {title}\n{read(p)}"
            if not self.hits(text):
                continue
            head = sum(bool(w.search(f"{p.stem} {title}")) * 2 + bool(w.search(answers)) for w in self.words)
            lines = [(i, l) for i, l in self.lines(p) if not l.startswith(("Answers: ", "# "))]
            exact = [(i, l) for i, l in lines if self.exact(l)]
            lines = exact or lines
            best = f"\n      {lines[0][0]}: {self.clip(lines[0][1])}" if lines else ""
            rows.append((-2 * head - min(len(exact), 6) - 4 * bool(exact), -len(lines), f"  {p.relative_to(ROOT)} | {title[:110]}{best}"))
        return [r[2] for r in sorted(rows)]

    def source(self):
        """One line for each source file whose path and text together hold every word, best matches first. Documents are left out: they were searched above."""
        rows = []
        for repo in repositories():
            skip = [f":(exclude){d}" for d in ("notes", "pods/reports", "pods/briefs", "pods/handoffs", *DOCUMENTS)] if repo == ROOT else []
            git = lambda *args: subprocess.run(["git", "-C", str(repo), *args, "--", ".", *skip], capture_output=True, text=True, errors="replace").stdout
            lines = {}  # path: the lines that hold at least one of the words
            for line in git("grep", "-zniIE", "--untracked", *(a for w in self.words for a in ("-e", w.pattern))).split("\n"):
                found = re.match(r"([^\0]+)\0(\d+)[:\0](.*)", line)
                if found:
                    lines.setdefault(found[1], []).append((found[2], found[3]))
            for path in sorted({*lines, *git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")} - {""}):
                here = lines.get(path, [])
                if not all(w.search(path) or any(w.search(text) for _, text in here) for w in self.words) or not (repo / path).is_file():
                    continue
                rel = (repo / path).relative_to(ROOT).as_posix()
                whole = [l for l in here if self.hits(l[1])]
                number, text = (whole or here or [("", "")])[0]
                rows.append((0 if whole else 1 if here else 2, f"  {rel}:{number}: {self.clip(text, 130)}" if here else f"  {rel}"))
        return [row for _, row in sorted(rows, key=lambda r: r[0])]

    def run(self):
        self.show("TOOLS", [f"  {rel}: {said}" for _, rel, said in tools() if self.hits(f"{rel} {said}")], 8)
        self.show("NOTES", self.ranked(notes()), 8)
        for name in DOCUMENTS:
            if (ROOT / name).exists():
                self.show(name, [f"  {i}: {self.clip(l)}" for i, l in self.lines(ROOT / name)], 4)
        records = [p for g in RECORDS for p in ROOT.glob(g)]
        self.show("REPORTS AND BRIEFS", self.ranked([(p, read(p).partition("\n")[0].lstrip("# "), p.parent.name) for p in records]), 5)
        self.show("SOURCE, one line for each file", self.source(), 6)
        if not self.found:
            print("Nothing found. Try another word for it before you call it missing or untried.")
        if not repositories():
            print("Source was not searched: there is no Git repository here.")
        return not self.found


def main(args):
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if args[0] == "--tools":
        return tool_list()
    if args[0] == "--notes":
        group = args[1] if len(args) > 1 else None
        if group and not (NOTES / group).is_dir():
            sys.exit("Groups: " + ", ".join(sorted(p.name for p in NOTES.iterdir() if p.is_dir())))
        for p, title, answers in notes(group):
            print(f"{p.relative_to(ROOT)} | {title}" + (f"\n    {answers}" if answers else ""))
        return None
    everything = args[0] == "--all"
    if everything and len(args) == 1:
        sys.exit(__doc__)
    return Search(args[1:] if everything else args, everything).run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
