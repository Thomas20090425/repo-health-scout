from __future__ import annotations

import subprocess
from pathlib import Path

from repo_health_scout.core import scan_repo


def run(cmd: list[str], cwd: Path) -> None:
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)


def test_scan_repo_detects_changes(tmp_path: Path) -> None:
    repo = tmp_path / "demo"
    repo.mkdir()
    run(["git", "init"], cwd=repo)
    run(["git", "config", "user.name", "Thomas20090425"], cwd=repo)
    run(["git", "config", "user.email", "thomas@example.com"], cwd=repo)

    tracked = repo / "tracked.txt"
    tracked.write_text("hello\n", encoding="utf-8")
    run(["git", "add", "tracked.txt"], cwd=repo)
    run(["git", "commit", "-m", "init"], cwd=repo)

    tracked.write_text("hello world\n", encoding="utf-8")
    (repo / "untracked.txt").write_text("x", encoding="utf-8")

    report = scan_repo(repo)

    assert report.branch in {"master", "main"}
    assert report.has_uncommitted is True
    assert report.has_untracked is True
    assert report.largest_tracked_file_mb is not None
    assert report.largest_tracked_file_mb >= 0
    assert report.stale_days is not None
    assert report.stale_days >= 0
