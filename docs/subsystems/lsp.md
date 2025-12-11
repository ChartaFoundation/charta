# Language Server Protocol (LSP)

## Overview

A Language Server Protocol implementation for Charta, providing IDE integration, syntax highlighting, auto-completion, error checking, and navigation features.

## Purpose

Enable rich editor support for Charta across multiple IDEs (VS Code, Vim, Emacs, etc.) without requiring IDE-specific implementations.

## Features

- **Syntax Highlighting**: Token-based highlighting for Charta syntax
- **Auto-completion**: Context-aware suggestions for signals, coils, blocks, agents
- **Error Checking**: Real-time syntax and semantic error detection
- **Go-to Definition**: Navigate to signal/coil/block definitions
- **Find References**: Find all usages of a signal/coil/block
- **Hover Documentation**: Show documentation on hover
- **Code Actions**: Quick fixes, refactoring suggestions
- **Formatting**: Code formatting support

## Priority

**P1 (High)** - Critical for developer experience and adoption.

## Dependencies

- `charta-runtime` (for parsing and semantic analysis)
- `charta-spec` (for language specification reference)

## Repository

**Separate Repository**: `charta-lsp`

**Rationale**: Independent tool, IDE integration focus, different release cycle.

## Implementation Considerations

### Technology Stack

- **Language**: Rust or TypeScript (depending on runtime language)
- **LSP Library**: `tower-lsp` (Rust) or `vscode-languageserver` (TypeScript)
- **Parser**: Reuse from `charta-compiler` or shared parsing library

### Architecture

```
LSP Server
├── Parser (reuse from compiler)
├── Semantic Analyzer
├── Type Checker
├── Reference Resolver
└── Code Action Provider
```

### Integration Points

- Reuse parser from `charta-compiler` for consistency
- Share IR schema with runtime for semantic analysis
- Provide diagnostics based on compiler errors

## Success Criteria

- Works in VS Code, Vim, Emacs
- Sub-second response time for most operations
- Accurate error reporting
- Useful auto-completion suggestions

## Future Enhancements

- Visual diagram generation from text
- Refactoring support
- Code snippets
- Debugger integration

