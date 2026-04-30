"""email-triage CLI."""

from __future__ import annotations

import json

import click

from .classify import triage_email


@click.group()
def cli() -> None:
    """High-volume email triage."""


@cli.command()
@click.option("--subject", required=True)
@click.option("--from", "sender", required=True)
@click.option("--body", required=True)
@click.option("--context", default="")
def one(subject: str, sender: str, body: str, context: str) -> None:
    """Triage a single email."""
    r = triage_email(subject=subject, sender=sender, body=body, business_context=context)
    click.echo(json.dumps(r.__dict__, indent=2))


if __name__ == "__main__":
    cli()
