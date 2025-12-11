# Visual Editor

## Overview

A web-based visual editor for Charta, supporting both ladder diagram and function block diagram (FBD) views with text/visual round-tripping.

## Purpose

Enable visual editing of Charta programs, making the language more accessible to users familiar with PLC programming and visual workflow tools.

## Features

- **Ladder Diagram Renderer**: Visual representation of rungs with signals, coils, and logic
- **Function Block Diagram**: Visual representation of blocks and networks
- **Text/Visual Round-tripping**: Edit in either mode, sync changes
- **Drag-and-Drop**: Intuitive block and signal placement
- **Real-time Validation**: Visual feedback for errors
- **Export/Import**: Save and load Charta programs

## Priority

**P2 (Medium)** - Important for accessibility but not required for MVP.

## Dependencies

- `charta-runtime` (for compilation and validation)
- `charta-lsp` (for semantic analysis and error checking)
- `charta-spec` (for syntax reference)

## Repository

**Separate Repository**: `charta-editor`

**Rationale**: Large codebase, UI framework, independent release cycle, different technology stack.

## Implementation Considerations

### Technology Stack

- **Frontend**: React, Vue, or Svelte
- **Graphics**: SVG or Canvas-based rendering
- **State Management**: Redux, Zustand, or similar
- **Backend**: Optional server for compilation/validation

### Architecture

```
Visual Editor
├── Parser (text → AST)
├── Visual Renderer (AST → Ladder/FBD)
├── Visual Editor (user interactions)
├── Code Generator (visual → text)
└── Validator (LSP integration)
```

### Key Challenges

- **Round-tripping**: Ensuring text and visual edits don't conflict
- **Layout**: Automatic layout of ladder diagrams
- **Performance**: Handling large programs with many rungs/blocks
- **Accessibility**: Keyboard navigation, screen reader support

## Success Criteria

- Can create/edit Charta programs visually
- Text and visual modes stay in sync
- Handles programs with 100+ rungs
- Accessible to users with disabilities

## Future Enhancements

- Collaborative editing
- Version control integration
- Simulation/execution visualization
- Template library

