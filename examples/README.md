# Charta Examples

Real-world examples demonstrating Charta language features and patterns.

## Examples

### submission-review.charta

Environmental submission review system demonstrating:
- Agent orchestration (summariser, classifier, risk_screener)
- MCP tool integration (hansard, knowledge_base)
- Governance interlocks and safety gates
- Explainability with explanation gates
- Contestability with appeal windows
- HITL checkpoints
- Cost governance

### permit-assessment.charta

Permit application assessment system demonstrating:
- Rules-as-code integration (PermitAssessment, EligibilityRules)
- Legal provenance tracking
- HITL with delegate review requirements
- Appeal rights and contest windows
- Decision lifecycle management
- Explanation with legal basis

### evidence-handling.charta

Evidence handling system demonstrating:
- LLM extraction → evidence normalization
- Confidence threshold gates
- Deterministic collapse patterns
- Escalation to HITL for low confidence
- Contradiction handling
- Disambiguation requirements

## Running Examples

Examples are provided in textual Charta syntax. To run:

1. Compile to IR: `charta compile example.charta -o example.ir.json`
2. Run on VM: `charta run example.ir.json`

(Implementation pending - see ROADMAP.md)

## Pattern Library

These examples demonstrate common patterns:

- **Fail-safe gates**: Governance interlocks that drop coils on violations
- **HITL checkpoints**: Mandatory human review with timeouts and escalation
- **Contest windows**: Appeal rights with timer-based windows
- **Explanation gates**: Decisions cannot exit system without explanations
- **Cost governance**: Budget constraints with fallback strategies
- **Rules integration**: Rules-as-code engines as blocks
- **Agent orchestration**: Multiple agents coordinated through networks

## Adding Examples

When adding new examples:

1. Use clear, descriptive module names
2. Include comprehensive comments
3. Demonstrate specific patterns or features
4. Update this README with a brief description
5. Ensure examples compile and validate

