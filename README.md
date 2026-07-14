# ai-commit

**AI-powered git commit messages using your local Ollama LLM.**

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Ollama](https://img.shields.io/badge/LLM-Ollama-orange.svg)](https://ollama.ai)

---

## What It Does

Generates Conventional Commits from your git diffs using a **local LLM**. No cloud, no API keys, no data leaves your machine.

```bash
# Stage your changes
git add .

# Let AI write the commit message
ai-commit generate

# That's it.
```

---

## Features

| Feature | Description |
|---------|-------------|
| Local LLM | Uses Ollama — your data never leaves your machine |
| Conventional Commits | Enforces `type(scope): description` format |
| Auto-stage | `--all` flag stages everything before generating |
| Smart context | Add hints with `-m "this is a hotfix"` |
| Model picker | Choose any Ollama model with `-M codellama` |
| One-shot mode | `-y` skips confirmation and commits directly |

---

## Installation

### From Source

```bash
git clone https://github.com/atharva/ai-commit.git
cd ai-commit
pip install -e .
```

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) installed and running
- A model pulled: `ollama pull llama3.1`

---

## Usage

### Basic

```bash
git add .
ai-commit generate
```

### With Options

```bash
# Auto-stage + auto-commit (no confirmation)
ai-commit generate --all -y

# Use a specific model
ai-commit generate -M codellama

# Add context for better messages
ai-commit generate -m "this fixes the login bug from issue #42"

# Skip pre-commit hooks
ai-commit generate --no-verify
```

### Other Commands

```bash
# Check Ollama status
ai-commit status

# List available models
ai-commit models

# Show recent commits (for context)
ai-commit log
```

---

## How It Works

```
git diff --cached
       │
       ▼
  ┌──────────┐
  │ Truncate │  (max 8000 chars)
  └────┬─────┘
       │
       ▼
  ┌──────────┐
  │  Ollama  │  (local LLM with system prompt)
  │  /api    │
  └────┬─────┘
       │
       ▼
  feat(auth): add JWT token refresh
       │
       ▼
  git commit -m "..."
```

---

## System Prompt

The AI is trained via system prompt to:

- Use Conventional Commits format
- Pick correct type (`feat`, `fix`, `docs`, `refactor`, etc.)
- Keep subject under 72 characters
- Use imperative mood
- Explain WHAT and WHY, not HOW

---

## Configuration

### Default Settings

| Option | Default | Description |
|--------|---------|-------------|
| `--model` | `llama3.1` | Ollama model |
| `--host` | `http://localhost:11434` | Ollama API URL |
| `--all` | `false` | Stage all changes first |
| `-y` | `false` | Skip confirmation |

### Environment Variables

```bash
export OLLAMA_HOST=http://localhost:11434
```

---

## Testing

```bash
pip install -e ".[dev]"
pytest -v
```

---

## Example Output

```bash
$ ai-commit generate --all

Staging all changes...
Analyzing 47 lines of changes...

Generated commit message:
──────────────────────────────────────────────────
feat(auth): add JWT token refresh mechanism

Implement automatic token refresh when access token expires.
Uses refresh token stored in httpOnly cookie to obtain
new access token without requiring re-authentication.

Closes #23
──────────────────────────────────────────────────

Commit with this message? [y/N]: y
✓ Committed!
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.
