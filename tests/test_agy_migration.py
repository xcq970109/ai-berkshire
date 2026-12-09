#!/usr/bin/env python3
"""Regression tests for the Antigravity migration (.agents/, GEMINI.md, hooks, sync script)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGY_DIR = ROOT / ".agents"
AGY_SKILLS_DIR = AGY_DIR / "skills"
CLAUDE_SKILLS_DIR = ROOT / "skills"

sys.path.insert(0, str(ROOT / "evals"))
import runner  # noqa: E402


FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)


class TestAntigravityMigration(unittest.TestCase):
    def test_sync_agy_skills_check_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "sync-agy-skills.py"), "--check"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)

    def test_every_agy_skill_has_valid_frontmatter(self) -> None:
        claude_names = {p.stem for p in CLAUDE_SKILLS_DIR.glob("*.md")}
        agy_dirs = {p.name for p in AGY_SKILLS_DIR.iterdir() if p.is_dir()}
        self.assertTrue(claude_names.issubset(agy_dirs), msg=f"Missing: {claude_names - agy_dirs}")
        self.assertIn("investment-memo-craft", agy_dirs)

        for name in sorted(agy_dirs):
            skill_md = AGY_SKILLS_DIR / name / "SKILL.md"
            self.assertTrue(skill_md.is_file(), msg=f"Missing SKILL.md for {name}")
            content = skill_md.read_text(encoding="utf-8")
            m = FRONTMATTER_RE.match(content)
            self.assertIsNotNone(m, msg=f"{name}/SKILL.md lacks YAML frontmatter")
            fm = m.group(1)
            self.assertRegex(fm, rf"(?m)^name:\s*{re.escape(name)}\s*$")
            self.assertRegex(fm, r"(?m)^description:\s*.+$")

    def test_investment_team_removes_claude_settings_blocker(self) -> None:
        content = (AGY_SKILLS_DIR / "investment-team" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("grep -l '\"WebSearch\"' .claude/settings.local.json", content)
        self.assertIn("invoke_subagent", content)
        self.assertIn('TypeName="self"', content)

    def test_gemini_rules_under_size_limit(self) -> None:
        gemini_md = ROOT / "GEMINI.md"
        self.assertTrue(gemini_md.is_file())
        size_bytes = len(gemini_md.read_bytes())
        self.assertGreater(size_bytes, 500)
        self.assertLess(size_bytes, 24_000, msg="GEMINI.md exceeds Antigravity 24KB per-file rule cap")

    def test_hooks_config_and_session_start_script(self) -> None:
        hooks_path = AGY_DIR / "hooks.json"
        data = json.loads(hooks_path.read_text(encoding="utf-8"))
        self.assertIn("session-date-and-drift", data)
        self.assertTrue(data["session-date-and-drift"].get("enabled", True))
        self.assertIn("SessionStart", data["session-date-and-drift"])

        proc = subprocess.run(
            [sys.executable, str(AGY_DIR / "hooks" / "session_start.py")],
            cwd=str(AGY_DIR),
            input=json.dumps({"hookEventName": "SessionStart", "cwd": str(ROOT)}),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        out = json.loads(proc.stdout)
        self.assertIn("injectSteps", out)
        msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("System date:", msg)
        self.assertNotIn("out of sync", msg)

    def test_git_push_guard_allows_non_push_commands(self) -> None:
        payload = {
            "hookEventName": "PreToolUse",
            "toolCall": {"name": "run_command", "args": {"CommandLine": "git status"}},
        }
        proc = subprocess.run(
            [sys.executable, str(AGY_DIR / "hooks" / "git_push_guard.py")],
            cwd=str(AGY_DIR),
            input=json.dumps(payload),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout).get("decision"), "allow")

    def test_eval_sandbox_includes_agy_files_without_leakage(self) -> None:
        tasks = runner.load_benchmark_tasks(track="pack")
        sb = runner.create_clean_sandbox(ROOT, tasks[0])
        try:
            self.assertTrue((sb / "GEMINI.md").is_file())
            self.assertTrue((sb / ".agents" / "skills" / "investment-research" / "SKILL.md").is_file())
            # Hooks should not be copied into frozen-cutoff eval sandboxes.
            self.assertFalse((sb / ".agents" / "hooks.json").exists())
            # Leakage guard must remain intact.
            self.assertFalse((sb / "reports").exists())
            self.assertFalse((sb / "evals").exists())
        finally:
            shutil.rmtree(sb, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
