# Agent workspace

A documentation structure for projects that coding agents work on for weeks. Every fact has one place, every session starts from the same three short files, everything else is found by searching, and a script fails when the documents no longer fit the code.

Plain Markdown, one command, `./ws`, made of small Python scripts, and two hooks. No service, no database, nothing to install beyond Python 3.9 and Git. The hooks are wired for Claude Code. Codex and other agents that read `AGENTS.md` follow the same rules without them.

## The problem it solves

Agents write a lot down. After a few weeks the same fact stands in four files, two of them disagree, the finished list of tools is missing most of the tools, and a new session either reads far too much or tries again what failed last Tuesday. More documentation makes this worse. What helps is deciding where a fact goes, and checking it.

## The files

| File | Holds | Read |
|---|---|---|
| `AGENTS.md` | rules | by every session, loads by itself |
| `STATE.md` | goal, approach, waiting ideas with what starts each, current conclusions, what is closed | by every session, at the start and after compaction |
| `MAP.md` | where things are, and from "what you see" to the code | the same |
| `notes/<group>/<topic>.md` | evidence, causes, measurements, dead ends | only when a question leads there |
| `BOARD.md` | the board: who works on what, what is off limits | by workers, through `./ws pod` |
| `pods/briefs/`, `pods/reports/`, `pods/handoffs/` | each task, its result and each change of coordinator, for good | when a search leads there |

| Command | Does |
|---|---|
| `./ws find <word>` | searches tools, notes, map, reports and source at once. The rule: nobody says "missing" or "untried" before two searches |
| `./ws check` | fails on dead paths and links, tools without a description, notes that do not say what they answer, a board that contradicts itself |
| `./ws notes <group>`, `./ws tools` | lists the notes of a group with what each answers, or every tool |
| `./ws pod <n> <name>` | prints exactly what one worker needs, and refuses a brief that names no notes and no tools |

| Hook | Does |
|---|---|
| `start.py` | tells every new or compacted session what to read and which groups of notes there are |
| `state-review.py` | shows an agent the sentences it just added to `STATE.md` and asks: conclusion, or evidence that belongs in a note? |

## Install

```sh
git clone https://github.com/ilkan2ozemre/agent-workspace.git
agent-workspace/install ~/code/my-project          # or with --solo
```

Then start your agent in the project and say: **"Follow SETUP.md."** It merges what you already have, asks what it cannot find out, sorts old documents into notes and works until `./ws check` passes. The installer never overwrites: if a file exists, the new one goes beside it as `<name>.new`.

- `--solo` leaves out the board, briefs and coordinator. Start here if you run one agent at a time.
- `--multi-repo` adds `./ws docs`, a separate history for the documents of a folder that holds several repositories. It keeps its data in `.docs-git`, because a plain `.git` in the parent folder makes `git apply` in unversioned subfolders skip patches and still report success.

## Working with several agents

One session is the **coordinator**. It talks to you, decides, writes briefs and merges. It does not read logs or source for others, because everything it reads stays in its context for the rest of the day.

Each **worker** sits on a **pod**, a numbered slot in `BOARD.md` with one brief. Its whole launch prompt is: "You are POD #1 (Waffles). Run `./ws pod 1 Waffles` and follow everything it prints. Run it again each time your context has been compacted." The odd name is an anchor. A worker that has lost everything else still knows its number and name, and `./ws pod` refuses if they do not match.

Slots get overwritten instead of appended to, so the board cannot grow into a log. When a worker finishes, its slot opens at once and its files stay off limits in a separate list until the merge.

When the coordinator itself needs replacing, `pods/COORDINATOR-HANDOFF.md` moves the few things that are in no file yet to a fresh session.

## Why no automatic memory

Memory collects facts nobody assigned a place to. They drift from the documents, and other tools and people do not see them. Here the documents are the memory, so the setting is off for this project (`autoMemoryEnabled` in `.claude/settings.json`). Remove that line and the sentence in `AGENTS.md` if you want both.

## When not to use it

- A small project, or work that fits in a few sessions: a good `AGENTS.md` is enough.
- Nobody will run `./ws check`. Without the check this is just more documents that go stale.
- `./ws check` finds dead paths, not wrong sentences. Now and then have a fresh session look for contradictions.

## Changing it

- `TOOL_FOLDERS` and the other lists at the top of `.workspace/find.py` say where your scripts are.
- Rename the groups in `notes/` and their rows in `notes/INDEX.md`.
- More pods: add a line and a section to `BOARD.md`.
- `<!-- every: src/*/ -->` in `MAP.md` makes the check insist that each of those folders is named there.
- Run `./ws check` in CI or a pre-commit hook. It takes about a second.
- `python3 tests/test_workspace.py` installs the template into throwaway projects, plants one fault at a time and expects every check to report it.

## License

[MIT](LICENSE)
