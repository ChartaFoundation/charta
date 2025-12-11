#!/usr/bin/env python3
"""
Smart crawl strategy: Check for changes first, then crawl only if needed.

This implements a two-phase approach:
1. Quick change detection using HTTP conditional requests
2. Full crawl only if changes detected or periodic refresh needed
"""

import click
import hashlib
import logging
import requests
import sys
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Dict, List, Optional

from database.connection import get_db_session
from database.models import Entity
from scripts.crawl_aga import main as crawl_aga

# Configure logging for automation
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/smart_crawl.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def check_entity_changed(entity: Entity, timeout: int = 10) -> tuple[bool, Dict]:
    """
    Check if an entity's page has changed using HTTP conditional requests.
    
    Returns:
        (has_changed, metadata_dict)
    """
    headers = {}
    
    # Use ETag if available (most reliable)
    if entity.etag:
        headers["If-None-Match"] = entity.etag
    
    # Use Last-Modified as fallback
    elif entity.last_modified_header:
        headers["If-Modified-Since"] = entity.last_modified_header
    
    try:
        response = requests.get(
            entity.url,
            headers=headers,
            timeout=timeout,
            allow_redirects=True,
        )
        
        # 304 Not Modified = no changes
        if response.status_code == 304:
            return False, {
                "status": "not_modified",
                "method": "conditional",
            }
        
        # 200 OK = page has changed (or no conditional headers)
        if response.status_code == 200:
            # Extract new metadata
            new_etag = response.headers.get("ETag")
            new_last_modified = response.headers.get("Last-Modified")
            
            # Calculate content hash
            content_hash = hashlib.sha256(response.content).hexdigest()
            
            # Compare with stored hash if available
            if entity.content_hash and entity.content_hash == content_hash:
                return False, {
                    "status": "not_modified",
                    "method": "content_hash",
                }
            
            return True, {
                "status": "modified",
                "etag": new_etag,
                "last_modified": new_last_modified,
                "content_hash": content_hash,
                "content_length": len(response.content),
            }
        
        # Other status codes - assume changed to be safe
        return True, {
            "status": "unknown",
            "status_code": response.status_code,
        }
    
    except Exception as e:
        # On error, assume changed to be safe
        return True, {"error": str(e)}


@click.command()
@click.option(
    "--force",
    is_flag=True,
    help="Force full crawl regardless of change detection",
)
@click.option(
    "--threshold",
    default=0.05,
    help="Percentage of changed entities to trigger full crawl (default: 0.05 = 5%)",
)
@click.option(
    "--max-age-days",
    default=30,
    help="Maximum age in days before forcing a crawl even if no changes (default: 30)",
)
@click.option(
    "--check-only",
    is_flag=True,
    help="Only check for changes, don't crawl",
)
def smart_crawl(force: bool, threshold: float, max_age_days: int, check_only: bool) -> None:
    """Smart crawl with logging for automation."""
    logger.info("Starting smart crawl check...")
    """
    Smart crawl: Check for changes first, crawl only if needed.
    
    Strategy:
    1. Check all entities for changes using HTTP conditional requests
    2. If change rate exceeds threshold OR max age reached, do full crawl
    3. Otherwise, skip crawl to save resources
    """
    with get_db_session() as session:
        entities = session.query(Entity).all()
        
        if not entities:
            print("No entities in database. Running initial crawl...")
            if not check_only:
                crawl_aga(["--full"], standalone_mode=False)
            return
        
        print(f"Checking {len(entities)} entities for changes...\n")
        
        # Check when last full crawl was done
        oldest_crawl = min((e.crawled_at for e in entities if e.crawled_at), default=None)
        if oldest_crawl:
            age_days = (datetime.now(datetime.timezone.utc) - oldest_crawl).days
            print(f"Last crawl: {oldest_crawl.date()} ({age_days} days ago)")
        else:
            age_days = 999
            print("Last crawl: Unknown")
        
        # Check if we need to force crawl due to age
        force_due_to_age = age_days >= max_age_days
        
        if force_due_to_age:
            print(f"⚠️  Max age ({max_age_days} days) exceeded. Crawl recommended.\n")
        
        if force:
            print("Force flag set. Running full crawl...\n")
            if not check_only:
                crawl_aga(["--full"], standalone_mode=False)
            return
        
        # Check each entity for changes
        changed_count = 0
        unchanged_count = 0
        error_count = 0
        changed_entities = []
        
        for i, entity in enumerate(entities, 1):
            has_changed, change_info = check_entity_changed(entity)
            
            if "error" in change_info:
                error_count += 1
            elif has_changed:
                changed_count += 1
                changed_entities.append({
                    "uid": entity.uid,
                    "title": entity.title,
                    "url": entity.url,
                    "change_info": change_info,
                })
            else:
                unchanged_count += 1
            
            # Progress indicator
            if i % 20 == 0:
                print(f"  Checked {i}/{len(entities)}... ({changed_count} changed, {unchanged_count} unchanged)")
        
        print(f"\n=== Change Detection Results ===")
        print(f"Changed: {changed_count}")
        print(f"Unchanged: {unchanged_count}")
        print(f"Errors: {error_count}")
        
        change_percentage = (changed_count / len(entities)) * 100 if entities else 0
        print(f"\nChange rate: {change_percentage:.1f}%")
        print(f"Threshold: {threshold * 100}%")
        
        # Decision logic
        should_crawl = False
        reason = ""
        
        if force_due_to_age:
            should_crawl = True
            reason = f"Max age ({max_age_days} days) exceeded"
        elif change_percentage >= (threshold * 100):
            should_crawl = True
            reason = f"Change rate ({change_percentage:.1f}%) exceeds threshold ({threshold*100}%)"
        elif error_count > len(entities) * 0.1:  # More than 10% errors
            should_crawl = True
            reason = f"High error rate ({error_count} errors)"
        else:
            should_crawl = False
            reason = "No significant changes detected"
        
        print(f"\n=== Decision ===")
        print(f"Should crawl: {should_crawl}")
        print(f"Reason: {reason}")
        
        if changed_entities:
            print(f"\nChanged entities (showing first 10):")
            for entity_info in changed_entities[:10]:
                print(f"  {entity_info['uid']}: {entity_info['title'][:50]}")
        
        if should_crawl and not check_only:
            logger.info(f"Starting full crawl (reason: {reason})")
            print(f"\n🚀 Starting full crawl...")
            try:
                crawl_aga(["--full"], standalone_mode=False)
                logger.info("Full crawl completed successfully")
            except Exception as e:
                logger.error(f"Full crawl failed: {e}", exc_info=True)
                raise
        elif check_only:
            logger.info(f"Check-only mode: {reason}")
            print(f"\n(Check-only mode: not crawling)")
        else:
            logger.info(f"No crawl needed: {reason}")
            print(f"\n✓ No crawl needed. Database is up to date.")


if __name__ == "__main__":
    smart_crawl()
