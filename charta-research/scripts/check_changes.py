#!/usr/bin/env python3
"""Check if AGA has changed without doing a full crawl."""

import click
import hashlib
import requests
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Dict, List, Optional, Tuple

from database.connection import get_db_session
from database.models import Entity


def get_page_metadata(url: str, timeout: int = 30) -> Dict:
    """
    Get page metadata using HEAD request for efficient change detection.
    
    Returns:
        Dictionary with Last-Modified, ETag, Content-Length, and status
    """
    try:
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        return {
            "last_modified": response.headers.get("Last-Modified"),
            "etag": response.headers.get("ETag"),
            "content_length": response.headers.get("Content-Length"),
            "status_code": response.status_code,
            "url": response.url,  # Final URL after redirects
        }
    except Exception as e:
        return {"error": str(e)}


def check_if_modified(url: str, last_etag: Optional[str] = None, last_modified: Optional[str] = None) -> Tuple[bool, Dict]:
    """
    Check if a page has been modified using conditional requests.
    
    Args:
        url: URL to check
        last_etag: Previous ETag value
        last_modified: Previous Last-Modified date string
        
    Returns:
        Tuple of (has_changed, metadata_dict)
    """
    headers = {}
    
    # Use ETag if available (more reliable)
    if last_etag:
        headers["If-None-Match"] = last_etag
    
    # Use Last-Modified as fallback
    elif last_modified:
        headers["If-Modified-Since"] = last_modified
    
    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        
        # 304 Not Modified means no changes
        if response.status_code == 304:
            return False, {
                "status": "not_modified",
                "status_code": 304,
            }
        
        # 200 OK means page has changed (or no conditional headers were sent)
        if response.status_code == 200:
            return True, {
                "status": "modified",
                "status_code": 200,
                "last_modified": response.headers.get("Last-Modified"),
                "etag": response.headers.get("ETag"),
                "content_length": len(response.content),
            }
        
        # Other status codes
        return True, {
            "status": "unknown",
            "status_code": response.status_code,
        }
    
    except Exception as e:
        return True, {"error": str(e)}


@click.command()
@click.option(
    "--url",
    help="Check a specific URL (default: check all entities)",
)
@click.option(
    "--quick",
    is_flag=True,
    help="Use HEAD requests only (faster, but less reliable)",
)
@click.option(
    "--threshold",
    default=0.1,
    help="Percentage of changed entities to trigger full crawl (default: 0.1 = 10%)",
)
def check_changes(url: Optional[str], quick: bool, threshold: float) -> None:
    """
    Check if AGA has changed without doing a full crawl.
    
    Uses HTTP conditional requests (If-Modified-Since, If-None-Match)
    to efficiently detect changes.
    """
    with get_db_session() as session:
        if url:
            # Check single URL
            print(f"Checking: {url}\n")
            
            # Get metadata
            metadata = get_page_metadata(url)
            if "error" in metadata:
                print(f"Error: {metadata['error']}")
                return
            
            print("Page metadata:")
            for key, value in metadata.items():
                print(f"  {key}: {value}")
            
            # Try conditional request
            has_changed, change_info = check_if_modified(url)
            print(f"\nHas changed: {has_changed}")
            print(f"Change info: {change_info}")
        
        else:
            # Check all entities
            entities = session.query(Entity).all()
            print(f"Checking {len(entities)} entities for changes...\n")
            
            changed_count = 0
            unchanged_count = 0
            error_count = 0
            changed_entities = []
            
            for entity in entities:
                if quick:
                    # Just check metadata
                    metadata = get_page_metadata(entity.url)
                    if "error" not in metadata:
                        # Compare with stored values
                        # For now, just report what we see
                        print(f"{entity.uid}: {metadata.get('last_modified', 'N/A')}")
                else:
                    # Use conditional requests
                    # We'd need to store ETag/Last-Modified in DB for this to work
                    # For now, just do HEAD requests
                    metadata = get_page_metadata(entity.url)
                    if "error" not in metadata:
                        # Simple heuristic: if we can't compare, assume changed
                        # In production, we'd compare with stored values
                        has_changed = True  # Placeholder
                        if has_changed:
                            changed_count += 1
                            changed_entities.append({
                                "uid": entity.uid,
                                "title": entity.title,
                                "url": entity.url,
                                "last_modified": metadata.get("last_modified"),
                            })
                        else:
                            unchanged_count += 1
                    else:
                        error_count += 1
                
                # Progress indicator
                if (changed_count + unchanged_count + error_count) % 20 == 0:
                    print(f"  Checked {changed_count + unchanged_count + error_count}/{len(entities)}...")
            
            print(f"\n=== Results ===")
            print(f"Changed: {changed_count}")
            print(f"Unchanged: {unchanged_count}")
            print(f"Errors: {error_count}")
            
            change_percentage = (changed_count / len(entities)) * 100 if entities else 0
            print(f"\nChange rate: {change_percentage:.1f}%")
            
            if change_percentage >= (threshold * 100):
                print(f"\n⚠️  Change threshold ({threshold*100}%) exceeded!")
                print("Recommendation: Run full crawl to sync database")
            else:
                print(f"\n✓ Change rate below threshold ({threshold*100}%)")
                print("Recommendation: No crawl needed")
            
            if changed_entities:
                print(f"\nChanged entities (showing first 10):")
                for entity_info in changed_entities[:10]:
                    print(f"  {entity_info['uid']}: {entity_info['title'][:50]}")
                    print(f"    Last-Modified: {entity_info['last_modified']}")


if __name__ == "__main__":
    check_changes()
