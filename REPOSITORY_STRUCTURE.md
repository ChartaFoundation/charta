# Repository Structure

This document outlines the intended structure for the Charta project across the [ChartaFoundation](https://github.com/ChartaFoundation) GitHub organisation.

## Overview

The Charta project is organised into three core repositories, with additional repositories for tooling, infrastructure, and organisational concerns.

## Core Repositories

### 1. charta-spec

**Purpose**: Language specification, formal semantics, and documentation.

**Contents**:
- Language specification (`SPECIFICATION.md`)
- Architecture documentation (`ARCHITECTURE.md`)
- Formal semantics (`charta-core/semantics.md`)
- IR schema (`spec/ir-schema.json`)
- Concept documentation (`docs/concepts/`)
- Conceptual analysis (`docs/conceptual-analysis.md`)
- Roadmap and contributing guidelines
- Design documents and RFCs

**Audience**: Language designers, implementers, users, researchers.

**Release Cycle**: Versioned with language specification changes.

### 2. charta-runtime

**Purpose**: Core implementation of the Charta language runtime.

**Contents**:
- Core language implementation (`charta-core/`)
- IR implementation (`charta-ir/`)
- VM implementation (`charta-vm/`)
- Compiler implementation (`charta-compiler/`)
- Standard library (`charta-stdlib/`)
- Agent integration (`charta-agents/`)
- Law-as-code integration (`charta-law/`)
- Bindings (`charta-bindings/`)
- MCP integration (`charta-mcp/`)
- CLI tool (`charta-cli/`)
- Tests (`tests/`)

**Audience**: Developers, implementers, contributors.

**Release Cycle**: Versioned with runtime releases.

### 3. charta-examples

**Purpose**: Example programs, use cases, and integration demonstrations.

**Contents**:
- Example programs (`examples/*.charta`)
- Example documentation (`examples/README.md`)
- Use case studies
- Integration examples
- Tutorial programs

**Audience**: Users, learners, integrators.

**Release Cycle**: Updated with new examples and use cases.

## Migration Strategy

### Current State

The project currently exists as a monorepo with all components in a single repository. This structure is suitable for early development but will be split as the project matures.

### Migration Approach

**Phase 1: Documentation Split** (Immediate)
- Move specification and documentation to `charta-spec`
- Keep implementation in monorepo for now
- Establish clear boundaries

**Phase 2: Implementation Split** (When ready)
- Move runtime components to `charta-runtime`
- Move examples to `charta-examples`
- Set up cross-repository CI/CD

**Phase 3: Tooling Split** (As needed)
- Create separate repositories for independent tools
- Maintain shared infrastructure

### Monorepo vs Multi-repo Considerations

**Advantages of Monorepo**:
- Easier cross-component refactoring
- Unified versioning
- Single CI/CD pipeline
- Simplified dependency management

**Advantages of Multi-repo**:
- Independent release cycles
- Clearer ownership boundaries
- Better for large, distributed teams
- Easier to manage permissions

**Recommendation**: Start with monorepo, split when:
- Components have independent release cycles
- Different teams maintain different components
- Repository size becomes unwieldy (>100k LOC)
- Clear boundaries are established

## Repository Dependencies

```
charta-spec (no dependencies)
    ↑
charta-runtime (depends on charta-spec for specification)
    ↑
charta-examples (depends on charta-runtime for execution)
    ↑
charta-lsp, charta-editor, charta-debug (depend on charta-runtime)
```

## Additional Technical Repositories

### Language and Tooling

1. **charta-lsp** - Language Server Protocol implementation
   - Syntax highlighting, auto-completion, error checking
   - Independent release cycle
   - IDE integration focus

2. **charta-editor** - Visual editor
   - Ladder/FBD renderer
   - Text/visual round-tripping
   - Large codebase, UI framework

3. **charta-debug** - Debugger and profiler
   - Step-through execution
   - Signal/coil inspection
   - Developer tooling

4. **charta-verify** - Formal verification tools
   - Safety property verification
   - Research focus
   - Different release cycle

### Integration and Infrastructure

5. **charta-policy** - Governance policy language
   - Declarative policy DSL
   - Own compiler
   - Different domain

6. **charta-rules-adapters** - Rules engine adapters
   - OpenFisca, Catala, Drools adapters
   - Multiple adapters, independent maintenance

7. **charta-sdk** - Host language SDKs (monorepo)
   - Rust, Go, TypeScript, Python SDKs
   - Easier maintenance, shared code

8. **charta-website** - Documentation website
   - Public docs site
   - Interactive examples
   - Different deployment

9. **charta-infra** - Infrastructure and CI/CD
   - Build pipelines
   - Release automation
   - Infrastructure as code

10. **charta-playground** - Online playground/REPL
    - Web-based tool
    - Live execution
    - Different deployment

11. **charta-monitor** - Cost/resource monitoring
    - Cost tracking
    - Resource monitoring
    - Service-based (if separate)

## Organizational Repositories

### Public Repositories

1. **charta-community** - Community management
   - Code of conduct, contributor guidelines
   - Community health dashboard
   - Recognition programs
   - Community calendar

2. **charta-marketing** - Marketing and outreach
   - Press releases, case studies
   - Media kit, brand guidelines
   - Social media content calendar

3. **charta-events** - Conference and event materials
   - Presentations, workshop materials
   - Event planning resources
   - CFP submissions

4. **charta-education** - Training and educational content
   - Course materials, tutorials
   - Certification programs
   - Educational partnerships

5. **.github** - Organization-wide templates
   - Issue/PR templates
   - Workflow templates
   - Community health files
   - Security policies

6. **charta-partners** - Public partner directory
   - Partner showcase
   - Integration partnerships
   - Technology alliances

### Private Repositories (if needed)

7. **charta-business** - Business development
   - Commercial licensing (if applicable)
   - Enterprise support materials
   - Pricing models
   - Market/competitive analysis

8. **charta-funding** - Grants and funding
   - Grant applications
   - Budget planning
   - Financial reports
   - Sponsorship materials

9. **charta-governance** - Project governance
   - Foundation bylaws
   - Decision-making process
   - Maintainer guidelines
   - IP policy

## Repository Access Strategy

### Core Repositories
- **charta-spec**: Public, read-write for maintainers
- **charta-runtime**: Public, read-write for maintainers
- **charta-examples**: Public, read-write for maintainers

### Tooling Repositories
- All public, read-write for maintainers
- Community contributions welcome

### Organizational Repositories
- **Public**: community, marketing, events, education, partners, .github
- **Private**: business, funding, governance (if sensitive)

## Repository README Templates

### charta-spec/README.md Template

```markdown
# Charta Language Specification

This repository contains the formal specification, architecture documentation, and conceptual analysis for the Charta language.

## Contents

- [Language Specification](SPECIFICATION.md)
- [Architecture](ARCHITECTURE.md)
- [Formal Semantics](charta-core/semantics.md)
- [IR Schema](spec/ir-schema.json)
- [Concept Documentation](docs/concepts/)
- [Conceptual Analysis](docs/conceptual-analysis.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on contributing to the specification.
```

### charta-runtime/README.md Template

```markdown
# Charta Runtime

This repository contains the core implementation of the Charta language runtime, including the VM, compiler, standard library, and integrations.

## Components

- **charta-core**: Core language implementation
- **charta-ir**: Intermediate Representation
- **charta-vm**: Virtual Machine
- **charta-compiler**: Compiler (textual syntax to IR)
- **charta-stdlib**: Standard library
- **charta-agents**: Agent integration
- **charta-law**: Law-as-code integration
- **charta-mcp**: MCP integration
- **charta-cli**: Command-line interface

## Building

[Build instructions]

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.
```

### charta-examples/README.md Template

```markdown
# Charta Examples

This repository contains example Charta programs, use cases, and integration demonstrations.

## Examples

- [Example 1](examples/example1.charta)
- [Example 2](examples/example2.charta)

## Contributing

We welcome example contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
```

## Next Steps

1. Document subsystem priorities (see `docs/subsystems/`)
2. Create migration scripts for repository split
3. Set up cross-repository CI/CD
4. Establish repository ownership and maintainer teams
5. Create repository-specific contribution guidelines

