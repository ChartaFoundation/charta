# Charta Conceptual Analysis

This document extracts and organises the key conceptual aspects from the ChatGPT conversation about Charta.

## 1. Core Language Semantics

### 1.1 PLC-Style Fundamental Control

Charta is fundamentally a control language, inspired by Programmable Logic Controllers (PLCs) and ladder logic:

- **Signals**: Boolean inputs from the environment (sensors, events, queues, MCP tools)
- **Coils**: Boolean outputs/control flags that represent permissions, obligations, or state
- **Rungs**: Logic circuits that evaluate guards (combinations of signals/coils) and energise/de-energise coils
- **Blocks**: Function blocks with typed inputs/outputs and internal state (like PLC function blocks)
- **Networks**: Dataflow connections between blocks (like Function Block Diagrams)

### 1.2 Execution Model

The execution follows a deterministic scan cycle:

1. Read all signals from environment
2. Evaluate all blocks to compute derived signals
3. Evaluate all rungs to determine coil states
4. Update coils
5. Trigger actions based on coil state transitions

This provides deterministic control over non-deterministic components (LLMs, agents).

### 1.3 Small-Step Semantics

The formal core is defined using small-step operational semantics:

- **Store (σ)**: Maps signals and coils to boolean values
- **Input (ι)**: Environment-provided signal values
- **Transition**: `<σ, ι> → <σ', _>` where σ' is computed based on rung evaluation
- **Guards**: Propositional formulas over signals/coils
- **Rungs**: `g ⇒ c` where guard `g` determines if coil `c` should be energised

## 1.4 Two-Layer Model: Control and Evidence Semantics

Charta operates on two orthogonal layers that integrate seamlessly:

### Control Layer (LBN - Ladder/Block/Network)

The **execution semantics** layer provides deterministic procedural control:

- **Signals/Coils/Rungs**: Fundamental control structure
- **Blocks/Networks**: Computation and dataflow
- **Deterministic**: Same inputs → same outputs
- **Visual**: Maps to ladder diagrams and function block diagrams
- **Governance**: HITL, contestability, safety interlocks

### Evidence Layer (Evidence Semantics)

The **data semantics** layer handles probabilistic inputs and deterministic collapse:

- **Evidence Types**: Structured objects with confidence, source, admissibility
- **Normalization**: Transform probabilistic inputs (LLM/OCR) into evidence objects
- **Property Access**: Guards reference evidence properties (confidence, disputed)
- **Deterministic Collapse**: Rules collapse uncertainty into deterministic outcomes

### Integration

The two layers integrate orthogonally:

1. **Agent/LLM blocks** produce probabilistic evidence
2. **Evidence normalization blocks** transform to structured evidence
3. **Rungs reference evidence properties** (confidence, disputed, admissible)
4. **Coils energise deterministic outcomes**
5. **Checkpoints handle HITL** and contestability

**Why LBN Remains Primary:**

- Clearer mental model for control logic
- More composable and broadly understood
- Directly maps to execution semantics
- Supports visual tools and formal verification
- Matches the "control plane" ambition of Charta
- Allows policymakers and engineers to reason together

**Why Evidence Model is Essential:**

- Matches how AI systems actually operate (probabilistic → deterministic)
- Defines clear boundary between inference and decision
- Provides formal, auditable pipeline for evidence
- Strong alignment with administrative law (reasoning, admissibility, thresholds)
- Makes Charta directly useful for large-scale AI deployments

The evidence model is a **subsystem**, not a replacement. It provides the data semantics that enable deterministic control over probabilistic components.

## 2. AI/Agent Integration

### 2.1 First-Class Agents

Agents are language-level primitives, not libraries:

- **Agent Declaration**: Defines capabilities, trust level, memory scope, cognition profile
- **Agent Blocks**: Agents appear as blocks in networks with typed inputs/outputs
- **Agent Effects**: Type system tracks which blocks invoke agents/LLMs
- **Agent Coordination**: Runtime automatically coordinates multiple agents

### 2.2 LLM-Native Syntax

- Hybrid syntax combining natural language with symbolic constraints
- Compiler uses LLM layer to normalise vague statements into explicit IR
- Built-in explainability: every compiled artifact can be queried for reasoning

### 2.3 MCP-Native I/O

- MCP servers/tools are part of the environment, not external APIs
- Compile-time discovery of tools and schemas
- Type inference from MCP manifest
- Automatic retries, tool-chaining, and result caching

## 3. Governance & Compliance

### 3.1 Explainability

- **Decision Objects**: First-class types for decisions with explanation references
- **Explanation Blocks**: Generate explanation artefacts from dataflow
- **Explanation Signals**: Meta-signals that gate external notifications
- **Data Lineage**: Runtime tracks which signals/blocks contributed to decisions

### 3.2 Contestability

- **Contest Types**: Explicit contest objects with lifecycle states
- **Contest Signals**: Signals for contest raised, resolved, override applied
- **Decision Lifecycle**: Coils represent decision states (proposed, active, contested, overridden)
- **Contest Windows**: Timers manage appeal/contest time periods

### 3.3 Human-in-the-Loop (HITL)

- **Human Tasks**: First-class types for human review tasks
- **Checkpoints**: Explicit language features that require human review
- **HITL State Machines**: Desugared to rungs and timers
- **Escalation**: Built-in escalation paths with timeouts

### 3.4 Embedded Ethics and Governance

- **Data Governance**: Declarations for jurisdiction, compliance, retention
- **Model Governance**: Required accuracy profiles, fairness checks, audit logs
- **Cost Ceilings**: Built-in cost constraints enforced at runtime
- **Safety Interlocks**: Governance constraints as physical interlocks (NO/NC contacts)

## 4. Law-as-Code Integration

### 4.1 Three Layers

1. **Normative Layer**: Legislation, regulation, policy, standards
2. **Rules Layer**: Machine-executable logic (OpenFisca, Catala, Drools)
3. **Control Layer (Charta)**: Procedural control, rights, obligations, governance

### 4.2 Rules-as-Code Integration

- Rules engines become **Ruleset blocks** in Charta
- Charta controls when and how rules are invoked
- Charta enforces procedural requirements (deadlines, notices, reviews)
- Legal provenance tracked through explanation artefacts

### 4.3 Regulatory Control Layer

- Charta programs become reusable, authoritative specifications
- Systems plug into Charta rather than reimplementing business logic
- Eliminates repetitive business analysis
- Guarantees compliance by construction

## 5. Type System & Effects

### 5.1 Behavioural Types

Types describe allowed behaviours rather than memory layout:

- **Data Provenance**: Where data came from
- **Sensitivity**: Privacy/security classification
- **Mutability**: Whether values can be modified
- **Lifecycle Constraints**: Retention, forgetting rules
- **Trust-Level Typing**: Whether values can be exposed to models, agents, or humans

### 5.2 Effect System

Minimal effect system for safety:

- **Pure**: No external interaction
- **IO**: Environment interaction (files, DB, network)
- **Agent[a]**: Uses agent/LLM profile `a`
- **MCP[t]**: Calls MCP tool `t`
- **Ruleset[r]**: Invokes ruleset `r`

### 5.3 Safety Constraints

- Static analysis enforces: "No agent effect in safety-critical path"
- Safety-critical coils can only be influenced by Pure or Ruleset blocks
- Effect system enables formal verification of governance properties

## 6. Safety & Governance Patterns

### 6.1 Contact Kinds

- **NO (Normally Open)**: Passes when signal is true
- **NC (Normally Closed)**: Passes when signal is false
- Enables fail-safe patterns: governance_ok AND NOT hazard_detected

### 6.2 Safety Patterns

- **Fail-Safe Gate**: Any hazard signal drops the controlled coil
- **Governance Interlock**: Compliance signals gate critical operations
- **Drop-Out on Fault**: Constraint violations immediately de-energise critical coils

### 6.3 Timers

- **TON (Timer On Delay)**: Coil goes true after input is true for duration
- **TOF (Timer Off Delay)**: Coil stays true for time after input falls
- **TP (Pulse)**: Output pulse of fixed duration
- **Watchdog**: Monitors heartbeat signals for system health

## 7. Visual Representation

### 7.1 Ladder Diagrams

- Each rung becomes a row in a ladder diagram
- Contacts (NO/NC) map to horizontal conditions
- Coils appear as outputs on the right
- AND is series wiring, OR is parallel wiring

### 7.2 Function Block Diagrams

- Blocks appear as rectangular nodes
- Inputs on left, outputs on right
- Wires correspond to directed edges
- Round-trips cleanly between text and visual

## 8. Implementation Architecture

### 8.1 Intermediate Representation (IR)

- Machine-readable, structural representation
- Easy to serialise (JSON, Protobuf)
- Supports multiple frontends (text, visual)
- Contains: signals, coils, blocks, networks, rungs, timers, checkpoints

### 8.2 Virtual Machine

- Loads IR programs
- Maintains runtime state (signals, coils, timers, block states)
- Executes cycles: read inputs → evaluate blocks → evaluate rungs → update coils
- Exposes introspection APIs (explain_decision, trace_signal, list_active_checkpoints)

### 8.3 Compiler

- Parses textual Charta syntax
- Name resolution
- Type/effect checking
- Emits IR

### 8.4 Host Integration

- Charta VM embedded as library (Rust/Go) or WASM (TypeScript)
- Application injects environment signals
- Charta returns "what to do" (coils, tasks, checkpoints)
- Application performs side-effects based on Charta decisions

## 9. Key Differentiators

### 9.1 vs LangChain/Agent Frameworks

- **Deterministic Control**: Charta provides deterministic control over stochastic components
- **Formal Semantics**: Defined execution model, not just library abstractions
- **Governance Built-in**: Explainability, contestability, HITL are first-class constructs
- **Visual Round-tripping**: Ladder/FBD views are direct projections of IR

### 9.2 vs Workflow Engines

- **Normative Constructs**: Explicit representation of rights, obligations, appeal windows
- **Safety Interlocks**: Hard safety constraints as structural interlocks
- **Deterministic Semantics**: Signal-cycle semantics, not just event-driven flows
- **Governance-Oriented**: Designed for regulated decision-making

### 9.3 vs Rules Engines

- **Procedural Control**: Charta encodes process, rights, governance; rules encode normative logic
- **Multi-Actor Processes**: Orchestrates human and machine roles
- **Contestability**: Explicit contestable decision lifecycles
- **Agent Environment**: Designed for LLM/agent/tool ecosystems

## 10. Value Proposition

### 10.1 For Government and Regulators

- Formal assurance that automated decisions follow legal procedure
- Explicit representation of rights (appeal, explanation, review)
- Auditable execution traces for compliance
- Alignment with "born-digital" legislative intent

### 10.2 For Enterprise AI

- Deterministic control of stochastic components
- Governance patterns (cost caps, safety gates, model approvals)
- HITL enforcement at language level
- Reduced risk for high-impact AI use

### 10.3 For Developers

- Single formal place to express "who may do what, when, and under what constraints"
- Easier testing: rungs and blocks simpler than scattered orchestration code
- Clear boundaries between control logic and implementation
- Future-proofing against platform churn

## 11. Regulatory Code Layer Vision

The strategic value: Charta becomes a reusable, authoritative regulatory control layer:

- Agencies publish Charta specifications for regulatory schemes
- Vendors and teams plug systems into these specifications
- No need for repetitive business analysis
- Systems become compliant by construction
- Eliminates tens of millions in duplicated implementation effort

This is analogous to how Banking APIs and IAM protocols standardised identity and payments—Charta would standardise procedural and regulatory control logic.

