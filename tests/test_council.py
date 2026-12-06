"""Tests for scripts/council. Fake seat CLIs on PATH: no test calls a real model."""

import argparse
import importlib.machinery
import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
_loader = importlib.machinery.SourceFileLoader("council", str(ROOT / "scripts" / "council"))
_spec = importlib.util.spec_from_loader("council", _loader)
council = importlib.util.module_from_spec(_spec)
_loader.exec_module(council)

BYPASS = ("--always-approve", "--force", "--yolo", "danger-full-access",
          "--dangerously-skip-permissions", "yolo", "auto-edit", "auto_edit")

REVIEW = {
    "verdict": "revise",
    "dimensions": [{"id": d, "score": s} for d, s in
                   (("goal", 4), ("feasibility", 2), ("completeness", 4), ("risk", 2), ("scope", 4), ("verification", 2))],
    "findings": [{"id": "F1", "severity": "blocker", "dimension": "feasibility",
                  "location": "plan.md:3", "evidence": "\"step two\"", "recommendation": "Fix step two."}],
    "not_verified": [],
}
REVIEW_TEXT = "VERDICT: revise\n\n" + "Long review text. " * 40 + "\n\n```json\n" + json.dumps(REVIEW) + "\n```\n"


def clean_env(**extra):
    """An environment with no host markers and no API keys, plus extra values."""
    drop = ("CLAUDE", "CODEX", "GROK", "CURSOR", "OPENCODE", "COUNCIL", "ANTHROPIC", "OPENAI", "XAI", "GEMINI", "GOOGLE")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env.update(extra)
    return env


class Adapters(unittest.TestCase):
    def test_every_adapter_has_its_read_only_switch_and_no_bypass(self):
        for seat, adapter in council.ADAPTERS.items():
            argv, _ = adapter("Read the packet.", "m1", "high", Path("/proj"), Path("/proj/out"))
            joined = " ".join(argv)
            self.assertIn(council.READ_ONLY_FLAG[seat], argv + [joined], seat)
            for bad in BYPASS:
                self.assertNotIn(bad, argv, f"{seat} has {bad}")

    def test_codex_reads_no_stdin(self):
        argv, stdin_text = council.a_codex("p", "", "high", Path("/proj"), Path("/o"))
        self.assertIsNone(stdin_text)  # run_seat then passes DEVNULL, so codex cannot hang on stdin
        self.assertEqual(argv[:4], ["codex", "exec", "-s", "read-only"])

    def test_grok_prompt_is_last_and_flags_are_known(self):
        argv, _ = council.a_grok("p", "grok-4.7", "high", Path("/proj"), Path("/o"))
        self.assertEqual(argv[-2:], ["-p", "p"])
        self.assertIn("--disable-web-search", argv)
        self.assertEqual(argv[argv.index("--tools") + 1], "read_file,grep,list_dir")

    def test_grok_has_no_mcp_tools(self):
        # A user MCP server call needs approval and ends a headless run (live run, 2026-12-05).
        argv, _ = council.a_grok("p", "", "high", Path("/proj"), Path("/o"))
        self.assertEqual(argv[argv.index("--disallowed-tools") + 1], "search_tool,use_tool")
        self.assertEqual(argv[argv.index("--deny") + 1], "MCPTool(*)")

    def test_no_seat_trusts_or_loads_the_project_config(self):
        cursor, _ = council.a_cursor("p", "", "high", Path("/proj"), Path("/o"))
        self.assertNotIn("--trust", cursor)
        claude, _ = council.a_claude("p", "m", "high", Path("/proj"), Path("/o"))
        self.assertEqual(claude[claude.index("--setting-sources") + 1], "user")
        self.assertIn("--strict-mcp-config", claude)

    def test_empty_model_omits_the_flag(self):
        argv, _ = council.a_cursor("p", "", "high", Path("/proj"), Path("/o"))
        self.assertNotIn("--model", argv)


class Parsing(unittest.TestCase):
    def test_grok_json_text_field(self):
        self.assertEqual(council.extract_text("grok", json.dumps({"text": "hi"}), Path("/none")), "hi")

    def test_opencode_text_events(self):
        out = "\n".join([json.dumps({"type": "step_start"}),
                         json.dumps({"type": "text", "part": {"text": "a"}}),
                         json.dumps({"type": "text", "text": "b"})])
        self.assertEqual(council.extract_text("opencode", out, Path("/none")), "ab")

    def test_codex_reads_output_file(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "codex.out"
            out.write_text("from file")
            self.assertEqual(council.extract_text("codex", "stdout", out), "from file")

    def test_last_json_block_wins(self):
        text = "```json\n{\"verdict\": \"fail\"}\n```\nmore\n```json\n{\"verdict\": \"pass\"}\n```"
        self.assertEqual(council.parse_review(text)["verdict"], "pass")

    def test_score_blockers_verdict(self):
        self.assertEqual(council.score_of(REVIEW), 75)
        self.assertEqual(council.blockers_of(REVIEW), 1)
        self.assertEqual(council.verdict_for(75, 1, 70), "revise")
        self.assertEqual(council.verdict_for(75, 0, 70), "pass")
        self.assertEqual(council.verdict_for(40, 0, 70), "fail")
        self.assertEqual(council.verdict_for(None, 0, 70), "fail")

    def test_validate_needs_every_rubric_id_once(self):
        ids = council.rubric_ids("plan")
        self.assertEqual(ids, ["goal", "feasibility", "completeness", "risk", "scope", "verification"])
        self.assertEqual(council.validate_review(REVIEW, ids), [])
        short = dict(REVIEW, dimensions=REVIEW["dimensions"][:2])
        self.assertTrue(any("missing rubric ids" in e for e in council.validate_review(short, ids)))
        twice = dict(REVIEW, dimensions=REVIEW["dimensions"] + REVIEW["dimensions"][:1])
        self.assertTrue(any("repeated" in e for e in council.validate_review(twice, ids)))
        for kind in council.TYPES:
            self.assertGreaterEqual(len(council.rubric_ids(kind)), 5, kind)

    def test_validate_drops_finding_without_evidence(self):
        bad = json.loads(json.dumps(REVIEW))
        bad["findings"][0]["evidence"] = ""
        self.assertTrue(any("evidence" in e for e in council.validate_review(bad)))
        self.assertEqual(council.validate_review(REVIEW), [])

    def test_progress_line_is_a_failed_run(self):
        with tempfile.TemporaryDirectory() as d:
            res = council.classify("grok", 0, "I'll read the plan first.", Path(d))
            self.assertEqual(res["status"], "failed")


class Stop(unittest.TestCase):
    def test_stop_rules(self):
        prev = {"score": 60, "blockers": 1}
        self.assertEqual(council.decide_stop("pass", 80, 0, prev, 2, 3, [])[1], "pass")
        self.assertTrue(council.decide_stop("revise", 60, 1, prev, 3, 3, [])[0])
        self.assertEqual(council.decide_stop("revise", 58, 1, prev, 2, 3, [])[1], "no improvement since the last round")
        self.assertFalse(council.decide_stop("revise", 65, 1, prev, 2, 3, [])[0])
        self.assertFalse(council.decide_stop("revise", 55, 1, None, 1, 3, [])[0])
        self.assertTrue(council.decide_stop("revise", 55, 1, None, 1, 3, ["bad"])[0])


class Config(unittest.TestCase):
    def test_resolution_order(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".council.json").write_text(json.dumps({"models": {"codex": "from-project"}, "max_rounds": 2,
                                                            "pass_score": 0, "seats": ["codex"]}))
            with mock.patch.dict(os.environ, clean_env(), clear=True):
                cfg = council.load_config(root)
                self.assertEqual(cfg["models"]["codex"], "from-project")
                # the checkout under review cannot change the gate
                self.assertEqual((cfg["max_rounds"], cfg["pass_score"], cfg["seats"]), (3, 70, ["codex", "grok", "claude"]))
                self.assertEqual(cfg["models"]["grok"], "grok-4.7")  # default kept
            with mock.patch.dict(os.environ, clean_env(CLAUDE_PLUGIN_OPTION_COUNCIL_MODEL_CODEX="from-option"), clear=True):
                self.assertEqual(council.load_config(root)["models"]["codex"], "from-option")
            with mock.patch.dict(os.environ, clean_env(CLAUDE_PLUGIN_OPTION_COUNCIL_MODEL_CODEX="from-option",
                                                       COUNCIL_MODEL_CODEX="from-env"), clear=True):
                self.assertEqual(council.load_config(root)["models"]["codex"], "from-env")
                flags = argparse.Namespace(seats="codex,agy", effort="low", model=["codex=from-flag"])
                cfg = council.load_config(root, flags)
                self.assertEqual(cfg["models"]["codex"], "from-flag")
                self.assertEqual(cfg["seats"], ["codex", "agy"])

    def test_pass_score_is_clamped(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, clean_env(COUNCIL_PASS_SCORE="5"), clear=True):
            self.assertEqual(council.load_config(Path(d))["pass_score"], 50)

    def test_unknown_seat_is_refused(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, clean_env(COUNCIL_SEATS="nope"), clear=True):
            with self.assertRaises(SystemExit):
                council.load_config(Path(d))

    def test_detect_type(self):
        root = Path("/tmp")
        self.assertEqual(council.detect_type("42", root), "pr")
        self.assertEqual(council.detect_type("https://github.com/o/r/pull/7", root), "pr")
        self.assertEqual(council.detect_type("main...feature", root), "change")
        self.assertEqual(council.detect_type("docs/plans/x.md", root), "plan")
        self.assertEqual(council.detect_type("drafts/medium-article.md", root), "article")
        self.assertEqual(council.detect_type("book/chapter3.md", root), "chapter")
        self.assertEqual(council.detect_type("talk/deck.pptx", root), "slides")
        self.assertEqual(council.detect_type("README.md", root), "document")


FAKE = {
    # codex: writes the review to the -o file. It fails if stdin is not closed.
    "codex": """
        import sys, os
        args = sys.argv[1:]
        assert "read-only" in args, args
        if not sys.stdin.isatty() and sys.stdin.read(1):
            sys.exit("stdin was open")
        open(args[args.index("-o") + 1], "w").write(os.environ["FAKE_REVIEW"])
    """,
    # grok: prints only a progress line, the known failure.
    "grok": """
        import json
        print(json.dumps({"text": "I'll read the plan first."}))
    """,
    # claude: reads the pointer prompt from stdin and prints a review.
    "claude": """
        import sys, os
        prompt = sys.stdin.read()
        assert "plan" in sys.argv, sys.argv
        print(os.environ["FAKE_REVIEW"])
    """,
}


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.bin = base / "bin"
        self.bin.mkdir()
        for name, body in FAKE.items():
            path = self.bin / name
            path.write_text(f"#!{sys.executable}\n" + textwrap.dedent(body))
            path.chmod(path.stat().st_mode | stat.S_IEXEC)
        self.proj = base / "proj"
        self.proj.mkdir()
        subprocess.run(["git", "init", "-q", str(self.proj)], check=True)
        (self.proj / "plans").mkdir()
        (self.proj / "plans" / "plan.md").write_text("# Plan\n\n1. step one\n2. step two\n")
        self.env = clean_env(PATH=f"{self.bin}{os.pathsep}/usr/bin:/bin", FAKE_REVIEW=REVIEW_TEXT,
                             COUNCIL_HOST="test", HOME=str(base))

    def tearDown(self):
        self.tmp.cleanup()

    def council(self, *args):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "council"), *args], cwd=self.proj,
                             env=self.env, capture_output=True, text=True)
        return out.returncode, out.stdout, out.stderr

    def test_full_round(self):
        code, out, err = self.council("packet", "plans/plan.md")
        self.assertEqual(code, 0, err)
        info = json.loads(out)
        self.assertEqual(info["type"], "plan")
        run = info["run"]
        packet = (self.proj / info["packet"]).read_text()
        self.assertIn("Rubric: plan", packet)
        self.assertIn("Do not create, edit", packet)

        code, out, err = self.council("run", run, "--seats", "codex,grok,claude,agy")
        self.assertEqual(code, 0, err)
        status = {r["seat"]: r["status"] for r in json.loads(out)}
        self.assertEqual(status, {"codex": "ok", "grok": "failed", "claude": "ok", "agy": "skipped"})

        code, out, err = self.council("consolidate", run, "--via", "claude")
        self.assertEqual(code, 0, err)
        rdir = self.proj / ".council" / "runs" / run / "r1"
        self.assertTrue((rdir / "review.json").is_file())
        self.assertIn("grok: failed", (rdir / "consolidate.md").read_text())

        # a subagent's printed answer saves the same way
        (rdir / "review.json").unlink()
        (rdir / "consolidated.md").write_text(REVIEW_TEXT)
        code, out, err = self.council("consolidate", run, "--save", str(rdir / "consolidated.md"))
        self.assertEqual(code, 0, err)
        self.assertTrue((rdir / "review.json").is_file())
        self.assertNotIn("Write `", (rdir / "consolidate.md").read_text())

        code, out, err = self.council("verdict", run)
        self.assertEqual(code, 0, err)
        verdict = json.loads(out)
        self.assertEqual((verdict["score"], verdict["blockers"], verdict["verdict"]), (75, 1, "revise"))
        self.assertFalse(verdict["stop"])

        code, out, err = self.council("packet", "--run", run)
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["round"], 2)

        # round 2 with the same score and blockers stops: no improvement
        r2 = self.proj / ".council" / "runs" / run / "r2"
        (r2 / "review.json").write_text(json.dumps(REVIEW))
        code, out, err = self.council("verdict", run)
        self.assertEqual(code, 0, err)
        verdict = json.loads(out)
        self.assertTrue(verdict["stop"])
        self.assertEqual(verdict["stop_reason"], "no improvement since the last round")
        self.assertEqual(verdict["delta"], 0)

        # the item itself is untouched by the seats
        self.assertEqual((self.proj / "plans" / "plan.md").read_text(), "# Plan\n\n1. step one\n2. step two\n")

    def test_max_rounds_reaches_the_stop_rule(self):
        _, out, _ = self.council("packet", "plans/plan.md", "--max-rounds", "1")
        info = json.loads(out)
        self.assertEqual(info["max_rounds"], 1)
        (self.proj / info["packet"]).parent.joinpath("review.json").write_text(json.dumps(REVIEW))
        _, out, _ = self.council("verdict", info["run"])
        self.assertEqual(json.loads(out)["stop_reason"], "round limit (1)")
        code, _, err = self.council("packet", "--run", info["run"])
        self.assertNotEqual(code, 0)
        self.assertIn("round limit", err)

    def test_every_external_seat_failed_exits_nonzero_even_with_native(self):
        self.env["COUNCIL_HOST"] = "claude-code"
        _, out, _ = self.council("packet", "plans/plan.md")
        code, out, _ = self.council("run", json.loads(out)["run"], "--seats", "grok,claude")
        self.assertEqual(code, 2)  # grok gives only a progress line; the native seat does not count

    def test_seat_answers_appear_only_after_the_round(self):
        _, out, _ = self.council("packet", "plans/plan.md")
        info = json.loads(out)
        self.council("run", info["run"], "--seats", "codex")
        self.council("run", info["run"], "--seats", "grok")
        seats = json.loads((self.proj / info["packet"]).parent.joinpath("seats.json").read_text())
        self.assertEqual([s["seat"] for s in seats], ["codex", "grok"])  # a rerun keeps earlier seats
        self.assertTrue((self.proj / info["seats_dir"] / "codex.review.md").is_file())

    def test_api_key_skips_the_seat(self):
        self.env["ANTHROPIC_API_KEY"] = "x"
        _, out, _ = self.council("packet", "plans/plan.md")
        run = json.loads(out)["run"]
        code, out, _ = self.council("run", run, "--seats", "claude")
        self.assertEqual(code, 2)
        self.assertIn("would bill an API key", out)

    def test_seat_that_loads_project_config_needs_trust(self):
        fake = self.bin / "gemini"
        fake.write_text(f"#!{sys.executable}\nimport os; print(os.environ['FAKE_REVIEW'])\n")
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        _, out, _ = self.council("packet", "plans/plan.md")
        run = json.loads(out)["run"]
        _, out, _ = self.council("run", run, "--seats", "gemini")
        self.assertEqual(json.loads(out)[0]["status"], "skipped")
        _, out, _ = self.council("run", run, "--seats", "gemini", "--trust-project")
        self.assertEqual(json.loads(out)[0]["status"], "ok")

    def test_no_review_file_is_an_instruction_file(self):
        with tempfile.TemporaryDirectory() as d:
            council.classify("claude", 0, REVIEW_TEXT, Path(d))
            names = {p.name.lower() for p in Path(d).iterdir()}
            self.assertEqual(names, {"claude.review.md", "claude.review.json"})
            self.assertFalse(names & {"claude.md", "agents.md", "gemini.md"})

    def test_only_the_reviser_can_edit(self):
        for agent in ("council-judge", "council-consolidator"):
            head = (ROOT / "agents" / f"{agent}.md").read_text().split("---")[1]
            tools = next(line for line in head.splitlines() if line.startswith("tools:"))
            self.assertNotRegex(tools, r"Write|Edit|Bash", agent)

    def test_only_isolated_seats_run_without_trust(self):
        self.assertEqual(set(council.ADAPTERS) - council.NEEDS_TRUSTED_PROJECT, {"codex", "grok", "claude"})

    def test_item_outside_project_is_copied_in(self):
        outside = Path(self.tmp.name) / "outside-plan.md"
        outside.write_text("# Plan\n")
        code, out, err = self.council("packet", str(outside))
        self.assertEqual(code, 0, err)
        packet = (self.proj / json.loads(out)["packet"]).read_text()
        self.assertIn("This is a snapshot of", packet)

    def test_native_claude_seat_on_claude_code(self):
        self.env["COUNCIL_HOST"] = "claude-code"
        _, out, _ = self.council("packet", "plans/plan.md")
        info = json.loads(out)
        self.assertEqual(info["native_seats"], ["claude"])
        code, out, _ = self.council("run", info["run"], "--seats", "codex,claude")
        status = {r["seat"]: r["status"] for r in json.loads(out)}
        self.assertEqual(status, {"codex": "ok", "claude": "native"})


if __name__ == "__main__":
    unittest.main()
