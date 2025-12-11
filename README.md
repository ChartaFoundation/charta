# Charta

> A domain-specific control language and runtime for AI, agents, and workflows, combining PLC-style safety logic with explainability, contestability, and HITL.

## Overview

Charta is a **governed control plane language** for AI-enabled systems. It sits at the same architectural level as BPMN/Temporal for workflows and ladder/FBD for industrial control, but extended to handle LLMs and agents as blocks, human decision checkpoints, and regulatory governance patterns.

### What Charta Is

- A **charter language** for systems rather than a product language
- A way to describe **behavioural contracts** among LLMs, agents, tools (MCP), and humans
- A **compiler/runtime** that converts natural-language-like declarations into a strict IR, orchestrates agents and tools, and actively enforces governance and cost constraints

### What Charta Is Not

- Not a general-purpose programming language (like Python, Rust)
- Not a chain library (like LangChain)
- Not just a DSL for prompts
- Not only a workflow engine; it is aimed at **governed AI control**, not generic job scheduling

## Key Features

### 1. PLC-Style Deterministic Control

- **Signals**: Boolean inputs from the environment
- **Coils**: Boolean outputs/control flags
- **Rungs**: Logic circuits that evaluate guards and energise/de-energise coils
- **Blocks**: Function blocks with typed inputs/outputs
- **Networks**: Dataflow connections between blocks

### 2. First-Class Agents

- Agents are language-level primitives, not libraries
- Automatic coordination and orchestration
- Type system tracks agent effects for safety

### 3. Built-in Governance

- **Explainability**: Every decision has an explanation artefact
- **Contestability**: Explicit contest windows and override mechanisms
- **HITL**: Human-in-the-loop checkpoints as first-class constructs
- **Safety Interlocks**: Governance constraints as physical interlocks

### 4. Law-as-Code Integration

- Rules-as-code engines become Ruleset blocks
- Charta controls procedural requirements (deadlines, notices, reviews)
- Legal provenance tracked through explanation artefacts
- Reusable regulatory control layer

## Quick Example

```charta
module review_submissions_ai

context: "Assist analysts to review public submissions on environmental regulations"

intent:
  goal: "Summarise each submission, classify by theme, and flag potential risks for human review within 10 minutes of receipt."

constraints:
  data_privacy:
    jurisdiction: "AU"
    pii_handling: "mask before model access"
  quality:
    min_precision: 0.85
    min_recall: 0.75
  cost:
    max_cost_per_submission: "$0.02"

actors:
  agent summariser
  agent classifier
  agent risk_screener
  tool mcp.hansard
  tool mcp.knowledge_base("policy_guidelines_v3")

flows:
  on event new_submission:
    use pipeline standard_review
```

## Project Structure

- **`charta-core/`** - Fundamental language semantics
- **`charta-ir/`** - Intermediate representation
- **`charta-vm/`** - Runtime execution engine
- **`charta-compiler/`** - Textual syntax to IR compiler
- **`charta-stdlib/`** - Core blocks and patterns
- **`charta-agents/`** - Agent orchestration
- **`charta-law/`** - Legal/regulatory integration
- **`docs/`** - Comprehensive documentation
- **`examples/`** - Real-world examples
- **`spec/`** - Formal specification

## Getting Started

See [ARCHITECTURE.md](ARCHITECTURE.md) for system architecture, [SPECIFICATION.md](SPECIFICATION.md) for language details, and [ROADMAP.md](ROADMAP.md) for implementation plans.

## Documentation

- [Architecture](ARCHITECTURE.md) - System architecture overview
- [Specification](SPECIFICATION.md) - Language specification
- [Roadmap](ROADMAP.md) - Implementation roadmap
- [Conceptual Analysis](docs/conceptual-analysis.md) - Detailed concept breakdown

## License

[To be determined - open source license]

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

