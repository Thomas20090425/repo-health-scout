# Repo Health Scout

Repo Health Scout is a small Python CLI that scans a directory tree and highlights Git repositories that may need attention.

## Problem

When you have many local repositories, it is easy to miss important maintenance signals:
- repos with uncommitted work
- repos with untracked files
- stale repos not touched for months
- repos with large tracked files that may indicate bloat

Manually checking each repo is slow and error-prone.

## Solution

`repo-health-scout` recursively scans a root folder and outputs per-repository health signals in either human-readable or JSON format.

It reports:
- current branch (or detached HEAD)
- ahead/behind counts from local status
- uncommitted and untracked changes
- staleness in days since last commit
- largest tracked file size (MB)

## Setup

### Requirements

- Python 3.10+
- Git installed and available in PATH

### Install (editable)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
repo-health-scout /path/to/projects --max-depth 4
```

JSON output:

```bash
repo-health-scout /path/to/projects --json
```

You can also run without installation:

```bash
PYTHONPATH=src python -m repo_health_scout.cli /path/to/projects
```

## Architecture

- `src/repo_health_scout/core.py`
  - repo discovery
  - Git command wrappers
  - report assembly (`RepoReport` dataclass)
- `src/repo_health_scout/cli.py`
  - argparse CLI
  - text/JSON formatting
- `tests/test_core.py`
  - integration-style test using a temporary real Git repository

## Validation

Run tests:

```bash
PYTHONPATH=src python -m pytest -q
```

Basic static validation:

```bash
python -m compileall -q src tests
```

## Attribution & License

- Original implementation by Thomas20090425 + OpenClaw assistant.
- Concept inspiration: standard Git porcelain outputs and common repo hygiene workflows.
- License: MIT (see `LICENSE`).

## Limitations

- Uses local Git metadata only; no remote API checks.
- Ahead/behind is based on local tracking information and may be stale until fetch.
- Large-file analysis checks only tracked files currently present in the working tree.

## Future Improvements

- Add optional `git fetch --all` refresh mode.
- Add risk scoring and colorized output.
- Add export to Markdown/CSV reports.
- Add ignore patterns for monorepo subpaths.

---
Created (UTC): 2026-02-11
