#!/usr/bin/env python3
"""Analyze AGA update frequency and changes over time."""

import click
from datetime import datetime, timedelta
from sqlalchemy import func
from typing import Dict, List

from database.connection import get_db_session
from database.models import Entity, CrawlLog, Relationship


@click.command()
@click.option(
    "--days",
    default=30,
    help="Number of days to analyze (default: 30)",
)
@click.option(
    "--format",
    type=click.Choice(["summary", "detailed", "json"]),
    default="summary",
    help="Output format",
)
def analyze_updates(days: int, format: str) -> None:
    """Analyze how often the AGA is updated."""
    with get_db_session() as session:
        # Get all entities with timestamps
        entities = session.query(Entity).all()
        
        if not entities:
            print("No entities found in database.")
            return
        
        # Analyze crawl history
        crawl_logs = (
            session.query(CrawlLog)
            .order_by(CrawlLog.crawled_at.desc())
            .all()
        )
        
        # Group entities by when they were first seen
        entity_creation_dates = {}
        entity_update_dates = {}
        
        for entity in entities:
            if entity.crawled_at:
                # Find first crawl log for this entity
                first_crawl = (
                    session.query(CrawlLog)
                    .filter_by(url=entity.url, status="success")
                    .order_by(CrawlLog.crawled_at)
                    .first()
                )
                if first_crawl:
                    entity_creation_dates[entity.uid] = first_crawl.crawled_at
                else:
                    entity_creation_dates[entity.uid] = entity.crawled_at
            
            if entity.updated_at:
                entity_update_dates[entity.uid] = entity.updated_at
        
        # Calculate statistics
        if entity_creation_dates:
            creation_dates = list(entity_creation_dates.values())
            min_creation = min(creation_dates)
            max_creation = max(creation_dates)
            creation_span = (max_creation - min_creation).total_seconds() / 3600  # hours
            
            # Group by date
            entities_by_date = {}
            for uid, date in entity_creation_dates.items():
                date_key = date.date()
                if date_key not in entities_by_date:
                    entities_by_date[date_key] = []
                entities_by_date[date_key].append(uid)
        
        # Analyze crawl frequency
        if len(crawl_logs) > 1:
            crawl_intervals = []
            for i in range(len(crawl_logs) - 1):
                interval = (crawl_logs[i].crawled_at - crawl_logs[i + 1].crawled_at).total_seconds() / 3600
                crawl_intervals.append(interval)
            
            avg_interval = sum(crawl_intervals) / len(crawl_intervals) if crawl_intervals else 0
        
        # Output results
        if format == "summary":
            print("=== AGA Update Frequency Analysis ===\n")
            
            print(f"Total Entities: {len(entities)}")
            print(f"Total Crawl Logs: {len(crawl_logs)}")
            
            if crawl_logs:
                print(f"\nCrawl History:")
                print(f"  First crawl: {crawl_logs[-1].crawled_at}")
                print(f"  Last crawl: {crawl_logs[0].crawled_at}")
                if len(crawl_logs) > 1:
                    total_span = (crawl_logs[0].crawled_at - crawl_logs[-1].crawled_at).total_seconds() / 3600
                    print(f"  Total span: {total_span:.2f} hours")
                    print(f"  Average interval: {avg_interval:.2f} hours between crawls")
            
            if entity_creation_dates:
                print(f"\nEntity Creation Timeline:")
                print(f"  First entity seen: {min_creation}")
                print(f"  Last entity seen: {max_creation}")
                print(f"  Creation span: {creation_span:.2f} hours")
                
                # Show entities added per day
                print(f"\nEntities Added by Date:")
                for date_key in sorted(entities_by_date.keys()):
                    count = len(entities_by_date[date_key])
                    print(f"  {date_key}: {count} entities")
            
            # Analyze by entity type
            print(f"\nEntities by Type:")
            from database.models import EntityType
            for etype in EntityType:
                count = session.query(Entity).filter_by(entity_type=etype).count()
                if count > 0:
                    print(f"  {etype.value}: {count}")
            
            # Recent changes (if we have multiple crawl sessions)
            if len(crawl_logs) > 10:
                recent_logs = crawl_logs[:10]
                print(f"\nRecent Crawl Activity (last 10):")
                for log in recent_logs:
                    print(f"  {log.crawled_at}: {log.url[:60]} - {log.status}")
        
        elif format == "detailed":
            print("=== Detailed Update Analysis ===\n")
            
            # Show all entities with their timestamps
            print("Entities with Timestamps:")
            for entity in sorted(entities, key=lambda e: e.crawled_at or datetime.min):
                print(f"\n  {entity.uid} ({entity.entity_type.value}): {entity.title[:50]}")
                print(f"    First crawled: {entity.crawled_at}")
                print(f"    Last updated: {entity.updated_at}")
                if entity.crawled_at and entity.updated_at:
                    age = (entity.updated_at - entity.crawled_at).total_seconds() / 3600
                    print(f"    Age: {age:.2f} hours")
        
        elif format == "json":
            import json
            result = {
                "total_entities": len(entities),
                "total_crawl_logs": len(crawl_logs),
                "crawl_history": {
                    "first": crawl_logs[-1].crawled_at.isoformat() if crawl_logs else None,
                    "last": crawl_logs[0].crawled_at.isoformat() if crawl_logs else None,
                    "average_interval_hours": avg_interval if len(crawl_logs) > 1 else None,
                },
                "entities_by_date": {
                    str(k): len(v) for k, v in entities_by_date.items()
                } if entity_creation_dates else {},
            }
            print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    analyze_updates()
