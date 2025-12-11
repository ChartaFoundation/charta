-- PostgreSQL schema for charta-research
-- This file contains the SQL schema definition for reference
-- The actual schema is managed by SQLAlchemy models

-- Create enum types
CREATE TYPE entity_type AS ENUM ('domain', 'capability', 'policy', 'standard', 'design', 'strategy');
CREATE TYPE mandate_type AS ENUM ('endorsed', 'unendorsed');
CREATE TYPE status_type AS ENUM ('drafting', 'consulting', 'emerging', 'core', 'contain', 'retire');

-- Main entities table
CREATE TABLE entities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    uid VARCHAR(50) UNIQUE NOT NULL,
    entity_type entity_type NOT NULL,
    title TEXT NOT NULL,
    slug VARCHAR(255),
    url VARCHAR(500) NOT NULL,
    mandate mandate_type,
    status status_type,
    lead_agency VARCHAR(255),
    description TEXT,
    definition TEXT,
    purpose TEXT,
    objectives JSONB,
    content JSONB,
    raw_html TEXT,
    crawled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_entities_uid ON entities(uid);
CREATE INDEX idx_entities_type ON entities(entity_type);
CREATE INDEX idx_entities_updated_at ON entities(updated_at);

-- Domain-specific metadata
CREATE TABLE domains (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id UUID UNIQUE NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    domain_number INTEGER
);

-- Capability-specific metadata
CREATE TABLE capabilities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id UUID UNIQUE NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    capability_number INTEGER,
    domain_id UUID REFERENCES entities(id) ON DELETE SET NULL
);

-- Policy-specific metadata
CREATE TABLE policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id UUID UNIQUE NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    policy_number VARCHAR(50),
    policy_elements JSONB
);

-- Standard-specific metadata
CREATE TABLE standards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id UUID UNIQUE NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    standard_number VARCHAR(50)
);

-- Design-specific metadata
CREATE TABLE designs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id UUID UNIQUE NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    design_number VARCHAR(50)
);

-- Strategy-specific metadata
CREATE TABLE strategies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id UUID UNIQUE NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    strategy_number VARCHAR(50)
);

-- Entity relationships
CREATE TABLE relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_entity_id UUID NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    target_entity_id UUID NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    relationship_type VARCHAR(50) NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(source_entity_id, target_entity_id, relationship_type)
);

CREATE INDEX idx_relationships_source ON relationships(source_entity_id);
CREATE INDEX idx_relationships_target ON relationships(target_entity_id);

-- Crawl logs
CREATE TABLE crawl_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source VARCHAR(50) NOT NULL,
    url VARCHAR(500) NOT NULL,
    status VARCHAR(20) NOT NULL,
    error_message TEXT,
    crawled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_crawl_logs_source ON crawl_logs(source);
CREATE INDEX idx_crawl_logs_crawled_at ON crawl_logs(crawled_at);
