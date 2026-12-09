#!/usr/bin/env python3
"""Optional Antigravity PreToolUse hook: prompt before `git push` if skills or report index are stale."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


AGENTS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = AGENTS_DIR.parent
GIT_PUSH_RE = re.compile(r"(^|[;&|\s])git(\s+-[^\s]+|\s+-c\s+[^\s]+)*\s+push(\s|$)")


def run_check(cmd: list[str]) -> bool:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=10,
        )
        return proc.returncode == 0
    except Exception:
        return True


def main() -> None:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    cmd_line = str(args.get("CommandLine") or args.get("command") or "")

    if not GIT_PUSH_RE.search(cmd_line):
        print(json.dumps({"decision": "allow"}))
        return

    issues: list[str] = []
    if not run_check([sys.executable, str(REPO_ROOT / "scripts" / "sync-agy-skills.py"), "--check"]):
        issues.append("`.agents/skills/` 与 `skills/*.md` 不同步（请先运行 `python3 scripts/sync-agy-skills.py`）")
    if not run_check([sys.executable, str(REPO_ROOT / "tools" / "reports_index.py"), "--check"]):
        issues.append("研究索引已过期（如修改了报告，请先运行 `python3 tools/reports_index.py`）")

    if issues:
        print(
            json.dumps(
                {
                    "decision": "ask",
                    "reason": "git push 前检查发现以下提醒：" + "；".join(issues),
                },
                ensure_ascii=False,
            )
        )
    else:
        print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
