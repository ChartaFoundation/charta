#!/usr/bin/env python3
"""AGA crawler CLI script."""

import click
import sys

from crawlers.aga.crawler import AGACrawler
from utils.logging import setup_logging

setup_logging()


@click.command()
@click.option(
    "--type",
    "entity_type",
    type=click.Choice(["domain", "capability", "policy", "standard", "design", "strategy"]),
    help="Entity type to crawl (if not specified, crawls all types)",
)
@click.option(
    "--full",
    "full_crawl",
    is_flag=True,
    default=False,
    help="Perform full crawl of all entity types",
)
def main(entity_type: str | None, full_crawl: bool) -> None:
    """
    Crawl the Australian Government Architecture (AGA) website.

    Extracts domains, capabilities, policies, standards, designs, and strategies
    and stores them in the database.
    """
    if full_crawl:
        entity_type = None

    click.echo(f"Starting AGA crawl (entity_type={entity_type or 'all'})...")

    try:
        crawler = AGACrawler()
        crawler.crawl(entity_type=entity_type)
        click.echo("✓ Crawl completed successfully!")
    except KeyboardInterrupt:
        click.echo("\n✗ Crawl interrupted by user", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"✗ Error during crawl: {e}", err=True)
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
