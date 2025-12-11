# Agents in Charta

## Overview

Agents are **first-class language constructs** in Charta, not libraries or abstractions. They are language-level primitives that represent autonomous behaviours with capabilities, memory scope, and trust levels.

## Agent Declaration

### Basic Structure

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

### Components

#### Profile

The **profile** specifies the cognition model:

```charta
profile: "llm.medium"
```

Common profiles:
- `"llm.small"` - Fast, cost-effective
- `"llm.medium"` - Balanced performance
- `"llm.large"` - High capability
- `"hybrid"` - Combination of LLM and rule-based
- `"ruleset"` - Pure rule-based

#### Trust Level

The **trust_level** indicates how much autonomy the agent has:

```charta
trust_level: "bounded"  # or "guarded" or "open"
```

- **bounded**: Limited autonomy, outputs checked
- **guarded**: Requires additional verification
- **open**: Full autonomy (use with caution)

#### Memory

The **memory** configuration defines retention:

```charta
memory:
  scope: "task"        # or "session", "project", "persistent"
  retain_for: "24h"    # Retention period
```

Scopes:
- **task**: Memory cleared after task completion
- **session**: Memory persists for session duration
- **project**: Memory persists for project lifetime
- **persistent**: Memory never cleared (with governance)

#### Capabilities

The **capabilities** define what the agent accepts and produces:

```charta
capabilities:
  accepts: submission(text)
  yields: summary(text), key_points(list[text])
```

This forms a type contract for the agent.

#### Governance

Agents can have embedded governance rules:

```charta
agent risk_screener:
  profile: "hybrid"
  trust_level: "guarded"
  governance:
    require_human_review_if: decision_risk_score >= 0.4
  capabilities:
    accepts: summary(text), themes(list[label])
    yields: risk_flags(list[label]), decision_risk_score(float)
```

## Using Agents

### As Blocks

Agents appear as blocks in networks:

```charta
network SubmissionReview:
  wires:
    s -> Summariser.s
    Summariser.summary -> Classifier.summary
  outputs:
    summary = Summariser.summary
    themes = Classifier.themes
```

### In Pipelines

Agents are invoked in pipeline steps:

```charta
pipeline standard_review:
  on new_submission as s:
    step summarise:
      sum = summariser(s).summary
    step classify:
      cls = classifier(sum)
```

### With Governance Gates

Agents are gated by governance coils:

```charta
coil allow_agent_call

rung allow_ai_calls:
  when NO governance_ok AND NC hazard_detected
  then energise allow_agent_call

// Agent blocks check allow_agent_call before executing
```

## Agent Coordination

The Charta runtime automatically coordinates multiple agents:

- **Sequential**: Agents execute in dependency order
- **Parallel**: Independent agents can execute concurrently
- **Competitive**: Multiple agents can compete (first result wins)
- **Collaborative**: Agents share context and results

## Effect System

Agents have effects tracked by the type system:

```charta
block Summariser:
  effect: Agent["llm.medium"]
```

Effects enable:
- **Safety checking**: "No agent effect in safety-critical path"
- **Cost tracking**: Track which agents are used
- **Governance**: Enforce agent usage policies

## Memory Management

### Explicit Scoping

```charta
agent summariser:
  memory:
    scope: "task"
    retain_for: "24h"
```

### Declarative Forgetting

```charta
forget s raw after "30d"
```

Memory is managed according to:
- Scope (task/session/project/persistent)
- Retention period
- Explicit forget directives
- Governance rules

## Trust and Safety

### Trust Levels

- **bounded**: Outputs are validated, limited autonomy
- **guarded**: Requires human review for high-risk outputs
- **open**: Full autonomy (rarely used)

### Safety Constraints

Agents with `Agent` effect cannot influence safety-critical coils:

```charta
critical(system_ok)

// Static analysis ensures:
// If critical(c) and B influences c, then eff(B) ∈ {Pure, Ruleset[..]}
```

## Examples

### Simple Agent

```charta
agent classifier:
  profile: "llm.small"
  trust_level: "bounded"
  memory:
    scope: "session"
    retain_for: "7d"
  capabilities:
    accepts: summary(text)
    yields: themes(list[label]), sentiment(label)
```

### Agent with Governance

```charta
agent risk_screener:
  profile: "hybrid"
  trust_level: "guarded"
  memory:
    scope: "project"
    retain_for: "90d"
  governance:
    require_human_review_if: decision_risk_score >= 0.4
  capabilities:
    accepts: summary(text), themes(list[label])
    yields: risk_flags(list[label]), decision_risk_score(float)
```

### Agent Network

```charta
network RiskAssessment:
  wires:
    s -> Summariser.s
    Summariser.summary -> Classifier.summary
    Summariser.summary -> RiskScreener.summary
    Classifier.themes -> RiskScreener.themes
  outputs:
    summary = Summariser.summary
    themes = Classifier.themes
    risk_score = RiskScreener.risk_score
    risk_flags = RiskScreener.flags
```

## Best Practices

1. **Start with bounded trust**: Increase only when validated
2. **Use appropriate profiles**: Match capability to need
3. **Set retention carefully**: Balance utility vs privacy
4. **Gate with governance**: Always check governance_ok before agent calls
5. **Track effects**: Use effect system for safety
6. **Document capabilities**: Clear accepts/yields contracts

## Integration with LLMs

Agents abstract LLM calls:

- **Profile selection**: Runtime chooses appropriate model
- **Cost tracking**: Built-in cost monitoring
- **Error handling**: Automatic retries and fallbacks
- **Caching**: Results cached according to memory scope

## MCP Integration

Agents can use MCP tools:

```charta
agent summariser:
  profile: "llm.medium"
  capabilities:
    accepts: submission(text)
    yields: summary(text)
  tools:
    - mcp.hansard
    - mcp.knowledge_base("policy_guidelines_v3")
```

The runtime automatically:
- Discovers available MCP tools
- Infers types from MCP manifests
- Handles authentication and retries
- Chains tool calls as needed

