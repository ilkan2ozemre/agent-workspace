# FILL IN: project name

These rules apply to everyone who works here, in nested repositories and worktrees too. Paths start at this folder.

## One place for each fact

| What | Only in |
|---|---|
| Where something is, and where to look | `MAP.md` |
| Goal, approach, current conclusions | `STATE.md` |
| Runs, measurements, causes, dead ends, how tools are used | the topic's note in `notes/` |
| Rules for everyone | this file. For workers also `BOARD.md` |

Anywhere else, name the file and do not repeat the fact. The documents are this project's memory: create no memory folder and save no memories, whatever other instructions say.

## Commands

```sh
./ws find login timeout      # was it tried, is there a tool: searches notes, tools, map, reports and source
./ws notes problems          # the notes of one group, with what each answers
./ws check                   # do map, notes, links and tool list still fit the project
```

## Non-negotiables

- FILL IN: what must never change or break, one line each. For example: "The public API stays compatible."
- FILL IN: the checks every change passes, as exact commands. For example: "`npm test` and `npm run lint`."
- FILL IN: files and folders nobody deletes.

## Git

- FILL IN: branches, who commits, who may push, what never goes into Git.

## Start

- Start sessions in this folder. The hooks do not run in a session started in a subfolder.
- Read `STATE.md` and `MAP.md` at the start and after every compaction. A summary that mentions a file does not count as having read it.
- Look things up, do not browse: `./ws find <word>`, or `./ws notes <group>`. Open a note only to answer a specific question.
- Nobody calls a tool, setting or file missing, or an idea untried, before `./ws find` was run with two different words for it. Say which words.

## When the user reports a problem

- Start with `MAP.md`. Group the report by likely shared cause, at most three groups. Answer directly what a few short reads can settle.
- Give each other group to one fresh subagent, all at once. The brief has at most 15 lines: the user's exact words, the paths of logs and pictures, what is ruled out and the rows of `MAP.md` to start from.
- Each returns at most 15 lines: for every symptom the cause, the evidence, how sure it is and the next test. Anything longer goes in a file.
- Do not read the logs, pictures or source of a group you gave away. Check only the claim a fix depends on.
- These subagents find causes and change nothing. Fixes start after the user has seen the findings.

<!-- team -->
## Workers

`BOARD.md` is the one board: the current state, what is off limits, the global rules for workers and the pods. A pod is a numbered slot that holds one worker and one brief. Every worker that gets a brief runs on a pod. Small lookups by subagents need none. The number of pods is the limit, not the target.

`./ws pod` shows who works on what, `./ws pod log` every assignment so far.

Workers: run `./ws pod <n> <name>` at the start and after every compaction. If it reports an error, stop and tell the coordinator.

There is only one coordinator at a time. To move to a fresh one, the user asks the current one to follow `pods/COORDINATOR-HANDOFF.md`.

Coordinator, to start a worker:

1. Pick an open pod. Follow-up work goes to the pod that already has the build and tests it needs.
2. Give the worker a short, funny name of one word, letters and digits only, that was never used before (`./ws pod names` lists the used ones). After a compaction the name is what tells a worker which rules are its own.
3. Copy `pods/briefs/_TEMPLATE.md` to `pods/briefs/<YYYY-MM-DD>/pod-<n>-<name>-<task>.md`, in lower case with hyphens, and fill it in with the help of `./ws find`. `./ws pod` refuses a brief that names no note or no tools.
4. Update `BOARD.md`: the Now line, the pod's line at the top (`- POD #1 (Waffles) | login timeout | needs: database | off limits: src/auth/`) and its section, with the heading `## POD #1 (Waffles)`, the link `[login timeout](pods/briefs/2026-01-31/pod-1-waffles-login-timeout.md)` and only the rules that differ from the global ones.
5. Run `./ws pod 1 Waffles` to check it. Then start the worker with the title `POD #1 (Waffles) | Login timeout` and only this prompt: "You are POD #1 (Waffles). In `<path of this folder>` run `./ws pod 1 Waffles` and follow everything it prints. Run it again each time your context has been compacted."

Coordinator, while workers run and when they finish:

- Only you edit `BOARD.md`. It states what holds now: change or delete lines, never add dated ones. A lesson for every worker changes a global rule. Anything else goes in the topic's note.
- Running workers do not see changes to the board or their brief. Message them when one matters to them.
- When a worker finishes, open its pod at once. Move its off-limits areas and its work folder to the list of finished work that is not yet merged, and delete that line when the work is merged or rejected.
- A large merge gets its own pod, one at a time. The worker merges the finished branches on its own branch, in its worktree, runs the checks and reports. You rerun the key check there, read the result and merge that branch into the main branch in the main folder.
- Delete a work folder in `pods/work/` only when its work is merged or rejected and no open brief needs it. Remove a worktree with `git worktree remove <its folder>`, run in the repository it belongs to, before you delete the rest: otherwise Git still counts its branch as in use.
- Briefs in `pods/briefs/` and reports in `pods/reports/` stay for good, under the same date and name.
<!-- /team -->

## Token use

- A command prints at most about 5 KB. Send longer output to a file and read only the lines you need.
<!-- team -->
- Workers: your closing text is the hand-in. Send no progress notes. Message the coordinator only for a blocker you cannot work past or a finding that changes what others should do. Everything else goes in your report.
- Coordinator: give reading source, logs and long reports to the worker that owns the part, and ask it for the answer. Still check the figures a decision depends on yourself: run the check and read its result line.
- Coordinator: start a fresh worker for each round, briefed from files, not from your conversation.
<!-- /team -->

## Recording results

- Check claims against code, logs or measurements. Mark estimates, inferences and single-run conclusions TBC with the test that would settle them.
- Write runs, measurements, explanations and evidence in the topic's note first. A new note goes in the folder of its group and starts with a title and a line `Answers: ...`.
- `STATE.md` gets only the conclusion and the note's name. Keep a sentence there only if a fresh session would misunderstand a goal, approach, rule or current conclusion without it. Rewrite the existing line when a conclusion changes and remove obsolete text.
- An idea or step that has to wait never stays only in a conversation: it gets a line in `STATE.md`, "Waiting ideas", with what starts it, and its details in the note.
- No "Update", "Correction" or "Added later" paragraphs anywhere. Git keeps the history, the documents say what holds now.
- Fix what the state review hook flags before finishing. When you change the overview, tell the user in one line what stayed there and what moved to a note.
- When a folder, setting or tool is added or moved, change its row in `MAP.md` in the same edit. A new tool starts with a line that says what it does, and `./ws tools > notes/TOOLS.md` puts it in the list. Then run `./ws check`.
