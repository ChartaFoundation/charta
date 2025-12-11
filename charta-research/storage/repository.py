"""Repository pattern for database operations."""

import logging
from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from database.connection import get_db_session
from database.models import (
    Capability,
    CrawlLog,
    Design,
    Domain,
    Entity,
    EntityType,
    Policy,
    Relationship,
    Standard,
    Strategy,
)

logger = logging.getLogger(__name__)


class Repository:
    """Repository for database operations."""

    def __init__(self, session: Optional[Session] = None):
        """
        Initialize repository.

        Args:
            session: Optional database session (creates new one if not provided)
        """
        self._session = session
        self._own_session = session is None

    def __enter__(self):
        """Context manager entry."""
        if self._own_session:
            # Get the session context manager and enter it
            self._session_cm = get_db_session()
            self._session = self._session_cm.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self._own_session and self._session:
            # Commit before exiting
            try:
                if exc_type is None:
                    self._session.commit()
                else:
                    self._session.rollback()
            except Exception:
                if self._session:
                    self._session.rollback()
            finally:
                if hasattr(self, '_session_cm'):
                    self._session_cm.__exit__(exc_type, exc_val, exc_tb)

    def save_entity(self, entity_data: Dict) -> Entity:
        """
        Save or update entity.

        Args:
            entity_data: Entity data dictionary

        Returns:
            Saved Entity object
        """
        if not self._session:
            raise RuntimeError("No database session available")

        # Separate entity fields from type-specific metadata
        # Ensure title is not None (use slug as fallback)
        title = entity_data.get("title") or entity_data.get("slug") or "Unknown"
        
        entity_fields = {
            "uid": entity_data["uid"],
            "entity_type": entity_data["entity_type"],
            "title": title,
            "slug": entity_data.get("slug"),
            "url": entity_data.get("url", ""),
            "mandate": entity_data.get("mandate"),
            "status": entity_data.get("status"),
            "lead_agency": entity_data.get("lead_agency"),
            "description": entity_data.get("description"),
            "definition": entity_data.get("definition"),
            "purpose": entity_data.get("purpose"),
            "objectives": entity_data.get("objectives"),
            "content": entity_data.get("content"),
            "maturity": entity_data.get("maturity"),
            # Change detection metadata
            "etag": entity_data.get("etag"),
            "last_modified_header": entity_data.get("last_modified_header"),
            "content_hash": entity_data.get("content_hash"),
        }

        # Check if entity exists
        existing = self._session.query(Entity).filter_by(uid=entity_data["uid"]).first()

        if existing:
            # Update existing entity - update all fields, including None values for optional fields
            # Track if anything actually changed
            changed = False
            for key, value in entity_fields.items():
                if hasattr(existing, key):
                    old_value = getattr(existing, key)
                    # Only update if value is not None, or if it's explicitly None and we want to clear it
                    # For now, always update to ensure metadata is preserved
                    if old_value != value:
                        changed = True
                    setattr(existing, key, value)
            # Update timestamp if entity was modified
            if changed:
                existing.updated_at = datetime.now(datetime.timezone.utc)
            entity = existing
        else:
            # Create new entity (only with entity fields, not type-specific metadata)
            entity = Entity(**entity_fields)
            entity.crawled_at = datetime.now(datetime.timezone.utc)
            entity.updated_at = datetime.now(datetime.timezone.utc)
            self._session.add(entity)

        # Flush to ensure entity is in session before saving type-specific metadata
        self._session.flush()

        # Save type-specific metadata
        entity_type = entity_data.get("entity_type")
        if entity_type == EntityType.DOMAIN:
            self._save_domain_metadata(entity.id, entity_data)
        elif entity_type == EntityType.CAPABILITY:
            self._save_capability_metadata(entity.id, entity_data)
        elif entity_type == EntityType.POLICY:
            self._save_policy_metadata(entity.id, entity_data)
        elif entity_type == EntityType.STANDARD:
            self._save_standard_metadata(entity.id, entity_data)
        elif entity_type == EntityType.DESIGN:
            self._save_design_metadata(entity.id, entity_data)
        elif entity_type == EntityType.STRATEGY:
            self._save_strategy_metadata(entity.id, entity_data)

        return entity

    def _save_domain_metadata(self, entity_id: UUID, entity_data: Dict) -> None:
        """Save domain-specific metadata."""
        domain = self._session.query(Domain).filter_by(entity_id=entity_id).first()
        if domain:
            if "domain_number" in entity_data:
                domain.domain_number = entity_data["domain_number"]
        else:
            domain = Domain(
                entity_id=entity_id,
                domain_number=entity_data.get("domain_number"),
            )
            self._session.add(domain)

    def _save_capability_metadata(self, entity_id: UUID, entity_data: Dict) -> None:
        """Save capability-specific metadata."""
        capability = self._session.query(Capability).filter_by(entity_id=entity_id).first()
        if capability:
            if "capability_number" in entity_data:
                capability.capability_number = entity_data.get("capability_number")
            if "domain_id" in entity_data:
                capability.domain_id = entity_data.get("domain_id")
        else:
            # Find domain entity if domain_uid is provided
            domain_id = None
            if "domain_uid" in entity_data:
                domain_entity = self._session.query(Entity).filter_by(uid=entity_data["domain_uid"]).first()
                if domain_entity:
                    domain_id = domain_entity.id

            capability = Capability(
                entity_id=entity_id,
                capability_number=entity_data.get("capability_number"),
                domain_id=domain_id,
            )
            self._session.add(capability)

    def _save_policy_metadata(self, entity_id: UUID, entity_data: Dict) -> None:
        """Save policy-specific metadata."""
        policy = self._session.query(Policy).filter_by(entity_id=entity_id).first()
        if policy:
            if "policy_number" in entity_data:
                policy.policy_number = entity_data.get("policy_number")
            if "policy_elements" in entity_data:
                policy.policy_elements = entity_data.get("policy_elements")
        else:
            policy = Policy(
                entity_id=entity_id,
                policy_number=entity_data.get("policy_number"),
                policy_elements=entity_data.get("policy_elements"),
            )
            self._session.add(policy)

    def _save_standard_metadata(self, entity_id: UUID, entity_data: Dict) -> None:
        """Save standard-specific metadata."""
        standard = self._session.query(Standard).filter_by(entity_id=entity_id).first()
        if standard:
            if "standard_number" in entity_data:
                standard.standard_number = entity_data.get("standard_number")
        else:
            standard = Standard(
                entity_id=entity_id,
                standard_number=entity_data.get("standard_number"),
            )
            self._session.add(standard)

    def _save_design_metadata(self, entity_id: UUID, entity_data: Dict) -> None:
        """Save design-specific metadata."""
        design = self._session.query(Design).filter_by(entity_id=entity_id).first()
        if design:
            if "design_number" in entity_data:
                design.design_number = entity_data.get("design_number")
        else:
            design = Design(
                entity_id=entity_id,
                design_number=entity_data.get("design_number"),
            )
            self._session.add(design)

    def _save_strategy_metadata(self, entity_id: UUID, entity_data: Dict) -> None:
        """Save strategy-specific metadata."""
        strategy = self._session.query(Strategy).filter_by(entity_id=entity_id).first()
        if strategy:
            if "strategy_number" in entity_data:
                strategy.strategy_number = entity_data.get("strategy_number")
        else:
            strategy = Strategy(
                entity_id=entity_id,
                strategy_number=entity_data.get("strategy_number"),
            )
            self._session.add(strategy)

    def get_entity_by_uid(self, uid: str) -> Optional[Entity]:
        """
        Get entity by UID.

        Args:
            uid: Entity UID

        Returns:
            Entity object or None
        """
        if not self._session:
            raise RuntimeError("No database session available")
        return self._session.query(Entity).filter_by(uid=uid).first()

    def create_relationship(
        self,
        source_uid: str,
        target_uid: str,
        relationship_type: str,
        metadata: Optional[Dict] = None,
    ) -> Relationship:
        """
        Create entity relationship.

        Args:
            source_uid: Source entity UID
            target_uid: Target entity UID
            relationship_type: Type of relationship
            metadata: Optional relationship metadata

        Returns:
            Relationship object
        """
        if not self._session:
            raise RuntimeError("No database session available")

        source_entity = self.get_entity_by_uid(source_uid)
        target_entity = self.get_entity_by_uid(target_uid)

        if not source_entity:
            # Source entity might not exist yet - log warning but continue
            # (relationships will be created when both entities exist)
            logger.warning(f"Source entity not found for relationship: {source_uid}")
            return None
        if not target_entity:
            # Target entity might not exist yet - log warning but continue
            logger.warning(f"Target entity not found for relationship: {target_uid}")
            return None

        # Check if relationship already exists
        existing = (
            self._session.query(Relationship)
            .filter_by(
                source_entity_id=source_entity.id,
                target_entity_id=target_entity.id,
                relationship_type=relationship_type,
            )
            .first()
        )

        if existing:
            if metadata:
                existing.relationship_metadata = metadata
            return existing

        relationship = Relationship(
            source_entity_id=source_entity.id,
            target_entity_id=target_entity.id,
            relationship_type=relationship_type,
            relationship_metadata=metadata,
        )
        self._session.add(relationship)
        return relationship

    def get_related_entities(self, entity_uid: str, relationship_type: Optional[str] = None) -> List[Entity]:
        """
        Get related entities.

        Args:
            entity_uid: Entity UID
            relationship_type: Optional relationship type filter

        Returns:
            List of related entities
        """
        if not self._session:
            raise RuntimeError("No database session available")

        entity = self.get_entity_by_uid(entity_uid)
        if not entity:
            return []

        query = self._session.query(Entity).join(
            Relationship,
            (Relationship.target_entity_id == Entity.id) & (Relationship.source_entity_id == entity.id),
        )

        if relationship_type:
            query = query.filter(Relationship.relationship_type == relationship_type)

        return query.all()

    def log_crawl(self, source: str, url: str, status: str, error_message: Optional[str] = None) -> None:
        """
        Log crawl operation.

        Args:
            source: Data source name
            url: Crawled URL
            status: Crawl status (success, error, skipped)
            error_message: Optional error message
        """
        if not self._session:
            raise RuntimeError("No database session available")

        log_entry = CrawlLog(
            source=source,
            url=url,
            status=status,
            error_message=error_message,
        )
        self._session.add(log_entry)
