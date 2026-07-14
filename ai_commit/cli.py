"""CLI entry point — ai-commit command."""

import sys

import click

from ai_commit import __version__
from ai_commit.git import (
    DiffResult,
    GitError,
    commit,
    get_diff_summary,
    get_recent_commits,
    get_staged_diff,
    has_staged_changes,
    is_git_repo,
    stage_all,
)
from ai_commit.ollama import (
    OllamaError,
    check_ollama,
    generate_message,
    list_models,
)


@click.group()
@click.version_option(__version__, prog_name="ai-commit")
def main():
    """AI-powered git commit messages using local Ollama LLM."""
    pass


@main.command()
@click.option("-m", "--message", help="Extra context to guide the AI")
@click.option("-M", "--model", default="llama3.1", help="Ollama model to use")
@click.option("--host", default="http://localhost:11434", help="Ollama host URL")
@click.option("-a", "--all", "stage_all_first", is_flag=True, help="Stage all changes first")
@click.option("--no-verify", is_flag=True, help="Skip pre-commit hooks")
@click.option("-y", "--yes", is_flag=True, help="Skip confirmation, commit directly")
def generate(message, model, host, stage_all_first, no_verify, yes):
    """Generate a commit message from staged changes."""
    if not is_git_repo():
        click.echo("Error: Not a git repository", err=True)
        sys.exit(1)

    if not check_ollama(host):
        click.echo("Error: Ollama is not running", err=True)
        click.echo("Start it with: ollama serve", err=True)
        sys.exit(1)

    if stage_all_first:
        click.echo("Staging all changes...")
        stage_all()

    if not has_staged_changes():
        click.echo("No staged changes. Use 'git add' first or pass --all.", err=True)
        sys.exit(1)

    diff = get_staged_diff()
    diff_lines = len(diff.strip().split("\n"))
    click.echo(f"Analyzing {diff_lines} lines of changes...")

    try:
        commit_msg = generate_message(diff=diff, model=model, host=host, context=message or "")
    except OllamaError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    click.echo()
    click.echo(click.style("Generated commit message:", bold=True))
    click.echo(click.style("─" * 50, dim=True))
    click.echo(commit_msg)
    click.echo(click.style("─" * 50, dim=True))
    click.echo()

    if not yes:
        if not click.confirm("Commit with this message?"):
            click.echo("Aborted.")
            sys.exit(0)

    try:
        cmd = ["commit", "-m", commit_msg]
        if no_verify:
            cmd.append("--no-verify")
        from ai_commit.git import run_git
        run_git(*cmd)
        click.echo(click.style("✓ Committed!", fg="green", bold=True))
    except GitError as e:
        click.echo(f"Commit failed: {e}", err=True)
        sys.exit(1)


@main.command()
@click.option("-n", "--count", default=5, help="Number of recent commits to show")
def log(count):
    """Show recent commit messages (for context)."""
    if not is_git_repo():
        click.echo("Error: Not a git repository", err=True)
        sys.exit(1)

    output = get_recent_commits(count)
    if output:
        click.echo(click.style("Recent commits:", bold=True))
        click.echo(output)
    else:
        click.echo("No commits yet.")


@main.command()
@click.option("--host", default="http://localhost:11434", help="Ollama host URL")
def models(host):
    """List available Ollama models."""
    if not check_ollama(host):
        click.echo("Error: Ollama is not running", err=True)
        click.echo("Start it with: ollama serve", err=True)
        sys.exit(1)

    model_list = list_models(host)
    if model_list:
        click.echo(click.style("Available models:", bold=True))
        for m in model_list:
            click.echo(f"  • {m}")
    else:
        click.echo("No models found.")


@main.command()
@click.option("--host", default="http://localhost:11434", help="Ollama host URL")
def status(host):
    """Check Ollama connection status."""
    if check_ollama(host):
        click.echo(click.style("✓ Ollama is running", fg="green"))
        models = list_models(host)
        if models:
            click.echo(f"  Models: {', '.join(models)}")
    else:
        click.echo(click.style("✗ Ollama is not reachable", fg="red"))
        click.echo(f"  Host: {host}")


if __name__ == "__main__":
    main()
