"""Tests for CLI."""

import os
import subprocess
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from ai_commit.cli import main


@pytest.fixture
def runner():
    return CliRunner()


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
    subprocess.run(["git", "commit", "-m", "init"], capture_output=True)
    yield tmp_path
    os.chdir(original_dir)


def test_version(runner):
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "1.0.0" in result.output


def test_status_works_outside_repo(runner, tmp_path):
    os.chdir(tmp_path)
    result = runner.invoke(main, ["status"])
    assert result.exit_code in (0, 1)


def test_status_ollama_down(runner, git_repo):
    with patch("ai_commit.cli.check_ollama", return_value=False):
        result = runner.invoke(main, ["status"])
        assert "not reachable" in result.output


def test_log(runner, git_repo):
    result = runner.invoke(main, ["log"])
    assert result.exit_code == 0
    assert "init" in result.output


def test_models_ollama_down(runner, git_repo):
    with patch("ai_commit.cli.check_ollama", return_value=False):
        result = runner.invoke(main, ["models"])
        assert result.exit_code == 1
