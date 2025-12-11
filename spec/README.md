# Charta Specification

Formal specification documents for the Charta language.

## Contents

- **`ir-schema.json`** - Intermediate Representation schema definition
- **`semantics.md`** - Small-step operational semantics (in charta-core/)
- **`type-system.md`** - Type and effect system specification (future)
- **`safety-rules.md`** - Safety and governance rules (future)

## IR Schema

The IR schema defines the machine-readable representation of Charta programs. See `ir-schema.json` for the complete JSON Schema definition.

Key components:
- Signals and coils
- Blocks and networks
- Rungs with guard trees
- Timers and checkpoints
- Agents and tools
- Events and pipelines
- Effect system

## Versioning

The IR schema is versioned. Current version: 0.1.0

Schema changes should be:
- Backward compatible when possible
- Documented in changelog
- Accompanied by migration tools if breaking

