#!/usr/bin/env python3
"""Add change detection columns to Entity table."""

import click
from sqlalchemy import text, inspect as sqlalchemy_inspect

# Import engine directly from connection module
import database.connection as db_connection


@click.command()
def migrate() -> None:
    """Add change detection columns to entities table."""
    engine = db_connection.engine
    
    with engine.connect() as conn:
        # Check if columns already exist
        inspector = sqlalchemy_inspect(engine)
        columns = [col['name'] for col in inspector.get_columns('entities')]
        
        if 'etag' in columns:
            print("Columns already exist. Skipping migration.")
            return
        
        print("Adding change detection columns to entities table...")
        
        # Add columns
        conn.execute(text("ALTER TABLE entities ADD COLUMN etag VARCHAR(255)"))
        conn.execute(text("ALTER TABLE entities ADD COLUMN last_modified_header VARCHAR(255)"))
        conn.execute(text("ALTER TABLE entities ADD COLUMN content_hash VARCHAR(64)"))
        
        # Add index on etag for faster lookups
        try:
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_entities_etag ON entities(etag)"))
        except Exception:
            # Index might already exist or SQLite might not support IF NOT EXISTS
            pass
        
        conn.commit()
        print("✓ Migration complete!")


if __name__ == "__main__":
    migrate()
