"""Git operations — diff, status, commit."""

import subprocess
from dataclasses import dataclass


@dataclass
class DiffResult:
    staged: str
    unstaged: str
    is_empty: bool


def run_git(*args: str) -> str:
    result = subprocess.run(
        ["git"] + list(args),
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def is_git_repo() -> bool:
    try:
        run_git("rev-parse", "--is-inside-work-tree")
        return True
    except GitError:
        return False


def has_staged_changes() -> bool:
    output = run_git("diff", "--cached", "--stat")
    return bool(output.strip())


def get_staged_diff() -> str:
    return run_git("diff", "--cached")


def get_unstaged_diff() -> str:
    return run_git("diff")


def get_diff_summary() -> DiffResult:
    staged = get_staged_diff()
    unstaged = get_unstaged_diff()
    return DiffResult(
        staged=staged,
        unstaged=unstaged,
        is_empty=not staged.strip(),
    )


def stage_all() -> None:
    run_git("add", "-A")


def commit(message: str) -> str:
    return run_git("commit", "-m", message)


def get_recent_commits(n: int = 5) -> str:
    try:
        return run_git("log", f"--oneline", f"-{n}")
    except GitError:
        return ""


class GitError(Exception):
    pass
