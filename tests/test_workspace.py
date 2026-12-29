#!/usr/bin/env python3
"""Installs the template into throwaway projects and plants one fault at a time: every check has to report it. Run: python3 tests/test_workspace.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DATE = "2026-01-31"
BRIEF = """# Login times out

**Goal:** sessions last an hour.

## Read first

- `notes/tools/writing-notes.md`

Tools: `tools/replay.sh`
"""


def run(*command, cwd, given=""):
    return subprocess.run([str(c) for c in command], cwd=cwd, input=given, capture_output=True, text=True)


class Workspace(unittest.TestCase):
    flags = ()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name).resolve() / "project"
        (self.p / "tools").mkdir(parents=True)
        (self.p / "src/auth").mkdir(parents=True)
        (self.p / "tools/replay.sh").write_text("#!/bin/bash\n# Replays a recorded login against a local server.\n")
        (self.p / "src/auth/session.js").write_text("const SESSION_LIMIT = 600\n")
        run("git", "init", "-q", cwd=self.p)
        done = run(sys.executable, HERE / "install", self.p, *self.flags, cwd=HERE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.said = done.stdout

    def fill(self):
        for name in ("AGENTS.md", "STATE.md", "MAP.md", "BOARD.md"):
            if (self.p / name).exists():
                self.edit(name, "FILL IN", "Filled")
        (self.p / "SETUP.md").unlink()

    def edit(self, name, old, new):
        text = (self.p / name).read_text()
        self.assertIn(old, text)
        (self.p / name).write_text(text.replace(old, new))

    def check(self):
        done = run("./ws", "check", cwd=self.p)
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout

    def reports(self, words):
        code, said = self.check()
        self.assertEqual(code, 1, said)
        self.assertIn(words, said)

    def assign(self, brief=BRIEF, name="waffles"):
        folder = self.p / "pods/briefs" / DATE
        folder.mkdir()
        (folder / f"pod-1-{name}-login-timeout.md").write_text(brief)
        self.edit("BOARD.md", "- POD #1 | open", "- POD #1 (Waffles) | login timeout | needs: nothing | off limits: src/auth/")
        self.edit("BOARD.md", "## POD #1\n\nOpen.", f"## POD #1 (Waffles)\n\n[login timeout](pods/briefs/{DATE}/pod-1-{name}-login-timeout.md)")


class Checks(Workspace):
    def test_passes_once_filled_in(self):
        self.reports("AGENTS.md still has a FILL IN")
        self.fill()
        self.assertEqual(self.check(), (0, "PASS map, notes, links and tool list fit the project\n"))

    def test_planted_faults(self):
        self.fill()
        note = self.p / "notes/problems/login-timeout.md"
        plants = {
            "MAP.md: src/gone/ does not exist": ("MAP.md", "| Notes: causes", "| Gone | `src/gone/` |\n| Notes: causes"),
            "MAP.md does not name src/auth": ("MAP.md", "<!-- ./ws check", "<!-- every: src/*/ -->\n<!-- ./ws check"),
            "matches nothing": ("MAP.md", "<!-- ./ws check", "<!-- every: lib/*/ -->\n<!-- ./ws check"),
            "more than 16000": ("MAP.md", "# Map\n", "# Map\n" + "x" * 16000),
            "leads nowhere": ("STATE.md", "## Goal", "[a](notes/none.md)\n## Goal"),
            "names a heading that is not there": ("STATE.md", "## Goal", "[a](MAP.md#nowhere)\n## Goal"),
            "notes/perf/ has no row": ("notes/INDEX.md", "| [perf](perf/)", "| speed"),
            "notes/TOOLS.md is out of date": ("tools/replay.sh", "Replays a recorded", "Plays a recorded"),
            "tools/replay.sh needs a first line": ("tools/replay.sh", "# Replays a recorded login against a local server.", "true"),
            "has no table of groups": ("notes/INDEX.md", "| [", "| ["[:2]),
        }
        for words, (name, old, new) in plants.items():
            with self.subTest(words):
                before = (self.p / name).read_text()
                self.edit(name, old, new)
                self.reports(words)
                (self.p / name).write_text(before)
        note.write_text("# Login\n\nNo line that says when to open it.\n")
        self.reports('needs a title and a line "Answers: ..."')
        note.write_text("# Login\n\nAnswers: why sessions end early.\n")
        self.assertEqual(self.check()[0], 0)
        (self.p / "notes/design/login-timeout.md").write_text(note.read_text())
        self.reports("login-timeout.md exists twice")

    def test_find(self):
        (self.p / "notes/problems/idle.md").write_text("# Idle proxy\n\nAnswers: why sessions end early.\n\nThe proxy drops a session-limit of 600 s.\n")
        said = run("./ws", "find", "session_limit", cwd=self.p).stdout
        self.assertIn("notes/problems/idle.md", said)
        self.assertIn("src/auth/session.js:1", said)
        self.assertIn("tools/replay.sh", run("./ws", "find", "recorded", "login", cwd=self.p).stdout)
        self.assertEqual(run("./ws", "find", "zebra", cwd=self.p).returncode, 1)
        self.assertIn("why sessions end early", run("./ws", "notes", "problems", cwd=self.p).stdout)

    def test_find_in_source(self):
        (self.p / "src/auth/login.js").write_text("const timeout = 5\n")
        (self.p / "src/greek.py").write_text("alpha = 1\nbeta = 2\n")
        (self.p / "src/zebra.py").write_text("x = 1\n")
        for words, path in ((("auth", "timeout"), "src/auth/login.js:1: const timeout"), (("timeout", "auth"), "src/auth/login.js:1: const timeout"),
                            (("alpha", "beta"), "src/greek.py:1: alpha"), (("zebra",), "  src/zebra.py\n")):
            with self.subTest(words):
                self.assertIn(path, run("./ws", "find", *words, cwd=self.p).stdout)
        self.assertNotIn("src/greek.py", run("./ws", "find", "alpha", "gamma", cwd=self.p).stdout)
        (self.p / "src/a_first.py").write_text("beta = 1\nalpha = 2\n")
        (self.p / "src/z_last.py").write_text("alpha = beta\n")
        said = run("./ws", "find", "alpha", "beta", cwd=self.p).stdout
        self.assertLess(said.index("src/z_last.py"), said.index("src/a_first.py"))  # both words on one line come first

    def test_every_command_answers(self):
        self.assertIn("./ws find <word>", run("./ws", cwd=self.p).stderr)
        self.assertEqual(run("./ws", "tools", cwd=self.p).stdout, (self.p / "notes/TOOLS.md").read_text())
        for command in ("find", "notes", "tools", "check", "pod"):
            with self.subTest(command):
                self.assertIn("./ws", run("./ws", command, "--help", cwd=self.p).stderr)
        (self.p / "pods/handoffs/2026-01-31-1430.md").write_text("# Handoff\n\nThe walrus is promised.\n")
        self.assertIn("pods/handoffs/2026-01-31-1430.md", run("./ws", "find", "walrus", cwd=self.p).stdout)

    def test_groups_can_all_be_renamed(self):
        self.fill()
        (self.p / "notes/tools").rename(self.p / "notes/howto")
        self.edit("notes/INDEX.md", "[tools](tools/)", "[howto](howto/)")
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_find_all_without_words(self):
        done = run("./ws", "find", "--all", cwd=self.p)
        self.assertEqual(done.returncode, 1)
        self.assertIn("./ws find --all <word>", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_every_needs_the_folder_itself(self):
        self.fill()
        (self.p / "src/auth-v2").mkdir()
        self.edit("MAP.md", "<!-- ./ws check", "`src/auth-v2/`\n<!-- every: src/*/ -->\n<!-- ./ws check")
        self.reports("MAP.md does not name src/auth\n")
        self.edit("MAP.md", "`src/auth-v2/`", "`src/auth-v2/` `src/auth/`")
        self.assertEqual(self.check()[0], 0)

    def test_leftovers_of_the_setup(self):
        self.fill()
        for name in ("notes/INDEX.md.new", "pods/briefs/_TEMPLATE.md.new", "pods/work/.gitignore.new", ".claude/settings.json.new"):
            with self.subTest(name):
                (self.p / name).write_text("x")
                self.reports(f"{name} has to be merged")
                (self.p / name).unlink()

    def test_no_false_alarms(self):
        self.fill()
        (self.p / "tools/__init__.py").write_text("")
        (self.p / "logo.png").write_text("")
        (self.p / "README.md").write_text("![logo](logo.png?raw=true)\n")
        self.edit("MAP.md", "<!-- ./ws check", "`go test ./...`\n<!-- ./ws check")
        self.assertEqual(self.check()[0], 0, self.check()[1])
        (self.p / "README.md").write_text("![logo](gone.png?raw=true)\n")
        self.reports("gone.png?raw=true leads nowhere")

    def test_never_overwrites(self):
        (self.p / "AGENTS.md").write_text("# Mine\n")
        done = run(sys.executable, HERE / "install", self.p, cwd=HERE)
        self.assertIn("AGENTS.md.new", done.stdout)
        self.assertEqual((self.p / "AGENTS.md").read_text(), "# Mine\n")
        self.reports("AGENTS.md.new has to be merged")


class Hooks(Workspace):
    def hook(self, name, **call):
        return run(sys.executable, self.p / ".claude/hooks" / name, cwd=self.p, given=json.dumps(call))

    def test_start(self):
        said = self.hook("start.py", source="startup").stdout
        self.assertIn("Read STATE.md and MAP.md now", said)
        self.assertIn("notes/problems/", said)
        self.assertIn("again", self.hook("start.py", source="compact").stdout)
        self.assertNotIn("Read STATE.md", self.hook("start.py", source="resume").stdout)

    def test_start_names_the_folders(self):
        self.edit("notes/INDEX.md", "[problems]", "[Known problems]")
        self.edit("notes/INDEX.md", "what did not pay |", "what did not pay |  ")
        said = self.hook("start.py", source="startup").stdout
        self.assertIn("- notes/problems/: ", said)
        self.assertIn("- notes/perf/: ", said)
        self.assertNotIn("Known problems", said)

    def test_state_review_ignores_other_state_files(self):
        call = dict(tool_input={"file_path": str(self.p / "src/state.ts")}, tool_use_id=self.p.parent.name + "ts", session_id="s")
        self.hook("state-review.py", hook_event_name="PreToolUse", **call)
        self.edit("STATE.md", "## Open", "Changed by someone else.\n\n## Open")
        self.assertEqual(self.hook("state-review.py", hook_event_name="PostToolUse", **call).stdout, "")

    def test_state_review(self):
        call = dict(tool_input={"file_path": str(self.p / "STATE.md")}, tool_use_id=self.p.parent.name, session_id="s")
        self.assertEqual(self.hook("state-review.py", hook_event_name="PreToolUse", **call).stdout, "")
        self.edit("STATE.md", "## Open", "The run at 14:02 took 31 ms.\n\n## Open")
        answer = json.loads(self.hook("state-review.py", hook_event_name="PostToolUse", **call).stdout)
        self.assertEqual(answer["decision"], "block")
        self.assertIn("> The run at 14:02 took 31 ms.", answer["reason"])
        self.assertNotIn("## Goal", answer["reason"])
        self.hook("state-review.py", hook_event_name="PreToolUse", **call)
        self.assertEqual(self.hook("state-review.py", hook_event_name="PostToolUse", **call).stdout, "")

    def test_settings_name_real_hooks(self):
        text = (self.p / ".claude/settings.json").read_text()
        for groups in json.loads(text)["hooks"].values():
            for hook in groups[0]["hooks"]:
                self.assertTrue((self.p / hook["command"].split("/", 1)[1]).is_file())


class Pods(Workspace):
    def refuses(self, words, *args):
        done = run("./ws", "pod", *args, cwd=self.p)
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn(words, done.stderr)

    def test_worker_gets_everything(self):
        self.assign()
        said = run("./ws", "pod", "1", "Waffles", cwd=self.p).stdout
        for words in ("You are POD #1 (Waffles)", "## Global rules", "sessions last an hour", "pods/work/pod-1-waffles-login-timeout/", "Branch: pod/1-waffles-login-timeout.", f"pods/reports/{DATE}/pod-1-waffles-login-timeout/"):
            self.assertIn(words, said)
        self.assertNotIn("## POD #2", said)
        self.assertEqual(run("./ws", "pod", "names", cwd=self.p).stdout, "waffles\n")
        self.assertEqual(run("./ws", "pod", "log", cwd=self.p).stdout, f"{DATE} | POD #1 (Waffles) | login timeout\n")
        self.fill()
        self.assertEqual(self.check()[0], 0)

    def test_refusals(self):
        self.refuses("is open", "1", "Waffles")
        self.assign()
        self.refuses("belongs to Waffles", "1", "Noodle")
        brief = self.p / f"pods/briefs/{DATE}/pod-1-waffles-login-timeout.md"
        for words, old, new in (("names no note", "- `notes/tools/writing-notes.md`", "- the notes"), ("which does not exist", "writing-notes", "gone"),
                                ('no line "Tools:"', "Tools: ", "Use "), ("tools/none.sh", "tools/replay.sh", "tools/none.sh")):
            with self.subTest(words):
                brief.write_text(BRIEF.replace(old, new))
                self.refuses(words, "1", "Waffles")
                self.refuses(words, "check")
        self.fill()
        self.reports("tools/none.sh")

    def test_ways_to_write_notes_and_tools(self):
        self.assign()
        brief = self.p / f"pods/briefs/{DATE}/pod-1-waffles-login-timeout.md"
        notes, tools = "- `notes/tools/writing-notes.md`", "Tools: `tools/replay.sh`"
        for old, new in ((notes, "**Notes:** none, because it is new"), (notes, "- Notes: None, because it is new"), (tools, "Tools: `ws`"),
                         (tools, "Tools: `ws find login`, `./ws check`"), (tools, "**Tools:** None, because it is text")):
            with self.subTest(new):
                brief.write_text(BRIEF.replace(old, new))
                done = run("./ws", "pod", "1", "Waffles", cwd=self.p)
                self.assertEqual(done.returncode, 0, done.stderr)
        for new in ("Tools: `fnd`", "Tools: `MAP.md`"):
            with self.subTest(new):
                brief.write_text(BRIEF.replace(tools, new))
                self.refuses("gives no path", "1", "Waffles")

    def test_brief_of_another_worker(self):
        self.assign(name="noodle")
        self.refuses("another pod or worker", "1", "Waffles")

    def test_brief_with_a_wrong_name(self):
        self.assign()
        wrong = "pod-1_waffles_login-timeout"
        (self.p / f"pods/briefs/{DATE}/pod-1-waffles-login-timeout.md").rename(self.p / f"pods/briefs/{DATE}/{wrong}.md")
        self.edit("BOARD.md", "pod-1-waffles-login-timeout", wrong)
        self.refuses("has to be called pod-<n>-<name>-<task>.md", "1", "Waffles")

    def test_worker_name_is_one_word(self):
        self.assign()
        self.edit("BOARD.md", "(Waffles)", "(Waffle-King)")
        self.refuses("has to be one word", "check")

    def test_board_that_disagrees_with_itself(self):
        self.assign()
        self.edit("BOARD.md", "## POD #1 (Waffles)", "## POD #1 (Noodle)")
        self.refuses("at the top and to Noodle", "1", "Waffles")

    def test_worktree_has_an_old_board(self):
        run("git", "add", "-A", cwd=self.p)
        run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x", cwd=self.p)
        made = run("git", "worktree", "add", "pods/work/pod-1-waffles-login-timeout/code", "-b", "w", cwd=self.p)
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertIn("This is a worktree", run("./ws", "pod", cwd=self.p / "pods/work/pod-1-waffles-login-timeout/code").stderr)
        self.assertEqual(run("git", "status", "--short", cwd=self.p).stdout, "")


class Solo(Workspace):
    flags = ("--solo",)

    def test_nothing_of_the_team_is_left(self):
        self.assertNotRegex((self.p / "AGENTS.md").read_text(), r"[^\n]\n## |\n\n\n")
        self.fill()
        self.assertEqual(self.check()[0], 0)
        for name in ("BOARD.md", ".workspace/pod.py", "pods", ".claude/skills"):
            self.assertFalse((self.p / name).exists())
        self.assertIn("./ws pod is not installed here", run("./ws", "pod", cwd=self.p).stderr)
        for name in ("AGENTS.md", "MAP.md"):
            for word in ("BOARD", "POD", "pods/", "ws pod", "oordinator", "team -->"):
                self.assertNotIn(word, (self.p / name).read_text())


class SeveralRepositories(Workspace):
    flags = ("--multi-repo",)

    def test_documents_have_their_own_history(self):
        env = ("env", "GIT_AUTHOR_NAME=t", "GIT_AUTHOR_EMAIL=t@t", "GIT_COMMITTER_NAME=t", "GIT_COMMITTER_EMAIL=t@t")
        (self.p / "docs").mkdir()  # the project's own folder of that name is left alone
        done = run(sys.executable, HERE / "install", self.p, *self.flags, cwd=HERE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("./ws docs", (self.p / "notes/TOOLS.md").read_text())
        done = run(*env, "./ws", "docs", "save", "First", cwd=self.p)
        self.assertIn("First", done.stdout, done.stderr)
        kept = run("./ws", "docs", "ls-files", cwd=self.p).stdout
        self.assertIn("notes/INDEX.md", kept)
        self.assertIn(".claude/hooks/start.py", kept)
        self.assertNotIn("src/", kept)
        self.assertIn("pods/briefs/_TEMPLATE.md", kept)
        (self.p / "pods/work/pod-1-waffles-login-timeout").mkdir()
        (self.p / "pods/work/pod-1-waffles-login-timeout/big.bin").write_text("x")
        self.assertIn("Nothing changed.", run("./ws", "docs", "save", "Again", cwd=self.p).stdout)


del Workspace  # only its children are tests

if __name__ == "__main__":
    unittest.main()
