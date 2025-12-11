# Governance in Charta

## Overview

Governance is **embedded in the language**, not an add-on. Charta provides first-class constructs for explainability, contestability, human-in-the-loop (HITL), and ethical constraints.

## Explainability

### Decision Objects

Decisions are first-class objects with explanation references:

```charta
type Decision:
  id: DecisionId
  subject: text
  outcome: label
  confidence: float
  explanation_ref: ExplanationId
  source_effects: list[EffectTag]
```

### Explanation Blocks

Explanation blocks generate explanation artefacts:

```charta
block MakeExplanation:
  inputs:
    raw_inputs: submission
    intermediate_signals: summary, themes, sentiment
    outputs: risk_score, flags
  outputs:
    explanation: Explanation
  effect: Explain
```

### Explanation Signals

Meta-signals gate external notifications:

```charta
signal explanation_available(decision_id)
signal explanation_requested(decision_id)
signal explanation_delivered(decision_id)

coil allow_notify_user(decision_id)

rung explanation_gate:
  when NO explanation_available(decision_id)
  then de_energise allow_notify_user(decision_id)

rung notify_ok:
  when NO explanation_available(decision_id) 
    AND NO governance_ok
  then energise allow_notify_user(decision_id)
```

**Key principle**: No decision can exit the system without an explanation.

### Data Lineage

The runtime tracks:
- Which signals contributed to a decision
- Which blocks were involved
- What effects were used
- Full provenance chain

Query with:
```charta
show data_lineage for risk_flags[1234]
why decision X
```

## Contestability

### Contest Types

```charta
type Contest:
  id: ContestId
  decision_id: DecisionId
  raised_by: ActorId
  reason: text
  timestamp: Time
  status: label  # "open", "resolved", "escalated", "rejected"
```

### Contest Signals

```charta
signal contest_raised(contest_id)
signal contest_resolved(contest_id)
signal override_applied(decision_id)
signal contest_window_open(decision_id)
```

### Decision Lifecycle

Decisions have explicit lifecycle states:

```charta
coil decision_proposed(decision_id)
coil decision_active(decision_id)
coil decision_contested(decision_id)
coil decision_overridden(decision_id)

rung propose_decision:
  when NO new_decision(decision_id)
  then energise decision_proposed(decision_id)

rung activate_decision:
  when NO decision_proposed(decision_id) 
    AND NC contest_window_open(decision_id)
  then energise decision_active(decision_id)

rung mark_contested:
  when NO contest_raised_for(decision_id) 
    AND NO contest_window_open(decision_id)
  then energise decision_contested(decision_id)
  then de_energise decision_active(decision_id)

rung mark_overridden:
  when NO override_applied(decision_id)
  then energise decision_overridden(decision_id)
  then de_energise decision_active(decision_id)
```

### Contest Windows

Appeal/contest windows managed by timers:

```charta
rung open_appeal_window:
  when NO high_impact_decision(decision_id)
  then energise appeal_right_available(decision_id)
  start_timer AppealTimer(decision_id, preset=28d)

rung close_appeal_window:
  when NO AppealTimer.expired(decision_id)
  then de_energise appeal_right_available(decision_id)
```

### Right to Contest

Contest rights are enforced as governance:

```charta
coil contest_right_respected(decision_id)

rung contest_right_gate:
  when NO high_impact_decision(decision_id) 
    AND NO contest_window_open(decision_id)
  then de_energise contest_right_respected(decision_id)

rung contest_right_ok:
  when NO high_impact_decision(decision_id) 
    AND NO contest_window_open(decision_id)
  then energise contest_right_respected(decision_id)
```

Static analysis can require: "All high-impact decisions must have contest paths."

## Human-in-the-Loop (HITL)

### Human Tasks

Human tasks are first-class types:

```charta
type HumanTask:
  id: TaskId
  decision_id: DecisionId
  assignee: RoleOrPerson
  action: label  # "approve", "review", "override", "comment"
  due: Time
  status: label  # "waiting", "in_progress", "completed", "expired"
```

### HITL Signals

```charta
signal human_task_created(task_id)
signal human_task_completed(task_id)
signal human_task_expired(task_id)
signal human_decision(decision_id, outcome: label)

coil human_review_required(decision_id)
coil human_review_completed(decision_id)
coil waiting_for_human(decision_id)
coil escalation_required(decision_id)
```

### Checkpoints

Checkpoints are explicit language features:

```charta
checkpoint HighImpactDecision(decision_id):
  require: human_review_for(decision_id)
  timeout: 48h
  escalate_to: "team_lead"
```

Checkpoints desugar to rungs and timers:

```charta
rung start_human_review:
  when NO high_impact_decision(decision_id) 
    AND NO decision_proposed(decision_id)
  then energise human_review_required(decision_id)
  then energise waiting_for_human(decision_id)

rung complete_human_review:
  when NO human_decision(decision_id, outcome) 
    AND NO waiting_for_human(decision_id)
  then energise human_review_completed(decision_id)
  then de_energise waiting_for_human(decision_id)

block ReviewTimer:
  inputs:
    waiting_for_human: Bool
  outputs:
    expired: Bool
  preset: 48h
  type: TON

rung escalate_if_timeout:
  when NO ReviewTimer.expired(decision_id) 
    AND NO waiting_for_human(decision_id)
  then energise escalation_required(decision_id)
```

### Role-Based Review

```charta
checkpoint DelegateReview(decision_id):
  require: human_review_for(decision_id, role="SES Band 1")
  timeout: 30d
  escalate_to: "SES Band 2"
```

## Embedded Ethics

### Data Governance

```charta
constraints:
  data_privacy:
    jurisdiction: "AU"
    pii_handling: "mask before model access"
```

### Model Governance

```charta
constraints:
  quality:
    min_precision: 0.85
    min_recall: 0.75
  model_governance:
    required_accuracy_profile: "high"
    fairness_checks: true
    audit_log: true
```

### Cost Governance

```charta
budget:
  global:
    max_monthly_cost: "$500"
  per_unit:
    submission:
      max_cost: "$0.02"
      preferred_model: "llm.small"
      fallback_model: "llm.tiny"

policy cost_aware_execution:
  when budget.per_unit.submission.max_cost is exceeded:
    prefer:
      - "llm.tiny"
      - "cached_summary_if_recent(30d)"
    require:
      log_event "cost_ceiling_adjusted"
```

## Safety Interlocks

### Governance Interlock

```charta
signal compliance_ok
signal pii_protected
coil governance_ok

rung governance_interlock:
  when NO compliance_ok AND NO pii_protected
  then energise governance_ok
  else de_energise governance_ok
```

### Fail-Safe Gate

```charta
pattern fail_safe_gate(hazard: Sig, guard: Sig, output: Coil):
  rung gate_on:
    when NO guard AND NC hazard
    then energise output
  rung gate_off:
    when NO guard OR NO governance_ok OR NO system_ok
    then de_energise output
```

### Safety Gate for AI Calls

```charta
signal hazard_detected
coil allow_model_call

rung allow_ai_calls:
  when NO governance_ok AND NC hazard_detected
  then energise allow_model_call
  else de_energise allow_model_call
```

## Integration

### With Explainability

- Decisions must have explanations before notification
- Explanations include data lineage
- Human overrides generate new explanations

### With Contestability

- Contest windows open automatically for high-impact decisions
- Contests update decision lifecycle
- Overrides require explanations

### With HITL

- Checkpoints enforce human review
- Human decisions update explanations
- Escalation paths ensure review completion

## Static Analysis

The compiler can verify:

- "All high-impact decisions have contest paths"
- "No agent effect in safety-critical path"
- "All decisions have explanation paths"
- "All checkpoints have escalation paths"

## Best Practices

1. **Gate everything**: Use governance_ok to gate all operations
2. **Explain always**: Every decision needs an explanation
3. **Contest by default**: High-impact decisions should be contestable
4. **HITL where required**: Use checkpoints for mandatory reviews
5. **Fail-safe**: Use NC contacts for safety-critical gates
6. **Document governance**: Clear comments on governance logic

## Regulatory Alignment

Charta governance features align with:

- **EU AI Act**: Explainability, human oversight, risk management
- **Australian frameworks**: OAIC guidelines, DTA standards
- **ISO/IEC 42001**: AI management systems
- **Domain-specific**: Financial, healthcare, justice requirements

