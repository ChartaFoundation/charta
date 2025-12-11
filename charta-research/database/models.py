"""SQLAlchemy models for charta-research database."""

import enum
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    TypeDecorator,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.types import CHAR

Base = declarative_base()

# SQLite compatibility - use JSON for both, SQLite will store as TEXT
JSONType = JSON
# For UUID, use CHAR(36) for SQLite, PGUUID for PostgreSQL
from sqlalchemy import TypeDecorator
from sqlalchemy.types import CHAR
import uuid

class GUID(TypeDecorator):
    """Platform-independent GUID type for SQLite compatibility."""
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PGUUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return str(value)
        else:
            if not isinstance(value, uuid.UUID):
                return str(uuid.UUID(value))
            return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            if not isinstance(value, uuid.UUID):
                return uuid.UUID(value)
            return value

UUIDType = GUID()


class EntityType(str, enum.Enum):
    """Entity type enumeration."""

    DOMAIN = "domain"
    CAPABILITY = "capability"
    POLICY = "policy"
    STANDARD = "standard"
    DESIGN = "design"
    STRATEGY = "strategy"


class MandateType(str, enum.Enum):
    """Mandate type enumeration."""

    ENDORSED = "endorsed"
    UNENDORSED = "unendorsed"


class StatusType(str, enum.Enum):
    """Status type enumeration."""

    DRAFTING = "drafting"
    CONSULTING = "consulting"
    EMERGING = "emerging"
    CORE = "core"
    CONTAIN = "contain"
    RETIRE = "retire"


class RelationshipType(str, enum.Enum):
    """Relationship type enumeration."""

    BELONGS_TO = "belongs_to"
    REFERENCES = "references"
    IMPLEMENTS = "implements"
    DEPENDS_ON = "depends_on"
    RELATED_TO = "related_to"


class Entity(Base):
    """Main entity table for all AGA entities."""

    __tablename__ = "entities"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    uid = Column(String(50), unique=True, nullable=False, index=True)
    entity_type = Column(Enum(EntityType), nullable=False, index=True)
    title = Column(Text, nullable=False)
    slug = Column(String(255), nullable=True)
    url = Column(String(500), nullable=False)
    mandate = Column(Enum(MandateType), nullable=True)
    status = Column(Enum(StatusType), nullable=True)
    lead_agency = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    definition = Column(Text, nullable=True)
    purpose = Column(Text, nullable=True)
    objectives = Column(JSONType, nullable=True)
    content = Column(JSONType, nullable=True)
    maturity = Column(String(50), nullable=True)  # Maturity/lifecycle state
    raw_html = Column(Text, nullable=True)
    # Change detection metadata
    etag = Column(String(255), nullable=True, index=True)  # HTTP ETag for change detection
    last_modified_header = Column(String(255), nullable=True)  # Last-Modified header value
    content_hash = Column(String(64), nullable=True)  # SHA-256 hash of content for change detection
    crawled_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    domains = relationship("Domain", back_populates="entity", uselist=False)
    capabilities = relationship(
        "Capability",
        back_populates="entity",
        uselist=False,
        foreign_keys="[Capability.entity_id]",
    )
    policies = relationship("Policy", back_populates="entity", uselist=False)
    standards = relationship("Standard", back_populates="entity", uselist=False)
    designs = relationship("Design", back_populates="entity", uselist=False)
    strategies = relationship("Strategy", back_populates="entity", uselist=False)

    # Source relationships
    source_relationships = relationship(
        "Relationship",
        foreign_keys="Relationship.source_entity_id",
        back_populates="source_entity",
    )
    target_relationships = relationship(
        "Relationship",
        foreign_keys="Relationship.target_entity_id",
        back_populates="target_entity",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Entity(uid={self.uid}, type={self.entity_type.value}, title={self.title[:50]})>"


class Domain(Base):
    """Domain-specific metadata."""

    __tablename__ = "domains"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    entity_id = Column(UUIDType, ForeignKey("entities.id"), unique=True, nullable=False)
    domain_number = Column(Integer, nullable=True)

    entity = relationship("Entity", back_populates="domains")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Domain(entity_id={self.entity_id}, number={self.domain_number})>"


class Capability(Base):
    """Capability-specific metadata."""

    __tablename__ = "capabilities"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    entity_id = Column(UUIDType, ForeignKey("entities.id"), unique=True, nullable=False)
    capability_number = Column(Integer, nullable=True)
    domain_id = Column(UUIDType, ForeignKey("entities.id"), nullable=True)

    entity = relationship(
        "Entity",
        back_populates="capabilities",
        foreign_keys=[entity_id],
        primaryjoin="Capability.entity_id == Entity.id",
    )
    domain = relationship(
        "Entity",
        foreign_keys=[domain_id],
        primaryjoin="Capability.domain_id == Entity.id",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<Capability(entity_id={self.entity_id}, number={self.capability_number})>"


class Policy(Base):
    """Policy-specific metadata."""

    __tablename__ = "policies"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    entity_id = Column(UUIDType, ForeignKey("entities.id"), unique=True, nullable=False)
    policy_number = Column(String(50), nullable=True)
    policy_elements = Column(JSONType, nullable=True)

    entity = relationship("Entity", back_populates="policies")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Policy(entity_id={self.entity_id}, number={self.policy_number})>"


class Standard(Base):
    """Standard-specific metadata."""

    __tablename__ = "standards"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    entity_id = Column(UUIDType, ForeignKey("entities.id"), unique=True, nullable=False)
    standard_number = Column(String(50), nullable=True)

    entity = relationship("Entity", back_populates="standards")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Standard(entity_id={self.entity_id}, number={self.standard_number})>"


class Design(Base):
    """Design-specific metadata."""

    __tablename__ = "designs"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    entity_id = Column(UUIDType, ForeignKey("entities.id"), unique=True, nullable=False)
    design_number = Column(String(50), nullable=True)

    entity = relationship("Entity", back_populates="designs")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Design(entity_id={self.entity_id}, number={self.design_number})>"


class Strategy(Base):
    """Strategy-specific metadata."""

    __tablename__ = "strategies"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    entity_id = Column(UUIDType, ForeignKey("entities.id"), unique=True, nullable=False)
    strategy_number = Column(String(50), nullable=True)

    entity = relationship("Entity", back_populates="strategies")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Strategy(entity_id={self.entity_id}, number={self.strategy_number})>"


class Relationship(Base):
    """Entity relationships."""

    __tablename__ = "relationships"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    source_entity_id = Column(UUIDType, ForeignKey("entities.id"), nullable=False, index=True)
    target_entity_id = Column(UUIDType, ForeignKey("entities.id"), nullable=False, index=True)
    relationship_type = Column(String(50), nullable=False)
    relationship_metadata = Column("metadata", JSONType, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    source_entity = relationship("Entity", foreign_keys=[source_entity_id], back_populates="source_relationships")
    target_entity = relationship("Entity", foreign_keys=[target_entity_id], back_populates="target_relationships")

    __table_args__ = (
        UniqueConstraint("source_entity_id", "target_entity_id", "relationship_type", name="uq_relationship"),
    )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<Relationship(source={self.source_entity_id}, target={self.target_entity_id}, "
            f"type={self.relationship_type})>"
        )


class CrawlLog(Base):
    """Crawling audit trail."""

    __tablename__ = "crawl_logs"

    id = Column(UUIDType, primary_key=True, default=uuid4)
    source = Column(String(50), nullable=False, index=True)
    url = Column(String(500), nullable=False)
    status = Column(String(20), nullable=False)
    error_message = Column(Text, nullable=True)
    crawled_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    def __repr__(self) -> str:
        """String representation."""
        return f"<CrawlLog(source={self.source}, url={self.url}, status={self.status})>"
