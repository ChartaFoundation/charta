#!/usr/bin/env python3
"""Database setup script."""

import click
import sys

from database.connection import init_db
from utils.logging import setup_logging

setup_logging()


@click.command()
@click.option(
    "--force",
    is_flag=True,
    help="Force recreation of tables (WARNING: This will delete all data)",
)
def main(force: bool) -> None:
    """
    Initialize the database schema.

    Creates all tables defined in the database models.
    """
    click.echo("Initializing database...")

    if force:
        click.echo("WARNING: Force mode enabled - existing tables will be dropped!")
        if not click.confirm("Are you sure you want to continue?"):
            click.echo("Aborted.")
            sys.exit(1)

    try:
        init_db()
        click.echo("✓ Database initialized successfully!")
    except Exception as e:
        click.echo(f"✗ Error initializing database: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
