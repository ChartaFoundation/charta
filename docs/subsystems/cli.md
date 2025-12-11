# CLI Tool

## Overview

Command-line interface for Charta, providing compile, run, test, and inspection commands.

## Purpose

Enable developers to work with Charta programs from the command line and integrate into build pipelines.

## Features

- **Compile**: Compile Charta programs to IR
- **Run**: Execute Charta programs
- **Test**: Run test suites
- **Validate**: Validate program syntax and semantics
- **Inspect**: Inspect IR, signals, coils
- **Format**: Format Charta source code

## Priority

**P0 (Critical)** - Required for basic development workflow.

## Dependencies

- `charta-runtime` (all functionality)

## Repository

**Part of charta-runtime**: `charta-cli/` subdirectory

**Rationale**: Core tooling, shared release cycle, tightly coupled to runtime.

## Implementation Considerations

### Command Structure

```bash
charta compile <file> [options]
charta run <file> [options]
charta test [options]
charta validate <file>
charta inspect <ir-file>
charta format <file>
```

### Architecture

```
CLI
├── Command Parser
├── Compile Command
├── Run Command
├── Test Command
├── Validate Command
└── Inspect Command
```

## Success Criteria

- All core commands work
- Good error messages
- Fast execution
- Works in CI/CD pipelines

## Future Enhancements

- Interactive REPL mode
- Watch mode for development
- Plugin system
- Configuration file support

