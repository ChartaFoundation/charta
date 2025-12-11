# Charta Language Specification

## Overview

This document outlines the Charta language specification. The full specification will be developed iteratively.

## Language Philosophy

Charta is a **post-product**, **LLM-native**, **MCP-aware**, **agent-cooperative** programming language designed for describing behaviour in an ecosystem of intelligent components, not for writing traditional products.

## Core Concepts

### 1. Signals

Signals are boolean inputs from the environment:

```charta
signal submission_received(submission_id)
signal system_ok
signal governance_ok
signal cost_within_limit
```

### 2. Coils

Coils are boolean outputs/control flags:

```charta
coil allow_review(submission_id)
coil require_human_escalation(submission_id)
coil start_pipeline(submission_id)
```

### 3. Rungs

Rungs are logic circuits that evaluate guards and energise/de-energise coils:

```charta
rung start_review:
  when NO submission_received(submission_id) 
    AND NO system_ok 
    AND NO governance_ok 
    AND NO cost_within_limit
  then energise allow_review(submission_id)
```

#### Guards with Evidence Properties

Guards can reference properties of evidence-typed signals:

```charta
signal income_amount: Evidence[Numeric]

rung validate_income:
  when income_amount.confidence < 0.95
  then escalate human_verification("low confidence")

rung accept_address:
  when address_match.confidence > 0.90 AND NOT address_match.disputed
  then energise accept_address_match
else
  require additional_verification
```

Evidence property access in guards:
- `evidence.confidence` - Access confidence level (0.0 to 1.0)
- `evidence.disputed` - Check if evidence is disputed
- `evidence.verifiable` - Check if evidence can be verified
- `evidence.source` - Access source label
- `evidence.evidence_type` - Access evidence type label
- `evidence.permitted_use` - Check permitted use classes

This enables deterministic collapse: probabilistic inputs are evaluated against confidence thresholds and admissibility rules to produce deterministic coil states.

### 4. Contacts

Contacts can be Normally Open (NO) or Normally Closed (NC):

- **NO x**: Passes when signal `x` is true
- **NC x**: Passes when signal `x` is false

### 5. Blocks

Blocks are function blocks with typed inputs/outputs and internal state:

```charta
block Summariser:
  inputs:
    s: submission
  outputs:
    summary: summary_text
  internals:
    cache: memory(task, retain_for="24h")
  implementation:
    summary = model.profile("llm.medium").summarise(s.text)
```

#### Evidence Normalization Blocks

Evidence normalization blocks transform probabilistic inputs (from LLMs, OCR, sensors) into structured evidence objects:

```charta
block NormalizeEvidence:
  inputs:
    raw: Any  # Probabilistic input from LLM/OCR/etc
    source: label  # "LLM", "OCR", "API", "user", "sensor"
    evidence_type: label  # "numeric_estimate", "categorical", "text_extraction"
  outputs:
    evidence: Evidence[T]
  effect: Pure
  implementation:
    evidence = normalize(raw, source=source, evidence_type=evidence_type)

block ExtractIncome:
  inputs:
    document: text
  outputs:
    income: Evidence[Numeric]
  effect: Agent["llm.medium"]
  implementation:
    raw_value = model.extract_field(document, field="income")
    income = NormalizeEvidence(
      raw=raw_value,
      source="LLM",
      evidence_type="numeric_estimate"
    )
```

Normalization blocks:
- Accept raw probabilistic outputs from agents/LLMs/OCR
- Attach confidence scores, source attribution, and metadata
- Produce structured evidence objects ready for deterministic rule evaluation
- Are Pure blocks (no external effects) when they only structure data

### 6. Networks

Networks connect blocks in a dataflow:

```charta
network SubmissionReview:
  wires:
    s -> Summariser.s
    Summariser.summary -> Classifier.summary
    Summariser.summary -> RiskScreener.summary
    Classifier.themes -> RiskScreener.themes
  outputs:
    summary = Summariser.summary
    themes = Classifier.themes
    sentiment = Classifier.sentiment
    risk_score = RiskScreener.risk_score
    risk_flags = RiskScreener.flags
```

### 7. Agents

Agents are first-class language constructs:

```charta
agent summariser:
  profile: "llm.medium"
  trust_level: "bounded"
  memory:
    scope: "task"
    retain_for: "24h"
  capabilities:
    accepts: submission(text)
    yields: summary(text), key_points(list[text])
```

### 8. Timers

Timer blocks with standard PLC semantics:

```charta
block TON:
  inputs:
    in: Sig
    preset: time
  outputs:
    done: Sig
  state:
    elapsed: time
```

### 9. Checkpoints

HITL checkpoints as explicit language features:

```charta
checkpoint HighImpactDecision(decision_id):
  require: human_review_for(decision_id)
  timeout: 48h
  escalate_to: "team_lead"
```

### 10. Types

Behavioural types describe allowed behaviours:

```charta
type submission(text):
  origin: "external_user"
  sensitivity: "high"
  contains:
    pii: true
  allowed_uses:
    - "summarisation"
    - "classification"
  forbidden_uses:
    - "model_training"
    - "marketing"
```

### 11. Evidence Types

Evidence types enable deterministic collapse of probabilistic inputs from LLMs, OCR, sensors, and other sources. Evidence objects carry structured metadata about confidence, source, and admissibility.

#### Evidence Type Definition

```charta
type Evidence[T]:
  value: T
  confidence: float  # 0.0 to 1.0
  source: label  # "LLM", "OCR", "API", "user", "sensor"
  evidence_type: label  # "numeric_estimate", "categorical", "text_extraction", "boolean_assertion"
  disputed: bool
  verifiable: bool
  permitted_use: list[label]  # "pre_assessment", "final_decision", "classification_only", etc.
```

#### Evidence Type Usage

Signals and block ports can use evidence types:

```charta
signal income_amount: Evidence[Numeric]
signal address_match: Evidence[Bool]
signal extracted_name: Evidence[Text]

block IncomeExtractor:
  inputs:
    document: text
  outputs:
    income: Evidence[Numeric]
```

Evidence types enable:
- **Confidence tracking**: Every value carries its confidence level
- **Source attribution**: Track where evidence came from
- **Admissibility rules**: Control which evidence can be used for which purposes
- **Dispute handling**: Mark evidence as disputed or requiring verification
- **Deterministic collapse**: Rules reference evidence properties to make deterministic decisions

## Module Structure

```charta
module review_submissions_ai

context: "Assist analysts to review public submissions..."

intent:
  goal: "Summarise each submission, classify by theme..."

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
  tool mcp.hansard

flows:
  on event new_submission:
    use pipeline standard_review
```

## Execution Semantics

### Scan Cycle

1. Read environment inputs (signals)
2. Evaluate all blocks → derived signals
3. Evaluate all rungs → coil updates
4. Update coils
5. Trigger actions for newly energised coils

### Small-Step Semantics

Formally defined using operational semantics:

- **Store (σ)**: Maps signals/coils to boolean values
- **Input (ι)**: Environment-provided signal values
- **Transition**: `<σ, ι> → <σ', _>`
- **Guards**: Propositional formulas over signals/coils
- **Rungs**: `g ⇒ c` where guard `g` determines if coil `c` energises

## Type System

### Effect System

- **Pure**: No external interaction
- **IO**: Environment interaction
- **Agent[a]**: Uses agent/LLM profile `a`
- **MCP[t]**: Calls MCP tool `t`
- **Ruleset[r]**: Invokes ruleset `r`

### Safety Constraints

- Static analysis: "No agent effect in safety-critical path"
- Safety-critical coils only influenced by Pure or Ruleset blocks

## Governance Features

### Explainability

- Decision objects with explanation references
- Explanation blocks generate explanation artefacts
- Explanation signals gate external notifications

### Contestability

- Contest types with lifecycle states
- Contest signals (raised, resolved, override applied)
- Contest windows managed by timers

### HITL

- Human tasks as first-class types
- Checkpoints desugar to rungs and timers
- Escalation paths with timeouts

## MCP Integration

```charta
tool mcp.hansard:
  uses_profile: "retrieval"
  provides:
    search_speeches(query:text) -> list[speech]
    get_bill(bill_id:text) -> bill
```

## Law-as-Code Integration

```charta
block EligibilityRules:
  in: ApplicantData
  out: EligibilityResult
  eff: Ruleset["EnvironmentalAct202X.Part4.Div2"]
```

## Evaluation and Objectives

Charta provides first-class support for policy objectives and evidence-based evaluation to close the loop between rule implementation and intended outcomes.

### Objectives

Objectives are declarative statements of intended outcomes, linked to specific laws, rules, policies, or instruments:

```charta
objective reduce_processing_time:
  description: "Reduce average processing time for applications to under 30 days"
  linked_to: "EnvironmentalAct202X.Section42"
  target:
    metric: "average_processing_time"
    threshold: 30  # days
    direction: "decrease"
  measurement_period: "quarterly"
  realised_by: ["rule: EligibilityRules", "rule: ProcessingWorkflow"]
```

### Evaluation Blocks

Evaluation blocks compare measured outcomes against objectives:

```charta
block EvaluateObjective:
  inputs:
    objective: Objective
    outcome: Evidence[Numeric]
    measurement_period: TimeRange
  outputs:
    evaluation: EvaluationResult
  effect: Pure
```

### Evaluation Results

Evaluation results become signals that can gate control logic:

```charta
signal processing_time_evaluation: Evidence[EvaluationResult]

rung gate_on_evaluation:
  when processing_time_evaluation.value.achieved == false
    AND processing_time_evaluation.confidence >= 0.90
  then energise adjust_processing_workflow
```

See [Evaluation and Objectives](../docs/concepts/evaluation-objectives.md) for detailed documentation.

## Visual Representation

### Ladder Diagrams

Rungs map to ladder rows:
```
|----[ NO submission_received ]----[ NO system_ok ]----( allow_review )----|
```

### Function Block Diagrams

Blocks and networks map to FBD:
- Blocks → rectangular nodes
- Wires → directed edges

## IR Specification

See [spec/ir-schema.json](spec/ir-schema.json) for the complete IR schema definition.

## Formal Semantics

See [charta-core/semantics.md](charta-core/semantics.md) for detailed small-step operational semantics.

