# Rules Engine Adapters

## Overview

Adapters for integrating existing rules-as-code engines (OpenFisca, Catala, Drools, etc.) with Charta programs.

## Purpose

Enable Charta programs to leverage existing rules-as-code implementations and legal computation engines.

## Features

- **OpenFisca Adapter**: Integration with OpenFisca tax/benefit rules
- **Catala Adapter**: Integration with Catala legal language
- **Drools Adapter**: Integration with Drools business rules
- **Custom Adapters**: Framework for building custom adapters
- **Schema Translation**: Convert between Charta and engine formats

## Priority

**P1 (High)** - Important for law-as-code integration use cases.

## Dependencies

- `charta-runtime` (for block integration)
- Target rules engines (OpenFisca, Catala, Drools)

## Repository

**Separate Repository**: `charta-rules-adapters`

**Rationale**: Multiple adapters, independent maintenance, different teams may maintain different adapters.

## Implementation Considerations

### Adapter Architecture

Each adapter provides:
- **Block Implementation**: Charta block that calls the rules engine
- **Schema Mapper**: Convert Charta types to engine types
- **Result Mapper**: Convert engine results to Charta types
- **Error Handler**: Handle engine errors gracefully

### Example Adapter Structure

```
charta-rules-adapters/
├── openfisca/
│   ├── adapter.rs
│   ├── schema_mapper.rs
│   └── tests/
├── catala/
│   ├── adapter.rs
│   └── tests/
└── drools/
    ├── adapter.rs
    └── tests/
```

## Success Criteria

- Can call OpenFisca rules from Charta programs
- Can call Catala programs from Charta
- Adapters handle errors gracefully
- Performance is acceptable for production use

## Future Enhancements

- More rules engine adapters
- Bidirectional integration
- Performance optimizations
- Caching layer

