#!/usr/bin/env python3
"""Data export script."""

import csv
import json
from pathlib import Path
from typing import Dict, List

import click
from sqlalchemy.orm import Session

from database.connection import get_db_session
from database.models import (
    Entity,
    EntityType,
    Domain,
    Capability,
    Policy,
    Standard,
    Design,
    Strategy,
)
from utils.logging import setup_logging

setup_logging()


def export_to_json(entities: List[Entity], output_path: Path, session: Session) -> None:
    """Export entities to JSON file."""
    data = []
    for entity in entities:
        entity_dict = {
            "uid": entity.uid,
            "entity_type": entity.entity_type.value,
            "title": entity.title,
            "url": entity.url,
            "mandate": entity.mandate.value if entity.mandate else None,
            "status": entity.status.value if entity.status else None,
            "lead_agency": entity.lead_agency,
            "description": entity.description,
            "definition": entity.definition,
            "purpose": entity.purpose,
            "objectives": entity.objectives,
            "content": entity.content,
            "crawled_at": entity.crawled_at.isoformat() if entity.crawled_at else None,
            "updated_at": entity.updated_at.isoformat() if entity.updated_at else None,
        }

        # Add type-specific metadata (relationships return single objects, not lists)
        if entity.entity_type == EntityType.DOMAIN:
            domain = session.query(Domain).filter_by(entity_id=entity.id).first()
            if domain:
                entity_dict["domain_number"] = domain.domain_number
        elif entity.entity_type == EntityType.CAPABILITY:
            cap = session.query(Capability).filter_by(entity_id=entity.id).first()
            if cap:
                entity_dict["capability_number"] = cap.capability_number
        elif entity.entity_type == EntityType.POLICY:
            pol = session.query(Policy).filter_by(entity_id=entity.id).first()
            if pol:
                entity_dict["policy_number"] = pol.policy_number
                entity_dict["policy_elements"] = pol.policy_elements
        elif entity.entity_type == EntityType.STANDARD:
            std = session.query(Standard).filter_by(entity_id=entity.id).first()
            if std:
                entity_dict["standard_number"] = std.standard_number
        elif entity.entity_type == EntityType.DESIGN:
            des = session.query(Design).filter_by(entity_id=entity.id).first()
            if des:
                entity_dict["design_number"] = des.design_number
        elif entity.entity_type == EntityType.STRATEGY:
            strat = session.query(Strategy).filter_by(entity_id=entity.id).first()
            if strat:
                entity_dict["strategy_number"] = strat.strategy_number

        data.append(entity_dict)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    click.echo(f"Exported {len(data)} entities to {output_path}")


def export_to_csv(entities: List[Entity], output_path: Path) -> None:
    """Export entities to CSV file."""
    if not entities:
        click.echo("No entities to export")
        return

    fieldnames = [
        "uid",
        "entity_type",
        "title",
        "url",
        "mandate",
        "status",
        "lead_agency",
        "description",
        "definition",
        "purpose",
        "crawled_at",
        "updated_at",
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for entity in entities:
            row = {
                "uid": entity.uid,
                "entity_type": entity.entity_type.value,
                "title": entity.title,
                "url": entity.url,
                "mandate": entity.mandate.value if entity.mandate else "",
                "status": entity.status.value if entity.status else "",
                "lead_agency": entity.lead_agency or "",
                "description": entity.description or "",
                "definition": entity.definition or "",
                "purpose": entity.purpose or "",
                "crawled_at": entity.crawled_at.isoformat() if entity.crawled_at else "",
                "updated_at": entity.updated_at.isoformat() if entity.updated_at else "",
            }
            writer.writerow(row)

    click.echo(f"Exported {len(entities)} entities to {output_path}")


@click.command()
@click.option(
    "--format",
    "export_format",
    type=click.Choice(["json", "csv"]),
    default="json",
    help="Export format",
)
@click.option(
    "--output",
    "output_path",
    type=click.Path(path_type=Path),
    required=True,
    help="Output file path",
)
@click.option(
    "--type",
    "entity_type",
    type=click.Choice(["domain", "capability", "policy", "standard", "design", "strategy"]),
    help="Filter by entity type",
)
@click.option(
    "--limit",
    type=int,
    help="Limit number of entities to export",
)
def main(export_format: str, output_path: Path, entity_type: str | None, limit: int | None) -> None:
    """
    Export entities from database to JSON or CSV.

    Examples:
        python scripts/export_data.py --format json --output aga_data.json
        python scripts/export_data.py --format csv --type capability --output capabilities.csv
    """
    click.echo("Exporting data from database...")

    with get_db_session() as session:
        query = session.query(Entity)

        # Filter by entity type if specified
        if entity_type:
            query = query.filter(Entity.entity_type == EntityType(entity_type))

        # Apply limit if specified
        if limit:
            query = query.limit(limit)

        entities = query.all()

        if not entities:
            click.echo("No entities found matching criteria")
            return

        click.echo(f"Found {len(entities)} entities")

        # Export based on format
        if export_format == "json":
            export_to_json(entities, output_path, session)
        elif export_format == "csv":
            export_to_csv(entities, output_path)
        else:
            click.echo(f"Unknown format: {export_format}", err=True)
            return

        click.echo("✓ Export completed successfully!")


if __name__ == "__main__":
    main()
