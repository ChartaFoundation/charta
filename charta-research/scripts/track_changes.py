#!/usr/bin/env python3
"""Track changes in AGA between crawl runs to determine update frequency."""

import click
import json
from datetime import datetime, timedelta
from typing import Dict, List, Set
from sqlalchemy import func

from database.connection import get_db_session
from database.models import Entity, CrawlLog


@click.command()
@click.option(
    "--compare-date",
    help="Compare current state with entities from this date (YYYY-MM-DD)",
)
@click.option(
    "--days-back",
    default=7,
    help="Compare with state from N days ago (default: 7)",
)
def track_changes(compare_date: str, days_back: int) -> None:
    """
    Track changes in AGA entities to determine update frequency.
    
    Compares current entity state with a previous crawl to identify:
    - New entities added
    - Entities that were updated
    - Entities that were removed
    """
    with get_db_session() as session:
        # Get current state
        current_entities = {e.uid: e for e in session.query(Entity).all()}
        current_uids = set(current_entities.keys())
        
        print("=== AGA Change Tracking ===\n")
        print(f"Current state: {len(current_entities)} entities")
        
        # Determine comparison date
        if compare_date:
            try:
                compare_dt = datetime.strptime(compare_date, "%Y-%m-%d")
            except ValueError:
                print(f"Invalid date format: {compare_date}. Use YYYY-MM-DD")
                return
        else:
            # Use N days ago
            compare_dt = datetime.now(datetime.timezone.utc) - timedelta(days=days_back)
        
        print(f"Comparing with state from: {compare_dt.date()}\n")
        
        # Get entities that existed at comparison date
        # (entities crawled before or on that date)
        historical_entities = (
            session.query(Entity)
            .filter(Entity.crawled_at <= compare_dt)
            .all()
        )
        historical_uids = {e.uid for e in historical_entities}
        
        # Find new entities (in current but not in historical)
        new_entities = current_uids - historical_uids
        # Find removed entities (in historical but not in current)
        removed_entities = historical_uids - current_uids
        # Find entities that existed in both
        common_entities = current_uids & historical_uids
        
        print(f"Historical state: {len(historical_entities)} entities")
        print(f"\nChanges detected:")
        print(f"  New entities: {len(new_entities)}")
        print(f"  Removed entities: {len(removed_entities)}")
        print(f"  Common entities: {len(common_entities)}")
        
        # Check for updated entities (same UID but different updated_at)
        updated_count = 0
        updated_entities = []
        
        for uid in common_entities:
            current = current_entities[uid]
            historical = next((e for e in historical_entities if e.uid == uid), None)
            
            if historical and current.updated_at and historical.updated_at:
                if current.updated_at > historical.updated_at:
                    updated_count += 1
                    updated_entities.append({
                        "uid": uid,
                        "title": current.title,
                        "type": current.entity_type.value,
                        "last_updated": current.updated_at.isoformat(),
                    })
        
        print(f"  Updated entities: {updated_count}")
        
        # Show new entities
        if new_entities:
            print(f"\nNew entities added since {compare_dt.date()}:")
            for uid in sorted(new_entities)[:10]:
                entity = current_entities[uid]
                print(f"  {uid}: {entity.title[:60]} ({entity.entity_type.value})")
                if entity.crawled_at:
                    print(f"    Added: {entity.crawled_at}")
            if len(new_entities) > 10:
                print(f"  ... and {len(new_entities) - 10} more")
        
        # Show updated entities
        if updated_entities:
            print(f"\nRecently updated entities:")
            for entity_info in sorted(updated_entities, key=lambda x: x["last_updated"], reverse=True)[:10]:
                print(f"  {entity_info['uid']}: {entity_info['title'][:60]}")
                print(f"    Updated: {entity_info['last_updated']}")
        
        # Calculate update frequency
        if len(new_entities) > 0 or updated_count > 0:
            days = (datetime.utcnow() - compare_dt).days or 1
            new_per_day = len(new_entities) / days
            updates_per_day = updated_count / days
            
            print(f"\n=== Update Frequency ===")
            print(f"Period: {days} days")
            print(f"New entities per day: {new_per_day:.2f}")
            print(f"Updates per day: {updates_per_day:.2f}")
            print(f"Total changes per day: {new_per_day + updates_per_day:.2f}")
        
        # Analyze by entity type
        print(f"\n=== Changes by Entity Type ===")
        from database.models import EntityType
        for etype in EntityType:
            new_count = sum(
                1 for uid in new_entities
                if current_entities[uid].entity_type == etype
            )
            if new_count > 0:
                print(f"  {etype.value}: {new_count} new")


if __name__ == "__main__":
    track_changes()
