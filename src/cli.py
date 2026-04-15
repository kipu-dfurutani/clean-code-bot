"""CLI entry-point for Clean Code Bot.

Usage examples::

    # Full analysis + refactored code (printed to stdout)
    cleancode refactor dirty_script.py

    # Code only, written to a file
    cleancode refactor dirty_script.py --code-only -o clean_script.py

    # Validate a file without calling the LLM
    cleancode validate suspicious_file.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import click
from dotenv import load_dotenv

load_dotenv()

from .engine import ConfigError, refactor  # noqa: E402
from .sanitizer import InputValidationError, validate_and_sanitise  # noqa: E402


@click.group()
@click.version_option(version="0.1.0", prog_name="cleancode")
def cli() -> None:
    """Clean Code Bot — automated refactoring powered by LLMs."""


@cli.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--code-only",
    is_flag=True,
    default=False,
    help="Output only the refactored source code (skip analysis narrative).",
)
@click.option(
    "-o",
    "--output",
    type=click.Path(dir_okay=False),
    default=None,
    help="Write result to a file instead of stdout.",
)
def refactor_cmd(file: str, code_only: bool, output: str | None) -> None:
    """Analyse and refactor FILE following SOLID principles."""
    try:
        result = refactor(file, code_only=code_only)
    except InputValidationError as exc:
        click.secho(f"Validation error: {exc}", fg="red", err=True)
        raise SystemExit(1)
    except ConfigError as exc:
        click.secho(f"Configuration error: {exc}", fg="red", err=True)
        raise SystemExit(1)
    except Exception as exc:
        click.secho(f"LLM request failed: {exc}", fg="red", err=True)
        raise SystemExit(1)

    if output:
        Path(output).write_text(result, encoding="utf-8")
        click.secho(f"Result written to {output}", fg="green", err=True)
    else:
        click.echo(result)


@cli.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
def validate(file: str) -> None:
    """Run safety checks on FILE without calling the LLM."""
    try:
        with open(file, "rb") as fh:
            raw = fh.read()
        validate_and_sanitise(raw)
    except InputValidationError as exc:
        click.secho(f"FAIL: {exc}", fg="red", err=True)
        raise SystemExit(1)
    click.secho("PASS: file looks safe to process.", fg="green")
