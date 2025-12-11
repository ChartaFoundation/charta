# Evaluation and Objectives in Charta

## Overview

Charta provides mechanisms to **close the loop** between policy objectives, rule implementation, and outcome evaluation. This enables evidence-based evaluation of whether rules achieve their intended policy objectives.

## The Problem: Closing the Loop

It's one thing to code specific rules and another for those rules to create the results that are intended. We need:

1. **Explicit representation of policy objectives** - What outcomes are we trying to achieve?
2. **Measurement of actual outcomes** - What actually happened?
3. **Evaluation against objectives** - Did we achieve what we intended?
4. **Evidence-based assessment** - How confident are we in the evaluation?
5. **Feedback into control** - Can evaluation results influence rule behaviour?

## Core Concepts

### Objectives

**Objectives** are declarative statements of intended outcomes, linked to specific laws, rules, policies, or instruments.

```charta
objective reduce_processing_time:
  description: "Reduce average processing time for applications to under 30 days"
  linked_to: "EnvironmentalAct202X.Section42"
  target: {
    metric: "average_processing_time"
    threshold: 30  # days
    direction: "decrease"
  }
  measurement_period: "quarterly"
  evidence_required: true

objective increase_accessibility:
  description: "Increase accessibility of services to remote communities"
  linked_to: "ServiceDeliveryPolicy2024"
  target: {
    metric: "remote_access_rate"
    threshold: 0.85  # 85% of remote applications processed
    direction: "increase"
  }
  measurement_period: "monthly"
  evidence_required: true
```

### Outcomes

**Outcomes** are measured results that can be evaluated against objectives. Outcomes are evidence-typed to capture uncertainty and source attribution.

```charta
signal actual_processing_time: Evidence[Numeric]
signal remote_access_rate: Evidence[Numeric]
signal decision_quality_score: Evidence[Float]

// Outcomes can come from various sources
block MeasureProcessingTime:
  inputs:
    application_id: ApplicationId
    start_date: Time
    end_date: Time
  outputs:
    duration: Evidence[Numeric]
  effect: IO
  implementation:
    duration = Evidence(
      value=calculate_duration(start_date, end_date),
      confidence=1.0,  // Direct measurement
      source="system_metrics",
      evidence_type="direct_measurement"
    )

block SurveyRemoteAccess:
  inputs:
    survey_data: SurveyResults
  outputs:
    access_rate: Evidence[Numeric]
  effect: Agent["llm.medium"]
  implementation:
    raw_rate = model.analyse_survey(survey_data)
    access_rate = NormalizeEvidence(
      raw=raw_rate,
      source="LLM",
      evidence_type="survey_analysis",
      confidence=0.85  // Survey analysis has uncertainty
    )
```

### Evaluation Blocks

**Evaluation blocks** compare outcomes against objectives and produce evaluation results. See [Evaluation Blocks](evaluation-blocks.md) for detailed documentation of standard evaluation blocks.

```charta
type EvaluationResult:
  objective_id: ObjectiveId
  outcome_value: Evidence[T]
  target_value: T
  achieved: bool
  confidence: float  // Confidence in the evaluation itself
  evidence: list[Evidence[T]]  // Evidence used in evaluation
  timestamp: Time
  period: TimeRange

block EvaluateObjective:
  inputs:
    objective: Objective
    outcome: Evidence[T]
    measurement_period: TimeRange
  outputs:
    evaluation: EvaluationResult
  effect: Pure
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
      confidence=outcome.confidence,  // Inherit from outcome evidence
      evidence=[outcome],
      timestamp=now(),
      period=measurement_period
    )
```

### Evaluation Signals and Coils

Evaluation results become signals that can gate control logic:

```charta
signal objective_achieved(objective_id)
signal objective_not_achieved(objective_id)
signal evaluation_confidence_low(objective_id)
signal requires_evaluation_review(objective_id)

coil adjust_policy_parameters(objective_id)
coil escalate_policy_review(objective_id)
coil continue_current_approach(objective_id)

// Gate rule execution based on evaluation
rung gate_on_evaluation:
  when NO objective_achieved("reduce_processing_time")
    AND evaluation_confidence_low("reduce_processing_time")
  then energise requires_evaluation_review("reduce_processing_time")
  then de_energise allow_auto_processing  // Safety gate
```

## Integration Patterns

### Pattern 1: Continuous Evaluation

Evaluate objectives continuously as outcomes are measured:

```charta
network ContinuousEvaluation:
  wires:
    application_metrics -> MeasureProcessingTime.application_id
    MeasureProcessingTime.duration -> EvaluateObjective.outcome
    objective_reduce_processing_time -> EvaluateObjective.objective
  outputs:
    evaluation = EvaluateObjective.evaluation

// Trigger evaluation when measurement period completes
rung trigger_evaluation:
  when NO measurement_period_complete("quarterly")
    AND NO evaluation_pending("reduce_processing_time")
  then energise run_evaluation("reduce_processing_time")
```

### Pattern 2: Evidence-Based Evaluation

Use evidence handling to manage uncertainty in evaluation:

```charta
signal processing_time_evaluation: Evidence[EvaluationResult]

block EvaluateWithEvidence:
  inputs:
    outcome: Evidence[Numeric]
    objective: Objective
  outputs:
    evaluation: Evidence[EvaluationResult]
  effect: Pure
  implementation:
    base_evaluation = EvaluateObjective(
      objective=objective,
      outcome=outcome,
      measurement_period=current_period()
    )
    // Evaluation confidence depends on outcome confidence
    evaluation = Evidence(
      value=base_evaluation,
      confidence=outcome.confidence,  // Inherit uncertainty
      source="evaluation_engine",
      evidence_type="objective_evaluation"
    )

// Gate decisions on evaluation confidence
rung require_high_confidence_evaluation:
  when processing_time_evaluation.confidence < 0.90
  then energise requires_evaluation_review("reduce_processing_time")
  then escalate human_review("evaluation_uncertainty")
```

### Pattern 3: Feedback Control

Use evaluation results to adjust rule parameters or behaviour:

```charta
signal processing_time_target: Numeric  // Adjustable parameter
coil adjust_processing_parameters

rung feedback_control:
  when NO objective_not_achieved("reduce_processing_time")
    AND processing_time_evaluation.confidence >= 0.90
    AND actual_processing_time.value > processing_time_target
  then energise adjust_processing_parameters
  then update_parameter(
    "processing_time_target",
    value=actual_processing_time.value * 0.95  // Reduce by 5%
  )

// Safety gate: require human approval for significant changes
checkpoint ParameterAdjustment(parameter_name):
  require: human_approval_for(parameter_name)
  triggers:
    - adjust_processing_parameters
    - parameter_change_magnitude > 0.10  // More than 10% change
  timeout: 7d
  escalate_to: "policy_team"
```

### Pattern 4: Multi-Objective Evaluation

Evaluate multiple objectives and handle trade-offs:

```charta
signal processing_time_achieved: Bool
signal accessibility_achieved: Bool
signal cost_within_budget: Bool

rung evaluate_all_objectives:
  when NO objective_achieved("reduce_processing_time")
    AND NO objective_achieved("increase_accessibility")
    AND NO cost_within_budget
  then energise all_objectives_met
else
  when NO objective_achieved("reduce_processing_time")
    AND NO objective_achieved("increase_accessibility")
  then energise trade_off_detected
  then escalate policy_review("objectives_conflict")
```

## Linking to Law/Policy/Rules

### Explicit Links

Objectives explicitly link to the legal/policy instruments they realise:

```charta
objective reduce_processing_time:
  description: "Reduce average processing time for applications to under 30 days"
  linked_to: [
    "EnvironmentalAct202X.Section42",
    "ServiceDeliveryPolicy2024.Objective3"
  ]
  realised_by: [
    "rule: EligibilityRules",
    "rule: ProcessingWorkflow"
  ]
  evaluation_method: "direct_measurement"
```

### Evaluation as Evidence

Evaluation results become evidence that can be used in governance:

```charta
signal policy_effective: Evidence[Bool]

block AssessPolicyEffectiveness:
  inputs:
    evaluations: list[EvaluationResult]
  outputs:
    effective: Evidence[Bool]
  effect: Pure
  implementation:
    achieved_count = count(evaluations, lambda e: e.achieved)
    achievement_rate = achieved_count / len(evaluations)
    effective = Evidence(
      value=achievement_rate >= 0.80,  // 80% of objectives met
      confidence=min([e.confidence for e in evaluations]),
      source="evaluation_aggregator",
      evidence_type="policy_effectiveness"
    )

// Use in governance decisions
rung gate_policy_continuation:
  when NO policy_effective
    AND policy_effective.confidence >= 0.90
  then energise continue_policy
else
  when NO policy_effective
    AND policy_effective.confidence >= 0.90
  then energise require_policy_review
```

## Architecture Integration

### Store Extension

The store (σ) is extended to include evaluation state:

```
σ : (Sig ∪ Coil) → {0, 1} ∪ Evidence[T] ∪ EvaluationResult
```

### Execution Model Integration

Evaluation integrates into the scan cycle:

1. **Read Phase**: Environment provides outcome measurements
2. **Block Phase**: 
   - Measurement blocks compute outcomes
   - Evaluation blocks compare outcomes to objectives
3. **Rung Phase**: Rungs reference evaluation results
4. **Update Phase**: Coils update based on evaluation
5. **Action Phase**: Actions triggered based on evaluation (e.g., parameter adjustment, policy review)

### Introspection APIs

Extend introspection to support evaluation queries:

```charta
// Query evaluation results
show evaluations for objective "reduce_processing_time"
show evaluation_history for period "2024-Q1"
show objectives_not_achieved
show evaluation_confidence_summary

// Trace from objective to outcomes
trace_objective "reduce_processing_time"
  → shows: linked rules, measured outcomes, evaluation results

// Trace from rule to objectives
trace_rule "EligibilityRules"
  → shows: which objectives this rule contributes to, evaluation status
```

## Scope Considerations

### Is This Scope Creep?

**No** - Evaluation and objectives are a natural extension because:

1. **Aligns with existing patterns**: Uses evidence types, blocks, signals, coils
2. **Complements law-as-code**: Objectives link rules to policy intent
3. **Enhances governance**: Evaluation provides evidence for explainability and contestability
4. **Closes the loop**: Enables feedback from outcomes back to control

### What's In Scope

- **Declarative objectives**: First-class language construct
- **Evaluation blocks**: Pure blocks that compare outcomes to objectives
- **Evaluation signals/coils**: Integration with control layer
- **Evidence-based evaluation**: Uncertainty handling through evidence types
- **Feedback control**: Evaluation results can influence rule parameters

### What's Out of Scope (For Now)

- **Optimisation algorithms**: Charta doesn't optimise parameters automatically
- **Machine learning models**: Evaluation doesn't train models
- **Statistical analysis**: Basic comparison only, not advanced analytics
- **Visualisation**: Evaluation results are data, not visualisations

## Example: Complete Flow

```charta
module permit_processing_with_evaluation

context: "Process environmental permit applications with evaluation against policy objectives"

// Objectives
objective reduce_processing_time:
  description: "Reduce average processing time to under 30 days"
  linked_to: "EnvironmentalAct202X.Section42"
  target: {
    metric: "average_processing_time"
    threshold: 30
    direction: "decrease"
  }
  measurement_period: "quarterly"

objective maintain_decision_quality:
  description: "Maintain decision quality score above 0.85"
  linked_to: "QualityFramework2024"
  target: {
    metric: "decision_quality_score"
    threshold: 0.85
    direction: "maintain"
  }
  measurement_period: "monthly"

// Outcome measurements
signal avg_processing_time: Evidence[Numeric]
signal decision_quality: Evidence[Float]

block MeasureProcessingTime:
  inputs:
    applications: list[Application]
  outputs:
    avg_time: Evidence[Numeric]
  effect: IO
  implementation:
    durations = [calc_duration(a) for a in applications]
    avg_time = Evidence(
      value=mean(durations),
      confidence=1.0,
      source="system_metrics",
      evidence_type="direct_measurement"
    )

block AssessDecisionQuality:
  inputs:
    decisions: list[Decision]
    reviews: list[Review]
  outputs:
    quality: Evidence[Float]
  effect: Agent["llm.medium"]
  implementation:
    raw_score = model.assess_quality(decisions, reviews)
    quality = NormalizeEvidence(
      raw=raw_score,
      source="LLM",
      evidence_type="quality_assessment",
      confidence=0.88
    )

// Evaluation
signal processing_time_evaluation: Evidence[EvaluationResult]
signal quality_evaluation: Evidence[EvaluationResult]

network EvaluateObjectives:
  wires:
    avg_processing_time -> EvaluateObjective.outcome
    objective_reduce_processing_time -> EvaluateObjective.objective
    decision_quality -> EvaluateObjective.outcome
    objective_maintain_decision_quality -> EvaluateObjective.objective
  outputs:
    processing_eval = EvaluateObjective.evaluation
    quality_eval = EvaluateObjective.evaluation

// Control based on evaluation
signal objective_achieved(objective_id)
signal evaluation_confidence_low(objective_id)

rung gate_on_evaluation:
  when NO objective_achieved("reduce_processing_time")
    AND processing_time_evaluation.confidence >= 0.90
  then energise adjust_processing_workflow
else
  when NO evaluation_confidence_low("reduce_processing_time")
  then energise require_evaluation_review("reduce_processing_time")
  then escalate human_review("evaluation_uncertainty")

// Feedback control
coil adjust_processing_workflow

rung feedback_control:
  when NO objective_not_achieved("reduce_processing_time")
    AND processing_time_evaluation.confidence >= 0.90
    AND avg_processing_time.value > 30
  then energise adjust_processing_workflow
  then update_parameter("auto_approval_threshold", increase_by=0.05)

checkpoint ParameterAdjustment(parameter_name):
  require: human_approval_for(parameter_name)
  triggers:
    - adjust_processing_workflow
  timeout: 7d
  escalate_to: "policy_team"
```

## Best Practices

1. **Explicit objectives**: Always declare objectives explicitly, don't infer from rules
2. **Link to policy**: Connect objectives to specific laws/policies/instruments
3. **Evidence-based**: Use evidence types for outcomes and evaluations
4. **Confidence thresholds**: Gate feedback control on evaluation confidence
5. **Human oversight**: Require human approval for significant parameter changes
6. **Periodic evaluation**: Evaluate objectives at regular intervals
7. **Traceability**: Maintain links from objectives → rules → outcomes → evaluations
8. **Document trade-offs**: Explicitly handle conflicts between objectives

## Benefits

- **Closes the loop**: Rules can be evaluated against their intended outcomes
- **Evidence-based**: Evaluation uses the same evidence system as rule execution
- **Governance**: Evaluation provides evidence for explainability and contestability
- **Feedback**: Evaluation results can influence rule behaviour (with appropriate safeguards)
- **Transparency**: Explicit links between policy objectives and rule implementation
- **Accountability**: Clear traceability from objectives to outcomes to evaluations
