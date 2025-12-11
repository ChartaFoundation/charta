# Charta Documentation

Comprehensive documentation for Charta, organised by audience and topic.

## For Developers

- **[Getting Started](getting-started.md)** - Quick start guide (to be created)
- **[Language Specification](../SPECIFICATION.md)** - Complete language reference
- **[Architecture](../ARCHITECTURE.md)** - System architecture
- **[Concepts](concepts/)** - Core language concepts
- **[Patterns](patterns/)** - Common patterns and cookbooks (to be created)
- **[Integration Guides](integration/)** - Host language integration (to be created)

## For Safety/Governance Teams

- **[Governance and Assurance](governance/)** - Governance features (to be created)
- **[Concepts: Governance](concepts/governance.md)** - Explainability, contestability, HITL
- **[Concepts: Law-as-Code](concepts/law-as-code.md)** - Regulatory integration

## For Operations

- **[Integration Guides](integration/)** - Deployment and operations (to be created)
- **[Architecture](../ARCHITECTURE.md)** - System architecture and observability

## Documentation Structure

### Concepts

Core language concepts:
- Signals, coils, and rungs
- Agents
- Governance
- Law-as-code integration

### Patterns

Common patterns and cookbooks:
- High-impact decision with mandatory human review
- LLM-based classifier with fail-safe default
- Contest window and override
- Cost cap for model calls

### Governance

Governance and assurance:
- How Charta supports explainability, contestability, HITL
- Mapping to AI assurance frameworks
- Regulatory compliance patterns

### Integration

Integration guides:
- Embedding in Rust/Go/Node/Python apps
- Talking to MCP servers
- Observability (logging, tracing, metrics)

## Examples

See [examples/](../examples/) for real-world Charta programs.

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for documentation contribution guidelines.

