# Host Language SDKs

## Overview

Software Development Kits (SDKs) for embedding and interacting with Charta from various host languages.

## Purpose

Enable developers to use Charta from their preferred programming language and integrate Charta programs into existing applications.

## Features

- **Rust SDK**: Native Rust bindings
- **Go SDK**: Go bindings
- **TypeScript/Node SDK**: JavaScript/TypeScript bindings (WASM)
- **Python SDK**: Python bindings
- **API Consistency**: Consistent API across languages
- **Documentation**: Language-specific documentation and examples

## Priority

**P1 (High)** - Critical for adoption and integration.

## Dependencies

- `charta-runtime` (core implementation)
- Language-specific FFI/WASM bindings

## Repository

**Monorepo Recommended**: `charta-sdk`

**Rationale**: Easier maintenance, shared code, can split later if needed.

## Implementation Considerations

### Technology Stack

- **Rust SDK**: Direct integration with runtime
- **Go SDK**: CGO bindings or gRPC
- **TypeScript SDK**: WASM compilation of runtime
- **Python SDK**: PyO3 (Rust) or ctypes (C)

### Architecture

```
SDK Monorepo
├── shared/ (common code, types)
├── rust/
│   ├── charta-sdk/
│   └── examples/
├── go/
│   ├── charta-sdk/
│   └── examples/
├── typescript/
│   ├── charta-sdk/
│   └── examples/
└── python/
    ├── charta-sdk/
    └── examples/
```

### API Design

Consistent API across languages:
- `compile(source: string) -> Program`
- `execute(program: Program, inputs: Map) -> Outputs`
- `validate(program: Program) -> ValidationResult`

## Success Criteria

- Can compile and execute Charta from each language
- APIs are consistent across languages
- Good documentation and examples
- Performance is acceptable

## Future Enhancements

- More languages (Java, C#, etc.)
- Async/await support
- Streaming execution
- Language-specific idioms

