from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
import subprocess
from typing import Iterable


@dataclass
class RepoReport:
    path: str
    branch: str | None
    ahead: int
    behind: int
    has_uncommitted: bool
    has_untracked: bool
    stale_days: int | None
    largest_tracked_file_mb: float | None

    def to_dict(self) -> dict:
        return asdict(self)


def _git(args: list[str], cwd: Path) -> str:
    proc = subprocess.run(
        ["git", *args], cwd=cwd, text=True, capture_output=True, check=False
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "git command failed")
    return proc.stdout.strip()


def _is_git_repo(path: Path) -> bool:
    return (path / ".git").exists()


def _iter_repos(root: Path, max_depth: int = 3) -> Iterable[Path]:
    root = root.resolve()
    for p in [root, *root.rglob("*")]:
        if not p.is_dir():
            continue
        rel_depth = len(p.relative_to(root).parts)
        if rel_depth > max_depth:
            continue
        if _is_git_repo(p):
            yield p


def _largest_tracked_file_mb(repo: Path) -> float | None:
    files = _git(["ls-files"], cwd=repo).splitlines()
    if not files:
        return None
    max_bytes = 0
    for f in files:
        fp = repo / f
        if fp.exists() and fp.is_file():
            size = fp.stat().st_size
            if size > max_bytes:
                max_bytes = size
    return round(max_bytes / (1024 * 1024), 3)


def _stale_days(repo: Path) -> int | None:
    ts = _git(["log", "-1", "--format=%ct"], cwd=repo)
    if not ts:
        return None
    last = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return (datetime.now(timezone.utc) - last).days


def scan_repo(repo: Path) -> RepoReport:
    branch = _git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo)
    status = _git(["status", "--porcelain", "--branch"], cwd=repo).splitlines()

    ahead, behind = 0, 0
    if status:
        first = status[0]
        if "ahead" in first:
            ahead = int(first.split("ahead ")[1].split("]")[0].split(",")[0])
        if "behind" in first:
            behind = int(first.split("behind ")[1].split("]")[0].split(",")[0])

    has_uncommitted = any(line and not line.startswith("??") for line in status[1:])
    has_untracked = any(line.startswith("??") for line in status[1:])

    return RepoReport(
        path=str(repo),
        branch=branch if branch != "HEAD" else None,
        ahead=ahead,
        behind=behind,
        has_uncommitted=has_uncommitted,
        has_untracked=has_untracked,
        stale_days=_stale_days(repo),
        largest_tracked_file_mb=_largest_tracked_file_mb(repo),
    )


def scan_tree(root: Path, max_depth: int = 3) -> list[RepoReport]:
    reports = []
    for repo in _iter_repos(root, max_depth=max_depth):
        try:
            reports.append(scan_repo(repo))
        except RuntimeError:
            continue
    return sorted(reports, key=lambda r: (r.stale_days is None, -(r.stale_days or 0)))
