#!/usr/bin/env python3
"""Schedule periodic crawls to track AGA update frequency."""

import click
import schedule
import time
from datetime import datetime

from scripts.crawl_aga import main as crawl_aga


@click.command()
@click.option(
    "--interval",
    type=click.Choice(["hourly", "daily", "weekly"]),
    default="daily",
    help="How often to crawl (default: daily)",
)
@click.option(
    "--run-once",
    is_flag=True,
    help="Run once immediately instead of scheduling",
)
def schedule_crawl(interval: str, run_once: bool) -> None:
    """
    Schedule periodic crawls to track how often the AGA is updated.
    
    This allows you to:
    - Track when new entities are added
    - Detect when existing entities are updated
    - Calculate update frequency over time
    """
    if run_once:
        print("Running crawl once...")
        crawl_aga(["--full"], standalone_mode=False)
        return
    
    # Schedule based on interval
    if interval == "hourly":
        schedule.every().hour.do(lambda: crawl_aga(["--full"], standalone_mode=False))
        print("Scheduled hourly crawls")
    elif interval == "daily":
        schedule.every().day.at("02:00").do(lambda: crawl_aga(["--full"], standalone_mode=False))
        print("Scheduled daily crawls at 02:00")
    elif interval == "weekly":
        schedule.every().monday.at("02:00").do(lambda: crawl_aga(["--full"], standalone_mode=False))
        print("Scheduled weekly crawls on Mondays at 02:00")
    
    print(f"\nCrawler scheduled ({interval}). Press Ctrl+C to stop.")
    print("Next crawl will track AGA updates and changes.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\nCrawler stopped.")


if __name__ == "__main__":
    schedule_crawl()
