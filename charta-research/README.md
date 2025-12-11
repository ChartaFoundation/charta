# Charta Research Arm

A Python research framework for crawling and storing structured government data from multiple sources into PostgreSQL. This module supports experiments and discovery by providing tools to extract, store, and analyse government architecture, legal, and parliamentary data.

## Overview

The research arm provides:

- **Crawlers** for multiple government data sources (AGA, Austlii, Parliament)
- **Database schema** for structured storage of entities and relationships
- **Extensible architecture** for adding new data sources
- **CLI tools** for crawling, setup, and data export

## Features

- Crawl AGA (Australian Government Architecture) - domains, capabilities, policies, standards, designs, strategies
- Extract entity UIDs, relationships, and metadata
- Store structured data in PostgreSQL with full relationship mapping
- Export data to JSON/CSV formats
- Rate limiting and respectful crawling
- Comprehensive error handling and logging

## Installation

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Default uses SQLite (no configuration needed)
# For PostgreSQL, edit .env with your connection details

# Setup database
PYTHONPATH=. python scripts/setup_db.py
```

## Usage

### Crawl AGA

```bash
# Full crawl of all entity types
python scripts/crawl_aga.py --full

# Crawl specific entity type
python scripts/crawl_aga.py --type capability
python scripts/crawl_aga.py --type domain
python scripts/crawl_aga.py --type policy
python scripts/crawl_aga.py --type standard
python scripts/crawl_aga.py --type design
python scripts/crawl_aga.py --type strategy
```

### Export Data

```bash
# Export to JSON
python scripts/export_data.py --format json --output aga_data.json

# Export to CSV
python scripts/export_data.py --format csv --output aga_data.csv

# Export specific entity type
python scripts/export_data.py --format json --type capability --output capabilities.json
```

## Project Structure

```
charta-research/
├── config/              # Configuration management
├── database/           # Database models and schema
├── crawlers/           # Web crawlers for different sources
│   ├── aga/           # AGA crawler implementation
│   ├── austlii/       # Austlii crawler (future)
│   └── parliament/    # Parliament crawler (future)
├── storage/            # Data persistence layer
├── utils/              # Utility functions
├── scripts/            # CLI scripts
└── tests/              # Test suite
```

## Database Schema

The database stores:

- **Entities**: All AGA entities (domains, capabilities, policies, standards, designs, strategies)
- **Relationships**: Connections between entities
- **Type-specific metadata**: Additional data for each entity type
- **Crawl logs**: Audit trail of crawling operations

See `database/schema.sql` for full schema definition.

## Configuration

Configuration is managed through environment variables (see `.env.example`):

- `DATABASE_URL`: PostgreSQL connection string
- `CRAWLER_RATE_LIMIT`: Requests per second
- `CRAWLER_TIMEOUT`: Request timeout in seconds
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## Development

```bash
# Run tests
pytest tests/

# Format code
black charta-research/

# Type checking
mypy charta-research/
```

## Future Extensions

- Austlii crawler for legal case law and legislation
- Parliament crawler for bills, acts, and parliamentary documents
- REST API for querying stored data
- Graph visualization of entity relationships
- Change detection to track updates over time

## License

[To be determined - open source license]
