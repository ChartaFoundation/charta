# Charta Architecture

## System Overview

Charta is designed as a layered architecture with clear separation between language semantics, intermediate representation, runtime execution, and host integrations.

## Architecture Layers

### 1. Language Layer

**Textual Syntax** → **AST** → **IR**

- Developers write Charta programs in textual syntax
- Compiler parses to AST, performs name resolution and type checking
- Emits machine-readable IR (JSON/Protobuf)

### 2. Intermediate Representation (IR)

**Structural, Machine-Readable Program Representation**

- Contains: signals, coils, blocks, networks, rungs, timers, checkpoints
- Easy to serialise and version
- Supports multiple frontends (text, visual)
- Platform-independent

### 3. Virtual Machine (VM)

**Runtime Execution Engine**

- Loads IR programs
- Maintains runtime state (signals, coils, timers, block states)
- Executes deterministic scan cycles:
  1. Read environment inputs
  2. Evaluate blocks → derived signals
  3. Evaluate rungs → coil updates
  4. Update coils
  5. Trigger actions based on coil transitions

### 4. Host Integration Layer

**Embedding Charta in Applications**

- Charta VM embedded as library (Rust/Go) or WASM (TypeScript)
- Application injects environment signals (events, DB flags)
- Charta returns "what to do" (coils, tasks, checkpoints)
- Application performs side-effects based on Charta decisions

## Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Application Layer                      │
│  (Web/Mobile UIs, APIs, Services, Databases)          │
└────────────────────┬──────────────────────────────────┘
                     │ Events/Commands
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Charta Control Service                      │
│  ┌──────────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │  Charta VM   │  │  IR      │  │  Introspection   │  │
│  │  (Runtime)   │  │  Loader  │  │  APIs            │  │
│  └──────────────┘  └──────────┘  └──────────────────┘  │
└─────┬──────────────┬──────────────┬────────────────────┘
      │              │              │
      ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────────┐
│ Rule     │  │ LLM/     │  │ Human Task  │
│ Engines  │  │ Agent/   │  │ UI          │
│          │  │ MCP      │  │              │
└──────────┘  └──────────┘  └──────────────┘
```

## Execution Model

### Scan Cycle

1. **Read Phase**: Environment provides signal values (ι)
2. **Block Phase**: Evaluate all blocks to compute derived signals
3. **Rung Phase**: Evaluate all rungs to determine coil updates
4. **Update Phase**: Update coil states
5. **Action Phase**: Trigger actions for newly energised coils

### State Management

- **Store (σ)**: Current values of all signals and coils
- **Timer State (τ)**: Internal state of all timer blocks
- **Block State**: Internal state of all function blocks
- **Explanation Store**: Decision and explanation artefacts
- **Evidence Store**: Evidence objects with confidence, source, and metadata

## Evidence Layer

Charta operates on two orthogonal layers: **Control Layer (LBN)** and **Evidence Layer**. The evidence layer enables deterministic collapse of probabilistic inputs.

### Evidence Flow in Execution Model

The evidence layer integrates into the scan cycle:

1. **Read Phase**: Environment provides raw probabilistic inputs (from LLMs, OCR, sensors)
2. **Normalization Phase**: Evidence normalization blocks transform probabilistic inputs into structured evidence objects
3. **Block Phase**: Blocks evaluate and may produce evidence-typed outputs
4. **Rung Phase**: Rungs evaluate guards that reference evidence properties (confidence, disputed, etc.)
5. **Update Phase**: Coils update based on evidence-based guard evaluations
6. **Action Phase**: Deterministic actions triggered based on coil states

### Evidence Normalization in Block Phase

Evidence normalization blocks fit into the block phase:

```charta
block NormalizeEvidence:
  inputs:
    raw: Any  # Probabilistic input from LLM/OCR
    source: label
    evidence_type: label
  outputs:
    evidence: Evidence[T]
  effect: Pure
```

Normalization blocks:
- Accept raw probabilistic outputs from agents/LLMs/OCR
- Attach confidence scores, source attribution, and metadata
- Produce structured evidence objects ready for deterministic rule evaluation
- Are Pure blocks (no external effects) when they only structure data

### Evidence Properties in Guard Evaluation

Guards can reference evidence properties:

```charta
rung validate_income:
  when income_amount.confidence < 0.95
  then escalate human_verification("low confidence")
```

Evidence property access:
- `evidence.confidence` - Confidence level (0.0 to 1.0)
- `evidence.disputed` - Whether evidence is disputed
- `evidence.verifiable` - Whether evidence can be verified
- `evidence.source` - Source label
- `evidence.evidence_type` - Evidence type label
- `evidence.permitted_use` - Permitted use classes

### Deterministic Collapse

The evidence layer ensures deterministic outcomes:

- **Probabilistic inputs** (LLM/OCR) → **Structured evidence** (with confidence, source)
- **Evidence properties** → **Guard evaluation** (confidence thresholds, admissibility)
- **Guard results** → **Coil states** (deterministic)
- **Coil states** → **Actions** (deterministic)

All stochastic behaviour ends at normalization. Charta itself is deterministic from guard evaluation onward.

### Evidence in Store

Evidence objects are stored in the store (σ):

- Evidence-typed signals carry `Evidence[T]` values
- Evidence properties are accessible in guards
- Evidence provenance is tracked for explainability
- Evidence transformations are logged for auditability

## Integration Patterns

### Pattern 1: Event-Driven

```
Application Event → Charta Signal → Charta Cycle → Coil Output → Application Action
```

### Pattern 2: Polling

```
Application polls Charta → Charta returns current coil states → Application acts
```

### Pattern 3: Embedded

```
Charta VM embedded in application → Direct function calls → Synchronous execution
```

## Safety and Governance

### Safety Interlocks

- NO/NC contacts provide fail-safe patterns
- Governance signals gate critical operations
- Constraint violations immediately de-energise critical coils

### Explainability

- Every decision generates an explanation artefact
- Data lineage tracked from inputs to outputs
- Explanation signals gate external notifications

### Contestability

- Contest windows managed by timers
- Decision lifecycle tracked through coils
- Override mechanisms with explanation updates

### HITL

- Checkpoints desugar to rungs and timers
- Human tasks tracked as first-class objects
- Escalation paths with timeouts

## Type System and Effects

### Effect Categories

- **Pure**: No external interaction
- **IO**: Environment interaction
- **Agent[a]**: Uses agent/LLM profile `a`
- **MCP[t]**: Calls MCP tool `t`
- **Ruleset[r]**: Invokes ruleset `r`

### Safety Constraints

- Static analysis enforces: "No agent effect in safety-critical path"
- Safety-critical coils can only be influenced by Pure or Ruleset blocks
- Effect system enables formal verification

## Visual Representation

### Ladder Diagrams

- Each rung → one row in ladder diagram
- Contacts (NO/NC) → horizontal conditions
- Coils → outputs on right
- AND → series wiring, OR → parallel wiring

### Function Block Diagrams

- Blocks → rectangular nodes
- Inputs → left connectors
- Outputs → right connectors
- Wires → directed edges

## Extensibility

### Block Plugins

- Standard trait/protocol: `init(config)`, `step(inputs, state) -> outputs, state, effects`
- Can implement: timers, agents, MCP tools, rulesets, custom logic

### Host Language Bindings

- Rust/Go: First-class library
- TypeScript/Node: WASM build
- Python: FFI or subprocess wrapper

## Observability

### Introspection APIs

#### Decision and Explanation

- `explain_decision(decision_id)` - Get explanation for a decision
- `trace_signal(signal_name)` - Trace signal lineage
- `list_active_checkpoints()` - List active HITL checkpoints
- `show_data_lineage(data_ref)` - Show data provenance

#### Evaluation and Objectives

- `list_objectives()` - List all declared objectives
- `get_objective(objective_id)` - Get objective definition and metadata
- `evaluate_objective(objective_id, period)` - Evaluate a specific objective for a time period
- `get_evaluation(evaluation_id)` - Get evaluation result by ID
- `list_evaluations(objective_id, start_time, end_time)` - List evaluations for an objective in a time range
- `get_evaluation_history(objective_id)` - Get all historical evaluations for an objective
- `show_objectives_not_achieved(period)` - List objectives not achieved in a period
- `show_evaluation_confidence_summary(period)` - Summary of evaluation confidence levels
- `assess_policy_effectiveness(period)` - Aggregate policy effectiveness across all objectives
- `trace_objective(objective_id)` - Trace from objective to rules, outcomes, and evaluations
- `trace_rule(rule_name)` - Trace from rule to objectives and evaluation status
- `show_objective_achievement_trend(objective_id, periods)` - Show achievement trend over time

#### Query Examples

```charta
// List all objectives
show objectives

// Get evaluation history for an objective
show evaluation_history for objective "reduce_processing_time"

// List objectives not achieved in Q1 2024
show objectives_not_achieved for period "2024-Q1"

// Trace from objective to outcomes
trace_objective "reduce_processing_time"
  → shows: linked rules, measured outcomes, evaluation results

// Trace from rule to objectives
trace_rule "EligibilityRules"
  → shows: which objectives this rule contributes to, evaluation status

// Assess overall policy effectiveness
assess_policy_effectiveness for period "2024-Q1"
  → returns: Evidence[Bool] with achievement rate and confidence
```

### Logging and Tracing

- Every cycle's inputs and coil outputs logged
- Logs linked by decision_id and explanation_ref
- Evaluation results logged with objective_id and timestamp
- Offline checks: "list all decisions where high_impact_decision was true but no human_review_completed"
- Evaluation queries: "list all objectives not achieved in the last quarter"

