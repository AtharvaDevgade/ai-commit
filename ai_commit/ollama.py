"""Ollama LLM client — generates commit messages from diffs."""

import requests


SYSTEM_PROMPT = """You are a senior developer writing git commit messages.
You follow the Conventional Commits specification strictly.

Format:
<type>(<scope>): <short description>

[optional body explaining what and why, not how]

[optional footer with breaking changes or issue references]

Rules:
- Type must be one of: feat, fix, docs, style, refactor, test, chore, perf, ci, build
- Subject line max 72 characters
- Use imperative mood ("add feature" not "added feature")
- Body wraps at 72 characters
- No period at end of subject line
- Be concise but descriptive
- Focus on WHAT changed and WHY, not HOW

Examples:
feat(auth): add JWT token refresh mechanism
fix(parser): handle empty input without crash
docs(readme): add installation instructions
refactor(core): extract file operations into separate module
test(api): add edge case tests for null inputs
chore(deps): update dependencies to latest versions
perf(db): add index for frequent query pattern

Given a git diff, generate the commit message. Return ONLY the commit message, nothing else."""


def generate_message(
    diff: str,
    model: str = "llama3.1",
    host: str = "http://localhost:11434",
    context: str = "",
) -> str:
    prompt = f"Here is the git diff:\n\n```\n{diff[:8000]}\n```"

    if context:
        prompt += f"\n\nAdditional context: {context}"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_predict": 256,
        },
    }

    try:
        resp = requests.post(
            f"{host}/api/chat",
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"].strip()
    except requests.ConnectionError:
        raise OllamaError(
            "Cannot connect to Ollama. Is it running?\n"
            "Start it with: ollama serve"
        )
    except requests.Timeout:
        raise OllamaError("Ollama request timed out (60s). Try a smaller diff.")
    except Exception as e:
        raise OllamaError(f"Ollama error: {e}")


def check_ollama(host: str = "http://localhost:11434") -> bool:
    try:
        resp = requests.get(f"{host}/api/tags", timeout=5)
        return resp.status_code == 200
    except Exception:
        return False


def list_models(host: str = "http://localhost:11434") -> list[str]:
    try:
        resp = requests.get(f"{host}/api/tags", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


class OllamaError(Exception):
    pass
