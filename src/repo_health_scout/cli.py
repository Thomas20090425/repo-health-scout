from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import scan_tree


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="repo-health-scout",
        description="Scan a directory tree and report actionable Git repository health signals.",
    )
    p.add_argument("root", nargs="?", default=".", help="Root directory to scan")
    p.add_argument("--max-depth", type=int, default=3, help="Maximum scan depth")
    p.add_argument("--json", action="store_true", help="Output JSON")
    return p


def main() -> int:
    args = build_parser().parse_args()
    reports = scan_tree(Path(args.root), max_depth=args.max_depth)

    if args.json:
        print(json.dumps([r.to_dict() for r in reports], indent=2))
        return 0

    if not reports:
        print("No Git repositories found.")
        return 0

    for r in reports:
        print(
            f"{r.path}\n"
            f"  branch={r.branch or 'detached'} ahead={r.ahead} behind={r.behind} "
            f"uncommitted={r.has_uncommitted} untracked={r.has_untracked} "
            f"stale_days={r.stale_days} largest_tracked_file_mb={r.largest_tracked_file_mb}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
