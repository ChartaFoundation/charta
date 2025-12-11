# Evidence Handling in Charta

## Overview

Charta provides a deterministic control layer over probabilistic inputs from LLMs, OCR, sensors, and other sources. The evidence handling subsystem enables **deterministic collapse** of probabilistic data through structured evidence objects and explicit rule pathways.

## Core Principle

**Charta does not make probabilistic decisions. It interprets probabilistic inputs and forces them through explicit rule pathways that collapse ambiguity into deterministic, governed outcomes.**

## Two-Layer Model

Charta operates on two orthogonal layers:

1. **Control Layer (LBN)**: Ladder/Block/Network control structure - deterministic procedural control
2. **Evidence Layer**: Evidence semantics - probabilistic input handling and deterministic collapse

These layers integrate:
- Agent/LLM blocks produce probabilistic evidence
- Evidence normalization blocks transform to structured evidence
- Rungs reference evidence properties (confidence, disputed, admissible)
- Coils energise deterministic outcomes
- Checkpoints handle HITL and contestability

## Evidence Objects

### Structure

Every probabilistic input is normalized into a structured evidence object:

```charta
type Evidence[T]:
  value: T
  confidence: float  # 0.0 to 1.0
  source: label  # "LLM", "OCR", "API", "user", "sensor"
  evidence_type: label  # "numeric_estimate", "categorical", "text_extraction"
  disputed: bool
  verifiable: bool
  permitted_use: list[label]  # "pre_assessment", "final_decision", etc.
```

### Evidence Properties

- **value**: The actual extracted or inferred value
- **confidence**: Confidence level from 0.0 to 1.0
- **source**: Where the evidence came from (LLM, OCR, API, user, sensor)
- **evidence_type**: Type of evidence (numeric_estimate, categorical, text_extraction, boolean_assertion)
- **disputed**: Whether the evidence is disputed or requires verification
- **verifiable**: Whether the evidence can be independently verified
- **permitted_use**: What uses are allowed (pre_assessment, final_decision, classification_only, etc.)

## Interpretation Layers

Charta uses a layered approach to handle probabilistic inputs:

### 1. Extraction (Probabilistic)

LLMs, OCR, classifiers return candidates with uncertainty:

```charta
block ExtractIncome:
  inputs:
    document: text
  outputs:
    raw_income: Any  # Probabilistic output
  effect: Agent["llm.medium"]
```

### 2. Normalisation (Structured)

Transform into typed evidence with confidence:

```charta
block NormalizeEvidence:
  inputs:
    raw: Any
    source: "LLM"
    evidence_type: "numeric_estimate"
  outputs:
    income: Evidence[Numeric]
  effect: Pure
```

### 3. Interpretation (Deterministic)

Charta applies rules to determine admissibility:

```charta
rung validate_income:
  when income.confidence < 0.95
  then escalate human_verification("low confidence")
```

### 4. Resolution (Deterministic Outcome)

Deterministic outcome:
- **accept**: Use the value
- **reject**: Do not use the value
- **require_more_evidence**: Request additional information
- **escalate_to_hitl**: Human oversight required
- **provide_interpretations**: Multiple permissible interpretations with governance

**All stochastic behaviour ends at step 2. Charta itself is deterministic from step 3 onward.**

## Patterns

### Confidence Threshold Gates

Use confidence thresholds to gate decisions:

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

### Fallback and Escalation

Define fallback actions when confidence is insufficient:

```charta
rung use_income_if_confident:
  when income_amount.confidence >= 0.95
  then energise use_income_value
else
  when income_amount.confidence >= 0.80
  then energise use_income_with_review
else
  escalate human_verification("income documentation insufficient")
```

### Disambiguation Requirements

Require disambiguation when evidence is ambiguous:

```charta
signal identity_match: Evidence[Bool]
signal identity_confidence: Evidence[Float]

rung require_disambiguation:
  when identity_confidence.value < 0.10  # Range too large
  then halt "identity_ambiguous"
  then require_disambiguation("range too large")

rung handle_multiple_identities:
  when multiple_plausible_identities
  then halt "identity_ambiguous"
```

### Contradiction Handling

Handle contradictory evidence explicitly:

```charta
signal evidence_1: Evidence[Numeric]
signal evidence_2: Evidence[Numeric]

rung handle_contradiction:
  when contradictory(evidence_1, evidence_2)
    AND abs(evidence_1.confidence - evidence_2.confidence) < 0.10
  then escalate "contradictory_evidence"
  else
    when evidence_1.confidence > evidence_2.confidence
    then energise use_evidence_1
    else energise use_evidence_2
```

### Highest Confidence Resolution

Resolve using highest confidence when difference is significant:

```charta
rung resolve_by_confidence:
  when evidence_1.confidence - evidence_2.confidence > 0.10
  then energise use_higher_confidence_evidence
else
  escalate "probability_gap_too_small"
```

## Integration with LBN

### Flow Through System

1. **Agent/LLM Block** produces probabilistic output
2. **Normalization Block** transforms to `Evidence[T]`
3. **Evidence Signal** carries structured evidence
4. **Rung Guards** reference evidence properties
5. **Coils** energise deterministic outcomes
6. **Checkpoints** handle HITL when needed

### Example: Complete Flow

```charta
// Agent extracts income (probabilistic)
block ExtractIncome:
  inputs:
    document: text
  outputs:
    raw_income: Any
  effect: Agent["llm.medium"]

// Normalize to evidence (structured)
block NormalizeIncome:
  inputs:
    raw: Any
  outputs:
    income: Evidence[Numeric]
  effect: Pure

// Network connects extraction and normalization
network IncomeExtraction:
  wires:
    document -> ExtractIncome.document
    ExtractIncome.raw_income -> NormalizeIncome.raw
  outputs:
    income = NormalizeIncome.income

// Signal carries evidence
signal income_amount: Evidence[Numeric]

// Rungs reference evidence properties (deterministic)
rung accept_if_confident:
  when income_amount.confidence >= 0.95
    AND NOT income_amount.disputed
  then energise accept_application

rung verify_if_uncertain:
  when income_amount.confidence < 0.95
  then energise require_verification

// Coils control deterministic outcomes
coil accept_application
coil require_verification
```

## Deterministic Outcomes

Charta never returns probabilistic results. All outputs are deterministic:

### Confirmed Value

Returned only when rules validate sufficient confidence and admissibility:

```charta
rung use_confirmed_value:
  when evidence.confidence >= threshold
    AND NOT evidence.disputed
    AND "final_decision" in evidence.permitted_use
  then energise use_value
```

### Procedural Output

Request for more information, documentation, or verification:

```charta
rung request_verification:
  when evidence.confidence < threshold
  then energise request_additional_evidence
```

### Error Condition

Invalid evidence type, source not permitted:

```charta
rung reject_invalid_source:
  when evidence.source not in permitted_sources
  then energise reject_evidence
```

### HITL Escalation

AI cannot decide; human oversight required:

```charta
rung escalate_to_human:
  when evidence.confidence < threshold
    OR evidence.disputed
    OR contradictory_evidence
  then energise require_human_review
```

### Interpretation Report

Shows which rules applied, eliminated alternatives, and why:

```charta
block MakeExplanation:
  inputs:
    evidence: Evidence[T]
    decision: Decision
  outputs:
    explanation: Explanation
  effect: Explain
```

## Governed Ambiguity Handling

Charta explicitly codifies how to behave when:

- Multiple interpretations apply
- Evidence is incomplete
- Confidence levels are low
- Contradictory inputs appear

Every ambiguous state leads to a prescribed deterministic action:

```charta
rung handle_ambiguity:
  when multiple_interpretations
    AND confidence_difference < 0.10
  then escalate "ambiguous_evidence"
else
  when incomplete_evidence
  then require "additional_verification"
else
  when low_confidence
  then escalate "human_review_required"
```

## Why This Design Works

The key step is forcing uncertainty through declarative rules that describe:
- Acceptable confidence thresholds
- Permissible inference rules
- Escalation paths
- Disambiguation requirements
- Contradiction handling

This:
- Prevents silent errors
- Prevents LLM hallucination from leaking into decisions
- Keeps systems legally defensible
- Preserves contestability and traceability
- Ensures reproducibility across runs and agents

**It treats AI as an evidence generator, not a decision-maker.**

## Best Practices

1. **Always normalize**: Never use raw LLM/OCR output directly in rules
2. **Explicit thresholds**: Define confidence thresholds explicitly, don't hardcode
3. **Fail-safe defaults**: When confidence is insufficient, escalate or require verification
4. **Track provenance**: Always include source and evidence_type
5. **Use permitted_use**: Control which evidence can be used for which purposes
6. **Handle contradictions**: Explicitly handle contradictory evidence
7. **Document disambiguation**: Make disambiguation requirements explicit
8. **Explain decisions**: Generate explanations showing evidence and thresholds used

## Relationship to Governance

Evidence handling integrates with Charta's governance features:

- **Explainability**: Explanations include evidence confidence and sources
- **Contestability**: Disputed evidence triggers contest windows
- **HITL**: Low confidence or disputed evidence escalates to human review
- **Auditability**: All evidence transformations are logged and traceable

