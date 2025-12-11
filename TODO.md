# Charta TODO

Active task tracking and quick reference for development priorities.

## Current Work Items

### High Priority

- [ ] Complete repository structure documentation (`REPOSITORY_STRUCTURE.md`)
- [ ] Document subsystem priorities and dependencies
- [ ] Plan migration from monorepo to multi-repo structure (charta-spec, charta-runtime, charta-examples)

### In Progress

- [ ] Project organization and GitHub setup
- [ ] Evidence handling integration (completed - documentation and examples)

### Short-term Goals

- [ ] Set up GitHub organization structure (ChartaFoundation)
- [ ] Create repository-specific README templates
- [ ] Document subsystem architecture and priorities
- [ ] Plan community management and marketing repositories

### Long-term Roadmap Items

- [ ] Implement core VM (signals, coils, rungs)
- [ ] Implement basic compiler (textual syntax to IR)
- [ ] Implement evidence normalization blocks
- [ ] Create LSP implementation
- [ ] Build visual editor
- [ ] Develop debugger and profiler
- [ ] Create formal verification tools

## Blockers and Dependencies

### Current Blockers

- None identified

### Dependencies

- Repository structure decisions needed before splitting codebase
- Subsystem priorities needed before detailed implementation planning
- Community strategy needed before setting up marketing/community repos

## Quick Reference

### Active Development Areas

1. **Project Organization**
   - Repository structure planning
   - Documentation consolidation
   - GitHub org setup

2. **Language Design**
   - Evidence handling (completed)
   - Type system extensions
   - Governance patterns

3. **Documentation**
   - Concept documentation
   - Architecture documentation
   - Examples and tutorials

### Key Files

- `SPECIFICATION.md` - Language specification
- `ARCHITECTURE.md` - System architecture
- `ROADMAP.md` - Implementation roadmap
- `REPOSITORY_STRUCTURE.md` - Repository organization (to be created)
- `docs/concepts/` - Concept documentation
- `examples/` - Example programs

### Important Decisions Needed

1. Monorepo vs multi-repo split timing
2. Subsystem implementation priority
3. Community management strategy
4. Foundation structure (formal vs informal)
5. Marketing and business repository visibility

## Notes

- Evidence handling model successfully integrated as subsystem
- Two-layer model (LBN control + Evidence semantics) documented
- GitHub organization ChartaFoundation has 3 repos: charta-spec, charta-runtime, charta-examples
- Need to plan for 11+ additional technical repositories
- Need to plan for 6-9 organizational repositories (community, marketing, business, etc.)

