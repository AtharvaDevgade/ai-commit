"""Tests for Ollama client."""

from unittest.mock import MagicMock, patch

import pytest
import requests

from ai_commit.ollama import (
    OllamaError,
    check_ollama,
    generate_message,
    list_models,
)


class TestCheckOllama:
    @patch("ai_commit.ollama.requests.get")
    def test_running(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        assert check_ollama() is True

    @patch("ai_commit.ollama.requests.get")
    def test_not_running(self, mock_get):
        mock_get.side_effect = requests.ConnectionError
        assert check_ollama() is False


class TestListModels:
    @patch("ai_commit.ollama.requests.get")
    def test_returns_models(self, mock_get):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {"models": [{"name": "llama3.1"}, {"name": "codellama"}]},
        )
        models = list_models()
        assert models == ["llama3.1", "codellama"]

    @patch("ai_commit.ollama.requests.get")
    def test_returns_empty_on_error(self, mock_get):
        mock_get.side_effect = Exception("error")
        assert list_models() == []


class TestGenerateMessage:
    @patch("ai_commit.ollama.requests.post")
    def test_generates_message(self, mock_post):
        mock_post.return_value = MagicMock(
            status_code=200,
            json=lambda: {
                "message": {"content": "feat(auth): add login endpoint"}
            },
            raise_for_status=lambda: None,
        )
        msg = generate_message("diff content", model="llama3.1")
        assert "feat" in msg
        assert "auth" in msg

    @patch("ai_commit.ollama.requests.post")
    def test_connection_error(self, mock_post):
        mock_post.side_effect = requests.ConnectionError
        with pytest.raises(OllamaError, match="Cannot connect"):
            generate_message("diff content")

    @patch("ai_commit.ollama.requests.post")
    def test_timeout_error(self, mock_post):
        mock_post.side_effect = requests.Timeout
        with pytest.raises(OllamaError, match="timed out"):
            generate_message("diff content")

    @patch("ai_commit.ollama.requests.post")
    def test_includes_context(self, mock_post):
        mock_post.return_value = MagicMock(
            json=lambda: {"message": {"content": "fix: resolve issue"}},
            raise_for_status=lambda: None,
        )
        generate_message("diff", context="this is a hotfix")
        call_args = mock_post.call_args
        user_msg = call_args[1]["json"]["messages"][1]["content"]
        assert "hotfix" in user_msg

    @patch("ai_commit.ollama.requests.post")
    def test_truncates_large_diff(self, mock_post):
        mock_post.return_value = MagicMock(
            json=lambda: {"message": {"content": "chore: update"}},
            raise_for_status=lambda: None,
        )
        large_diff = "x" * 20000
        generate_message(large_diff)
        call_args = mock_post.call_args
        user_msg = call_args[1]["json"]["messages"][1]["content"]
        assert len(user_msg) < 15000
