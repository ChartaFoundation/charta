# Signals, Coils, and Rungs

## Overview

The fundamental building blocks of Charta are **signals**, **coils**, and **rungs**. These concepts are borrowed from Programmable Logic Controllers (PLCs) and ladder logic, adapted for controlling AI systems, agents, and workflows.

## Signals

**Signals** are boolean inputs from the environment. They represent the state of the world: events, sensor readings, database flags, API responses, etc.

### Declaration

```charta
signal submission_received(submission_id)
signal system_ok
signal governance_ok
signal cost_within_limit
```

### Characteristics

- Signals are **read-only** from the program's perspective
- They are refreshed from the environment each cycle
- They can be **parameterised** (e.g., `submission_received(submission_id)`)
- They represent external state, not program-controlled state

### Sources

Signals can come from:
- Application events (e.g., `ApplicationSubmitted`)
- System health monitors (e.g., `system_ok`)
- Governance systems (e.g., `governance_ok`, `compliance_ok`)
- Cost tracking (e.g., `cost_within_limit`)
- Block outputs (derived signals)
- MCP tools
- Human inputs

## Coils

**Coils** are boolean outputs/control flags. They represent permissions, obligations, or program-controlled state.

### Declaration

```charta
coil allow_review(submission_id)
coil require_human_escalation(submission_id)
coil start_pipeline(submission_id)
```

### Characteristics

- Coils are **program-controlled**
- They maintain state across cycles (until rungs update them)
- They can be **latching** (maintain state) or **non-latching** (drop if not energised)
- They can be **parameterised**
- They can be marked as **safety-critical**

### Types

- **Non-latching coil**: Drops to false if no rung energises it
- **Latching coil**: Maintains previous state if no rung energises it

### Usage

Coils control:
- Whether operations are allowed (e.g., `allow_model_call`)
- Whether processes should start (e.g., `start_pipeline`)
- Whether human intervention is required (e.g., `require_human_escalation`)
- Whether notifications can be sent (e.g., `allow_notify_user`)

## Rungs

**Rungs** are logic circuits that evaluate guards (combinations of signals/coils) and energise/de-energise coils.

### Basic Structure

```charta
rung start_review:
  when NO submission_received(submission_id) 
    AND NO system_ok 
    AND NO governance_ok 
    AND NO cost_within_limit
  then energise allow_review(submission_id)
```

### Guard Evaluation

A guard is a boolean expression over signals and coils:

- **NO x** (Normally Open): True when `x` is true
- **NC x** (Normally Closed): True when `x` is false
- **g₁ AND g₂**: True when both guards are true
- **g₁ OR g₂**: True when either guard is true
- **NOT g**: True when guard `g` is false

#### Guards with Evidence Properties

Guards can reference properties of evidence-typed signals to enable deterministic collapse of probabilistic inputs:

```charta
signal income_amount: Evidence[Numeric]
signal address_match: Evidence[Bool]

rung validate_income:
  when income_amount.confidence < 0.95
  then escalate human_verification("low confidence")

rung accept_address:
  when address_match.confidence > 0.90 AND NOT address_match.disputed
  then energise accept_address_match
else
  require additional_verification
```

Evidence property access:
- `evidence.confidence` - Confidence level (0.0 to 1.0)
- `evidence.disputed` - Whether evidence is disputed
- `evidence.verifiable` - Whether evidence can be verified
- `evidence.source` - Source label ("LLM", "OCR", "API", etc.)
- `evidence.evidence_type` - Evidence type label
- `evidence.permitted_use` - Permitted use classes

This enables **deterministic collapse**: probabilistic inputs from LLMs/OCR are evaluated against confidence thresholds and admissibility rules to produce deterministic coil states.

### Actions

When a guard evaluates to true, the rung can:

- **energise** a coil: Set it to true
- **de_energise** a coil: Set it to false
- **run_network**: Execute a network
- **route_to**: Route to a target (e.g., "human_queue")

### Execution

Rungs are evaluated in order each cycle:

1. All guards are evaluated against the current store
2. For each rung with a true guard, the action is proposed
3. Multiple rungs can target the same coil
4. Coil updates are combined (typically OR-combine: any rung can energise)

## Contacts: NO and NC

### Normally Open (NO)

```charta
NO governance_ok
```

- Passes when the signal/coil is **true**
- Like a switch that is open until activated
- Used for positive conditions

### Normally Closed (NC)

```charta
NC hazard_detected
```

- Passes when the signal/coil is **false**
- Like a safety switch that is closed until a fault occurs
- Used for fail-safe patterns

### Fail-Safe Pattern

```charta
rung allow_ai_calls:
  when NO governance_ok AND NC hazard_detected
  then energise allow_model_call
  else de_energise allow_model_call
```

This ensures:
- Model calls are only allowed when governance is OK **AND** no hazard is detected
- If either condition fails, the coil is de-energised (fail-safe)

## Execution Cycle

The Charta VM executes a deterministic scan cycle:

1. **Read Phase**: Read all signals from environment
2. **Block Phase**: Evaluate all blocks → derived signals
3. **Rung Phase**: Evaluate all rungs → determine coil updates
4. **Update Phase**: Update coil states
5. **Action Phase**: Trigger actions for newly energised coils

### Determinism

The control logic is **deterministic**:
- Same signals → same rung evaluations → same coil states
- This provides predictable control over non-deterministic components (LLMs, agents)

## Examples

### Simple Gate

```charta
signal button_pressed
coil light_on

rung turn_on_light:
  when NO button_pressed
  then energise light_on
```

### Safety Interlock

```charta
signal system_ok
signal emergency_stop
coil allow_operation

rung safety_gate:
  when NO system_ok AND NC emergency_stop
  then energise allow_operation
  else de_energise allow_operation
```

### Conditional Action

```charta
signal high_priority
signal normal_priority
coil route_to_fast_queue
coil route_to_normal_queue

rung route_high_priority:
  when NO high_priority
  then energise route_to_fast_queue

rung route_normal:
  when NO normal_priority
  then energise route_to_normal_queue
```

### Evidence-Based Decision

```charta
signal income_amount: Evidence[Numeric]
coil accept_application
coil require_verification

rung accept_if_high_confidence:
  when income_amount.confidence >= 0.95
    AND NOT income_amount.disputed
  then energise accept_application

rung verify_if_low_confidence:
  when income_amount.confidence < 0.95
  then energise require_verification
```

## Best Practices

1. **Use descriptive names**: `allow_model_call` not `amc`
2. **Group related signals/coils**: Organise by domain
3. **Document complex guards**: Add comments explaining logic
4. **Use NC for safety**: Fail-safe patterns with normally-closed contacts
5. **Keep rungs focused**: One rung, one responsibility
6. **Order matters**: Later rungs can override earlier ones

## Relationship to PLCs

Charta's signals/coils/rungs model directly mirrors PLC ladder logic:

- **PLC inputs** → Charta signals
- **PLC outputs** → Charta coils
- **PLC rungs** → Charta rungs
- **PLC contacts** → Charta NO/NC contacts

The key difference: Charta controls **intelligent systems** (agents, LLMs, workflows) rather than physical processes (motors, valves, sensors).

