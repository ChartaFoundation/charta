# Evaluation Blocks in Charta

## Overview

Evaluation blocks are Pure blocks that compare measured outcomes against policy objectives to produce evaluation results. They enable evidence-based evaluation of whether rules achieve their intended outcomes.

## Standard Evaluation Blocks

### EvaluateObjective

The core evaluation block that compares an outcome to an objective target.

**Signature:**
```charta
block EvaluateObjective:
  inputs:
    objective: Objective
    outcome: Evidence[T]
    measurement_period: TimeRange
  outputs:
    evaluation: EvaluationResult
  effect: Pure
```

**Semantics:**
- Compares `outcome.value` to `objective.target.threshold`
- Uses `objective.target.direction` to determine if objective is achieved
- Inherits confidence from `outcome.confidence`
- Records timestamp and measurement period
- Links to rules via `objective.realised_by`

**Implementation:**
```charta
implementation:
  achieved = compare(
    outcome.value,
    objective.target.threshold,
    objective.target.direction
  )
  
  evaluation = EvaluationResult(
    objective_id=objective.id,
    outcome_value=outcome,
    target_value=objective.target.threshold,
    achieved=achieved,
    confidence=outcome.confidence,
    evidence=[outcome],
    timestamp=now(),
    period=measurement_period,
    linked_rules=objective.realised_by
  )
```

**Comparison Logic:**
- `direction: "increase"` → `achieved = outcome.value >= threshold`
- `direction: "decrease"` → `achieved = outcome.value <= threshold`
- `direction: "maintain"` → `achieved = abs(outcome.value - threshold) <= tolerance`

### EvaluateWithEvidence

Wraps evaluation results in evidence types to handle uncertainty.

**Signature:**
```charta
block EvaluateWithEvidence:
  inputs:
    outcome: Evidence[T]
    objective: Objective
  outputs:
    evaluation: Evidence[EvaluationResult]
  effect: Pure
```

**Semantics:**
- Calls `EvaluateObjective` internally
- Wraps result in `Evidence[EvaluationResult]`
- Inherits confidence from outcome evidence
- Enables confidence-based gating of evaluation results

**Implementation:**
```charta
implementation:
  base_evaluation = EvaluateObjective(
    objective=objective,
    outcome=outcome,
    measurement_period=current_period()
  )
  
  evaluation = Evidence(
    value=base_evaluation,
    confidence=outcome.confidence,
    source="evaluation_engine",
    evidence_type="objective_evaluation"
  )
```

### AssessPolicyEffectiveness

Aggregates multiple evaluation results to assess overall policy effectiveness.

**Signature:**
```charta
block AssessPolicyEffectiveness:
  inputs:
    evaluations: list[Evidence[EvaluationResult]]
  outputs:
    effective: Evidence[Bool]
  effect: Pure
```

**Semantics:**
- Counts how many objectives were achieved
- Computes achievement rate (achieved / total)
- Determines effectiveness (typically >= 80% achievement rate)
- Uses minimum confidence across evaluations

**Implementation:**
```charta
implementation:
  achieved_count = count(
    [e.value.achieved for e in evaluations],
    lambda x: x == true
  )
  achievement_rate = achieved_count / len(evaluations)
  min_confidence = min([e.confidence for e in evaluations])
  
  effective = Evidence(
    value=achievement_rate >= 0.80,  // Configurable threshold
    confidence=min_confidence,
    source="evaluation_aggregator",
    evidence_type="policy_effectiveness"
  )
```

## Measurement Blocks

Measurement blocks produce outcome evidence from system data, surveys, or other sources.

### MeasureProcessingTime

Measures average processing time from application data.

**Signature:**
```charta
block MeasureProcessingTime:
  inputs:
    applications: list[Application]
    period_start: Time
    period_end: Time
  outputs:
    avg_time: Evidence[Numeric]
  effect: IO
```

**Semantics:**
- Filters applications by time period
- Calculates duration for each application
- Computes mean duration
- Produces high-confidence evidence (direct measurement)

### AssessDecisionQuality

Assesses decision quality using LLM analysis.

**Signature:**
```charta
block AssessDecisionQuality:
  inputs:
    decisions: list[Decision]
    reviews: list[Review]
    appeals: list[Appeal]
  outputs:
    quality: Evidence[Float]
  effect: Agent["llm.medium"]
```

**Semantics:**
- Uses LLM to assess decision quality
- Considers reviews and appeals as quality indicators
- Produces evidence with LLM confidence (typically 0.80-0.90)
- Requires normalization to structured evidence

### SurveyRemoteAccess

Analyses survey data to determine remote access rates.

**Signature:**
```charta
block SurveyRemoteAccess:
  inputs:
    survey_data: SurveyResults
    application_data: list[Application]
  outputs:
    access_rate: Evidence[Numeric]
  effect: Agent["llm.medium"]
```

**Semantics:**
- Uses LLM to analyse survey responses
- Correlates with application data
- Produces evidence with survey analysis confidence (typically 0.75-0.85)
- Requires normalization to structured evidence

## Block Composition Patterns

### Pattern 1: Direct Evaluation

```charta
network DirectEvaluation:
  wires:
    outcome_measurement -> EvaluateObjective.outcome
    objective_def -> EvaluateObjective.objective
    current_period() -> EvaluateObjective.measurement_period
  outputs:
    evaluation = EvaluateObjective.evaluation
```

### Pattern 2: Evidence-Wrapped Evaluation

```charta
network EvidenceBasedEvaluation:
  wires:
    outcome_measurement -> EvaluateWithEvidence.outcome
    objective_def -> EvaluateWithEvidence.objective
  outputs:
    evaluation = EvaluateWithEvidence.evaluation
```

### Pattern 3: Continuous Evaluation

```charta
network ContinuousEvaluation:
  wires:
    application_data -> MeasureProcessingTime.applications
    MeasureProcessingTime.avg_time -> EvaluateWithEvidence.outcome
    objective_reduce_processing_time -> EvaluateWithEvidence.objective
  outputs:
    processing_eval = EvaluateWithEvidence.evaluation
```

### Pattern 4: Multi-Objective Aggregation

```charta
network PolicyEffectiveness:
  wires:
    processing_eval -> AssessPolicyEffectiveness.evaluations
    quality_eval -> AssessPolicyEffectiveness.evaluations
    accessibility_eval -> AssessPolicyEffectiveness.evaluations
  outputs:
    policy_effective = AssessPolicyEffectiveness.effective
```

## Integration with Control Layer

Evaluation results become signals that gate control logic:

```charta
signal processing_time_evaluation: Evidence[EvaluationResult]

rung gate_on_evaluation:
  when processing_time_evaluation.value.achieved == false
    AND processing_time_evaluation.confidence >= 0.90
  then energise adjust_processing_workflow
```

## Type System

### EvaluationResult Type

```charta
type EvaluationResult:
  objective_id: ObjectiveId
  outcome_value: Evidence[T]
  target_value: T
  achieved: bool
  confidence: float
  evidence: list[Evidence[T]]
  timestamp: Time
  period: TimeRange
  linked_rules: list[RuleRef]
```

### Evidence[EvaluationResult]

Evaluation results can be wrapped in evidence:

```charta
signal evaluation: Evidence[EvaluationResult]

// Access evaluation properties
rung check_evaluation:
  when evaluation.value.achieved == false
    AND evaluation.confidence >= 0.90
  then energise require_policy_review
```

## Best Practices

1. **Always use evidence types**: Wrap outcomes and evaluations in evidence
2. **Gate on confidence**: Only act on evaluations with sufficient confidence
3. **Link to objectives**: Always link evaluations to explicit objectives
4. **Record timestamps**: Track when evaluations occurred
5. **Track measurement periods**: Record what time period was evaluated
6. **Link to rules**: Maintain traceability from objectives to rules
7. **Aggregate carefully**: Use minimum confidence when aggregating
8. **Handle uncertainty**: Escalate when evaluation confidence is low

## Error Handling

Evaluation blocks are Pure, so they don't fail at runtime. However:

- **Missing data**: If outcome evidence is missing, evaluation cannot proceed
- **Type mismatches**: Static type checking prevents type errors
- **Invalid objectives**: Objective validation happens at compile time

## Performance Considerations

- Evaluation blocks are Pure, so they can be cached
- Evaluation results can be stored and queried
- Historical evaluations enable trend analysis
- Batch evaluation of multiple objectives is efficient
