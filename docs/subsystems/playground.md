# Playground/REPL

## Overview

Web-based playground and REPL for Charta, enabling online editing, execution, and sharing of Charta programs.

## Purpose

Enable users to try Charta without installation, share examples, and learn the language interactively.

## Features

- **Online Editor**: Web-based Charta editor with syntax highlighting
- **Live Execution**: Execute programs in the browser (or server)
- **Example Gallery**: Browse and run example programs
- **Shareable Snippets**: Share programs via URL
- **Tutorial Mode**: Interactive tutorials
- **Visualization**: Visual execution trace

## Priority

**P2 (Medium)** - Important for adoption and learning but not required for MVP.

## Dependencies

- `charta-runtime` (WASM compilation)
- `charta-lsp` (for editor features)

## Repository

**Separate Repository**: `charta-playground`

**Rationale**: Web-based tool, different deployment, different technology stack.

## Implementation Considerations

### Technology Stack

- **Frontend**: React, Vue, or Svelte
- **Editor**: Monaco Editor or CodeMirror
- **Runtime**: WASM compilation of charta-runtime
- **Backend**: Optional server for execution (if not WASM)

### Architecture

```
Playground
├── Web Editor (Monaco/CodeMirror)
├── WASM Runtime (charta-runtime compiled to WASM)
├── Example Gallery
├── Sharing Service
└── Tutorial System
```

### Key Challenges

- **Security**: Sandboxing execution
- **Performance**: WASM execution speed
- **Resource Limits**: Limiting LLM calls, compute

## Success Criteria

- Can edit and run Charta programs in browser
- Examples are accessible and runnable
- Sharing works reliably
- Good performance for small-medium programs

## Future Enhancements

- Collaborative editing
- Version history
- Export to various formats
- Integration with documentation

