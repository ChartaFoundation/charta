# Debugger and Profiler

## Overview

A debugger and profiler for Charta programs, enabling step-through execution, signal/coil inspection, breakpoints, and performance analysis.

## Purpose

Enable developers to debug Charta programs effectively and identify performance bottlenecks.

## Features

- **Step-through Execution**: Step through scan cycles, rung by rung
- **Breakpoints**: Set breakpoints on rungs, blocks, or conditions
- **Signal/Coil Inspection**: View current state of all signals and coils
- **Execution History**: View previous scan cycle states
- **Profiling**: Identify slow rungs, blocks, or networks
- **Cost Tracking**: Track LLM calls, API costs per execution
- **Timeline View**: Visual timeline of execution

## Priority

**P1 (High)** - Critical for debugging complex programs.

## Dependencies

- `charta-runtime` (for execution and state inspection)
- `charta-vm` (for step-through control)

## Repository

**Separate Repository**: `charta-debug`

**Rationale**: Developer tool, independent release cycle, different user base.

## Implementation Considerations

### Technology Stack

- **Language**: Same as runtime (Rust or Go)
- **Protocol**: Debug Adapter Protocol (DAP) for IDE integration
- **UI**: Optional standalone GUI or IDE extension

### Architecture

```
Debugger
├── Execution Controller (pause, step, resume)
├── State Inspector (signals, coils, blocks)
├── Breakpoint Manager
├── Profiler (timing, cost tracking)
└── DAP Server (IDE integration)
```

### Integration Points

- Extend VM with debugging hooks
- Add state inspection APIs to runtime
- Integrate with LSP for breakpoint management

## Success Criteria

- Can step through execution cycle by cycle
- Can inspect all program state
- Can identify performance bottlenecks
- Works with VS Code and other DAP-compatible IDEs

## Future Enhancements

- Conditional breakpoints
- Watch expressions
- Performance profiling visualizations
- Cost analysis reports

