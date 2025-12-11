# Law-as-Code Integration

## Overview

Charta integrates with law-as-code and rules-as-code systems, providing a **procedural control layer** that governs when and how legal rules are invoked, who may act, what must be explained, and when humans must review.

## Three Layers

### 1. Normative Layer

Legislation, regulation, policy, standards - the source of truth.

### 2. Rules Layer

Machine-executable logic that encodes legal tests:
- Tax calculations
- Eligibility criteria
- Thresholds and conditions
- Time periods

Implemented using:
- OpenFisca
- Catala
- Drools
- Oracle Policy Automation
- Custom rule engines

### 3. Control Layer (Charta)

Procedural control that governs:
- When and how rules are invoked
- Who is allowed to act
- What must be explained
- When humans must review
- How contestation and override operate
- How to handle failures or conflicting rules

## Rules as Blocks

Rules engines become **Ruleset blocks** in Charta:

```charta
block EligibilityRules:
  inputs:
    app: ApplicantData
  outputs:
    outcome: EligibilityResult
  effect: Ruleset["EnvironmentalAct202X.Part4.Div2"]
  implementation:
    outcome = ruleset.evaluate(app)
```

### Ruleset Block Characteristics

- **Inputs**: Facts/data needed for rule evaluation
- **Outputs**: Eligibility results, obligations, entitlements
- **Effect**: `Ruleset["legal_reference"]`
- **Implementation**: Calls the rules engine

## Signals from Rules

When a rule engine runs, it emits facts and obligations. In Charta these become signals:

```charta
signal eligible_for_stream_A(application_id)
signal must_request_further_info(application_id)
signal decision_deadline_due(application_id)
signal rights_affected(application_id)
```

### Mapping Rule Outputs to Signals

```charta
block EligibilityRules:
  inputs:
    app: Application
  outputs:
    outcome: EligibilityOutcome
  effect: Ruleset["EnvAct.Part4.Div2"]

rung update_eligibility_signals:
  when NO rules_evaluated(application_id)
  then
    if EligibilityRules.eligible:
      energise eligible_for_stream_A(application_id)
    if EligibilityRules.more_info_required:
      energise must_request_further_info(application_id)
```

## Procedural Control

Charta encodes the **procedural side** of law:

### Deadlines

```charta
signal decision_deadline_due(application_id)

block DeadlineTimer:
  inputs:
    application_received: Bool
  outputs:
    deadline_due: Bool
  preset: 30d
  type: TON

rung check_deadline:
  when NO DeadlineTimer.deadline_due(application_id)
  then energise decision_deadline_due(application_id)
```

### Notice Periods

```charta
signal notice_sent(application_id)
coil send_notice(application_id)

rung send_notice:
  when NO decision_made(application_id)
    AND NO notice_sent(application_id)
  then energise send_notice(application_id)
```

### Mandatory Consultation

```charta
signal consultation_completed(application_id)
coil require_consultation(application_id)

rung require_consultation:
  when NO high_impact_application(application_id)
    AND NC consultation_completed(application_id)
  then energise require_consultation(application_id)
```

### Escalation Paths

```charta
signal escalation_required(application_id)
coil escalate_to_minister(application_id)

rung escalate:
  when NO high_value_application(application_id)
    AND NO decision_deadline_due(application_id)
  then energise escalate_to_minister(application_id)
```

## Legal Provenance

### Legal References

```charta
type LegalRef:
  act: text
  section: text

type AssessmentDecision:
  id: DecisionId
  outcome: label
  legal_basis: list[LegalRef]
  explanation_ref: ExplanationId
```

### Tracking Legal Basis

Rules engines can provide:
- Which provisions fired
- Which facts were used
- Legal references

Charta carries this through:

```charta
block PermitAssessment:
  inputs:
    app: Application
  outputs:
    decision: AssessmentDecision
  effect: Ruleset["PermitRulesV5"]
  implementation:
    decision = ruleset.evaluate(app)
    // Ruleset attaches legal_basis automatically
```

Explanation blocks include legal basis:

```charta
block MakeExplanation:
  inputs:
    decision: AssessmentDecision
    legal_basis: list[LegalRef]
  outputs:
    explanation: Explanation
  effect: Explain
  implementation:
    explanation = generate_explanation(decision, legal_basis)
```

## Appeal and Contest Rights

### Appeal Windows

```charta
coil appeal_right_available(decision_id)
coil appeal_received(decision_id)
coil appeal_decided(decision_id)

rung open_appeal_window:
  when NO high_impact_decision(decision_id)
  then energise appeal_right_available(decision_id)
  start_timer AppealTimer(decision_id, preset=28d)

rung close_appeal_window:
  when NO AppealTimer.expired(decision_id)
  then de_energise appeal_right_available(decision_id)
```

### Contestability

```charta
signal contest_window_open(decision_id)
signal contest_raised(contest_id)

rung mark_contested:
  when NO contest_raised_for(decision_id) 
    AND NO contest_window_open(decision_id)
  then energise decision_contested(decision_id)
  then de_energise decision_active(decision_id)
```

## HITL Requirements from Law

Where the law demands: "This type of decision must be made by a delegate at Level X"

```charta
checkpoint DelegateReview(decision_id):
  require: human_review_for(decision_id, role="SES Band 1")
  timeout: 30d
  escalate_to: "SES Band 2"
```

This checkpoint:
- Desugars to rungs and timers
- Becomes part of the formal control spec
- Is machine-enforceable
- Is auditable

## Integration Architecture

```
[Application Services] 
    ↓ Events
[Charta Control Service]
    ↓ Commands
[Rule Engines / Law-as-Code]
    ↓ Results
[Charta Control Service]
    ↓ Coils
[Human Task UI / Notification Service]
```

### Data Flow

1. **Application received**: Event → Charta signal
2. **Charta reacts**: Evaluates rungs → energises `run_ruleset_*` coil
3. **Rule engine executes**: Adapter calls rules engine → returns result
4. **Charta integrates**: Updates signals → evaluates rungs → opens HITL checkpoint
5. **Human review**: Human Task UI shows decision → human approves/overrides
6. **Charta finalises**: Updates decision lifecycle → energises `notify_applicant`
7. **Appeal window**: Timer opens appeal window → manages contest rights

## Regulatory Control Layer

### Vision

Charta becomes a **reusable, authoritative regulatory control layer**:

1. **Agencies publish**:
   - Statute/sections
   - Machine-readable rule logic
   - **Charta procedural program** (signals, rungs, coils, checkpoints, HITL, timers)

2. **System integrators**:
   - Feed events into Charta as signals
   - Read coil outputs that tell them what to do
   - Systems become thin shells around Charta

3. **Benefits**:
   - Eliminates repetitive business analysis
   - Centralises statutory logic
   - Guarantees compliance
   - Standardises behaviour across channels and vendors

### Example: Published Specification

```charta
// Published by agency for Scheme X
module scheme_x_control

// Signals that systems must provide
signal application_received(application_id)
signal data_complete(application_id)

// Coils that systems must observe
coil send_info_request(application_id)
coil notify_applicant(decision_id)
coil human_review_required(decision_id)

// Procedural requirements
rung require_info:
  when NO must_request_further_info(application_id)
  then energise send_info_request(application_id)

checkpoint HighImpactDecision(decision_id):
  require: human_review_for(decision_id)
  timeout: 48h
  escalate_to: "team_lead"

// Appeal rights
rung open_appeal_window:
  when NO high_impact_decision(decision_id)
  then energise appeal_right_available(decision_id)
  start_timer AppealTimer(decision_id, preset=28d)
```

Systems that implement this specification are compliant by construction.

## Born-Digital Legislation

If legislation is drafted with computational form in mind:

- **Rules** → rule engines and Ruleset blocks
- **Procedures** → Charta rungs, timers, checkpoints, networks
- **Rights/obligations** → dedicated coils and checkpoints

You can publish, alongside the Act:
- A rules specification (rules DSL)
- A Charta control specification that:
  - Documents how processes must run
  - Is executable by the VM
  - Can be audited by regulators and implementers

## Best Practices

1. **Separate concerns**: Rules encode "what is legally true", Charta encodes "how decisions are made"
2. **Track provenance**: Always attach legal_basis to decisions
3. **Gate with governance**: Rules can only run when governance_ok
4. **Enforce procedures**: Use Charta to enforce deadlines, notices, reviews
5. **Document rights**: Explicit appeal/contest windows
6. **Publish specifications**: Make Charta programs the authoritative control spec

## Benefits

- **Reduced BA overhead**: One-time analysis, reusable specification
- **Guaranteed compliance**: Systems that follow Charta outputs are compliant
- **Auditable**: Machine-checkable evidence of procedural adherence
- **Standardised**: Uniform behaviour across all channels and vendors
- **Future-proof**: Independent of vendor-specific toolkits

