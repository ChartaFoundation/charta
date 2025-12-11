# Contributing to Charta

Thank you for your interest in contributing to Charta! This document provides guidelines for contributing.

## Getting Started

1. Read the [README.md](README.md) and [ARCHITECTURE.md](ARCHITECTURE.md)
2. Review the [ROADMAP.md](ROADMAP.md) to understand current priorities
3. Check existing issues and discussions
4. For significant changes, consider opening an issue first to discuss

## Development Workflow

### Branching Strategy

- `main` - Stable, production-ready code
- `develop` - Integration branch for features
- `feature/*` - Feature branches
- `fix/*` - Bug fix branches

### Commit Messages

Use semantic commit messages:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `refactor:` - Code refactoring
- `test:` - Test additions/changes
- `chore:` - Maintenance tasks

Example:
```
feat: Add TON timer block implementation
fix: Correct rung evaluation for NC contacts
docs: Update language specification for agents
```

## Code Standards

### Language-Specific Guidelines

- **Rust/Go**: Follow standard style guides (rustfmt, gofmt)
- **TypeScript**: Use TypeScript strict mode, ESLint
- **Python**: Follow PEP 8

### General Principles

- Write clear, self-documenting code
- Add comments for complex logic
- Maintain test coverage
- Update documentation with code changes

## Testing

### Unit Tests

- Test individual components in isolation
- Aim for high coverage of core semantics
- Test edge cases and error conditions

### Integration Tests

- Test component interactions
- Test end-to-end program execution
- Test governance patterns

### Governance Tests

- Test safety constraints
- Test explainability requirements
- Test contestability flows
- Test HITL enforcement

## Documentation

### Code Documentation

- Document public APIs
- Explain complex algorithms
- Include usage examples

### User Documentation

- Update relevant docs when adding features
- Add examples for new patterns
- Keep getting started guides current

## Pull Request Process

1. Create a feature branch from `develop`
2. Make your changes
3. Add/update tests
4. Update documentation
5. Ensure all tests pass
6. Submit pull request with clear description

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How was this tested?

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

## RFC Process

For significant language changes:

1. Create RFC document in `spec/rfcs/`
2. Follow RFC template
3. Discuss in issues/discussions
4. Get approval before implementation

## Areas for Contribution

### High Priority

- Core VM implementation
- Compiler implementation
- IR schema definition
- Standard library blocks
- Documentation

### Medium Priority

- Agent integration
- MCP adapters
- Visual tooling
- Host language bindings
- Example programs

### Future

- Language server protocol
- Debugger
- Profiler
- Formal verification tools

## Questions?

- Open an issue for questions
- Check existing documentation
- Review examples in `examples/`

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Maintain professional communication

Thank you for contributing to Charta!

