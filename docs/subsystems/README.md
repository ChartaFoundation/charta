# Charta Subsystems

This directory documents additional subsystems and tools that extend the core Charta language and runtime.

## Overview

Beyond the core language implementation (charta-runtime), Charta requires various supporting subsystems for development, tooling, integration, and ecosystem growth. This directory documents each subsystem, its purpose, priority, dependencies, and implementation considerations.

## Subsystem Categories

### Language and Tooling
- [Language Server Protocol (LSP)](lsp.md)
- [Visual Editor](editor.md)
- [Debugger and Profiler](debug.md)
- [Formal Verification Tools](verify.md)

### Integration and Infrastructure
- [Governance Policy Language](policy.md)
- [Rules Engine Adapters](rules-adapters.md)
- [Host Language SDKs](sdk.md)
- [MCP Integration Layer](mcp.md)
- [Cost and Resource Monitoring](monitor.md)

### Developer Experience
- [CLI Tool](cli.md)
- [Playground/REPL](playground.md)
- [Documentation Website](website.md)
- [CI/CD and Infrastructure](infra.md)

## Prioritization Framework

Subsystems are prioritised based on:

1. **Core Functionality Dependencies**: Required for basic functionality
2. **User Value**: Impact on developer experience and adoption
3. **Implementation Complexity**: Effort required to build
4. **Community Needs**: Demand from users and contributors

### Priority Levels

- **P0 (Critical)**: Required for MVP or core functionality
- **P1 (High)**: Significant user value, should be built early
- **P2 (Medium)**: Important but can wait for later phases
- **P3 (Low)**: Nice to have, can be deferred

## Implementation Phases

### Phase 1: Core Foundation
- CLI Tool (P0)
- MCP Integration (P0)
- Basic Testing Infrastructure (P0)

### Phase 2: Developer Experience
- LSP (P1)
- Debugger (P1)
- Documentation Website (P1)

### Phase 3: Advanced Tooling
- Visual Editor (P2)
- Playground (P2)
- Formal Verification (P2)

### Phase 4: Ecosystem
- SDKs (P1)
- Rules Adapters (P1)
- Policy Language (P2)
- Monitoring (P2)

## Repository Strategy

Each subsystem is evaluated for whether it should be:
- Part of `charta-runtime` (tightly coupled, shared release)
- Separate repository (independent release, different team)

See [REPOSITORY_STRUCTURE.md](../../REPOSITORY_STRUCTURE.md) for details.

## Contributing

When proposing a new subsystem:
1. Create a document in this directory
2. Define purpose, scope, and dependencies
3. Assess priority and implementation complexity
4. Propose repository location (runtime vs separate)
5. Update this README

