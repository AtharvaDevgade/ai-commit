"""Tests for git operations."""

import os
import subprocess
import tempfile
from unittest.mock import patch

import pytest

from ai_commit.git import (
    DiffResult,
    GitError,
    commit,
    get_diff_summary,
    get_recent_commits,
    get_staged_diff,
    get_unstaged_diff,
    has_staged_changes,
    is_git_repo,
    run_git,
    stage_all,
)


@pytest.fixture
def git_repo(tmp_path):
    original_dir = os.getcwd()
    os.chdir(tmp_path)
    subprocess.run(["git", "init"], capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@test.com"], capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], capture_output=True)

    with open(tmp_path / "README.md", "w") as f:
        f.write("# Test\n")

    subprocess.run(["git", "add", "."], capture_output=True)
    subprocess.run(["git", "commit", "-m", "initial commit"], capture_output=True)

    yield tmp_path
    os.chdir(original_dir)


def test_is_git_repo(git_repo):
    assert is_git_repo() is True


def test_is_not_git_repo(tmp_path):
    original_dir = os.getcwd()
    os.chdir(tmp_path)
    try:
        assert is_git_repo() is False
    finally:
        os.chdir(original_dir)


def test_has_staged_changes_false(git_repo):
    assert has_staged_changes() is False


def test_has_staged_changes_true(git_repo):
    with open(git_repo / "new.txt", "w") as f:
        f.write("new file")
    subprocess.run(["git", "add", "new.txt"], capture_output=True)
    assert has_staged_changes() is True


def test_get_staged_diff_empty(git_repo):
    diff = get_staged_diff()
    assert diff == ""


def test_get_staged_diff_with_changes(git_repo):
    with open(git_repo / "new.txt", "w") as f:
        f.write("new content")
    subprocess.run(["git", "add", "new.txt"], capture_output=True)
    diff = get_staged_diff()
    assert "new content" in diff


def test_get_unstaged_diff(git_repo):
    with open(git_repo / "README.md", "w") as f:
        f.write("# Modified\n")
    diff = get_unstaged_diff()
    assert "Modified" in diff


def test_get_diff_summary(git_repo):
    result = get_diff_summary()
    assert isinstance(result, DiffResult)
    assert result.is_empty is True


def test_stage_all(git_repo):
    with open(git_repo / "untracked.txt", "w") as f:
        f.write("untracked")
    stage_all()
    assert has_staged_changes() is True


def test_commit(git_repo):
    with open(git_repo / "file.txt", "w") as f:
        f.write("content")
    subprocess.run(["git", "add", "file.txt"], capture_output=True)
    result = commit("test: add file.txt")
    assert "file.txt" in result or "test" in result.lower()


def test_get_recent_commits(git_repo):
    output = get_recent_commits(3)
    assert "initial commit" in output


def test_run_git_invalid():
    with pytest.raises(GitError):
        run_git("status", "--nonexistent-flag")
