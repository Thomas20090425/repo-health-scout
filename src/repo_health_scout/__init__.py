"""repo-health-scout package."""

from .core import RepoReport, scan_repo, scan_tree

__all__ = ["RepoReport", "scan_repo", "scan_tree"]
