# Map

Where things are and where to look. It holds places only: results go in the notes, the state in `STATE.md`. Run `./ws check` after every change: a name in backticks with a slash is a path here and has to exist.

## Where things are

| What | Where |
|---|---|
| FILL IN: each main part of the project | FILL IN: its folder |
| Every tool, one line each | `notes/TOOLS.md` |
| Notes: causes, measurements, decisions, dead ends | `notes/`, groups in `notes/INDEX.md` |
| Hooks: what every new session is told, the check of the state overview | `.claude/hooks/` |
| Who works on what, briefs, reports, work folders | `BOARD.md`, `pods/briefs/`, `pods/reports/`, `pods/work/` |

## Where to look for what

| Question | Look in |
|---|---|
| Was this tried or seen before? Is there a tool for it? | `./ws find <word>`, and once more with another word for it |
| How do I build, run and test? | FILL IN: file or command |
| It crashes or does not start | FILL IN: the log, then the code that starts it |
| It is slow | FILL IN: how to measure, then the note |

## From what you see to the code

A symptom on the left, the first place to look on the right. When the cause was somewhere else than a row led to, the row is wrong: correct it together with the finding.

| You see | Setting or command that changes it | Source | Note |
|---|---|---|---|
| FILL IN: a symptom in the user's words | FILL IN or "none" | FILL IN: folder or file | FILL IN or "none" |

<!-- ./ws check can insist that every folder of a kind is named in this file. ./ws check --help says how. -->
