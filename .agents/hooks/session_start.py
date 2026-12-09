#!/usr/bin/env python3
"""Antigravity SessionStart hook: inject exact research baseline date and skill sync drift notice."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path


AGENTS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = AGENTS_DIR.parent


def check_agy_skills_drift() -> str | None:
    sync_script = REPO_ROOT / "scripts" / "sync-agy-skills.py"
    if not sync_script.is_file():
        return None
    try:
        proc = subprocess.run(
            [sys.executable, str(sync_script), "--check"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode != 0:
            return (
                "Notice: .agents/skills/ is out of sync with skills/*.md. "
                "Run `python3 scripts/sync-agy-skills.py` to refresh."
            )
    except Exception:
        return None
    return None


def main() -> None:
    # Consume stdin payload cleanly (ignored if empty or invalid).
    try:
        raw = sys.stdin.read()
        if raw.strip():
            json.loads(raw)
    except Exception:
        pass

    now_local = dt.datetime.now().astimezone()
    now_utc = dt.datetime.now(dt.timezone.utc)
    lines = [
        (
            f"[AI Berkshire Research Baseline] System date: "
            f"{now_local.strftime('%Y-%m-%d')} (local {now_local.strftime('%Z')}, "
            f"UTC {now_utc.strftime('%Y-%m-%d %H:%M UTC')}). "
            "Treat this date as the cutoff baseline for latest prices, market cap, "
            "and filings; state it explicitly in report headers."
        )
    ]

    drift_msg = check_agy_skills_drift()
    if drift_msg:
        lines.append(drift_msg)

    payload = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": "\n".join(lines),
                }
            }
        ]
    }
    print(json.dumps(payload, ensure_ascii=False))


if __name__ == "__main__":
    main()
