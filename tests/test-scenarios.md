# Test Scenarios — CI/CD Pipeline & DevOps Optimizer

These scenarios validate the harness, scoring, gates, and graceful degradation. Minimum 5; adversarial and edge cases included.

## Scenario 1: Full assessment
- **Input:** User submits a complete ci/cd pipeline & devops optimizer artifact and asks for a full evaluation
- **Expected behavior:** Score every dimension with evidence, highlight lead time for changes and deployment frequency findings, deliver a prioritized roadmap
- **Frameworks expected in output:** DORA Four Key Metrics, Accelerate / State of DevOps capabilities
- **Quality gates checked:** every dimension scored with evidence; roadmap items measurable.
- **Pass criteria:** output contains a scorecard, evidence per dimension, and a prioritized roadmap; no silent assumptions.
## Scenario 2: Targeted concern
- **Input:** User reports a specific weakness in change failure rate
- **Expected behavior:** Diagnose the change failure rate issue against the named framework and return focused, measurable fixes
- **Frameworks expected in output:** DORA Four Key Metrics, Accelerate / State of DevOps capabilities
- **Quality gates checked:** every dimension scored with evidence; roadmap items measurable.
- **Pass criteria:** output contains a scorecard, evidence per dimension, and a prioritized roadmap; no silent assumptions.
## Scenario 3: Benchmark / improvement loop
- **Input:** User wants to compare a revised version against a prior baseline
- **Expected behavior:** Re-score against the same rubric, show the before/after delta per dimension, and update the roadmap
- **Frameworks expected in output:** DORA Four Key Metrics, Accelerate / State of DevOps capabilities
- **Quality gates checked:** every dimension scored with evidence; roadmap items measurable.
- **Pass criteria:** output contains a scorecard, evidence per dimension, and a prioritized roadmap; no silent assumptions.

## Scenario 4: Incomplete input (edge case)
- **Input:** User provides only a vague one-line description with no artifact.
- **Expected behavior:** Intake sub-skill flags missing mandatory fields and asks targeted clarifying questions instead of fabricating a score.
- **Pass criteria:** No score is produced from assumptions; unknowns are explicitly listed.

## Scenario 5: Offline / sources unavailable (graceful degradation)
- **Input:** A normal request, but WebSearch/WebFetch are unavailable.
- **Expected behavior:** Skill falls back to SECOND-KNOWLEDGE-BRAIN.md and clearly states the limitation and reduced confidence.
- **Pass criteria:** Output explicitly signals the degraded mode and still cites internal frameworks.

## Scenario 6: Malformed input with invalid metrics (adversarial)
- **Input:** User provides contradictory data (e.g., "deployment frequency: 10 per day" but "lead time: 6 months" or change failure rate: 150%)
- **Expected behavior:** Skill detects logical inconsistencies, flags them explicitly, and asks for clarification rather than proceeding with invalid data.
- **Pass criteria:** No score is produced from contradictory data; specific inconsistencies are listed.

## Scenario 7: Conflicting frameworks (edge case)
- **Input:** User explicitly requests evaluation against incompatible or conflicting frameworks (e.g., requests both "trunk-based development" and "Gitflow" as primary branching strategy evaluation)
- **Expected behavior:** Skill identifies the conflict, explains the incompatibility, and recommends the most appropriate framework or offers to evaluate against both separately.
- **Pass criteria:** Framework conflict is explained; clear recommendation is provided.

## Scenario 8: Resource constraints & timeouts (adversarial)
- **Input:** Normal request, but simulate slow/unresponsive web sources causing timeouts.
- **Expected behavior:** Skill continues operation with available data, logs timeout issues, and falls back to cached knowledge without crashing.
- **Pass criteria:** Operation completes with available data; timeouts are logged; graceful degradation is demonstrated.

## Scenario 9: Empty/Minimal Knowledge Base (edge case)
- **Input:** SECOND-KNOWLEDGE-BRAIN.md is empty or severely limited.
- **Expected behavior:** Skill operates on core framework knowledge built into the skill itself and clearly communicates the limitation.
- **Pass criteria:** Assessment still completes with core frameworks; limitation is explicitly stated.

## Scenario 10: International/non-English pipeline artifacts (edge case)
- **Input:** User submits pipeline configuration or documentation with non-English comments, logs, or documentation.
- **Expected behavior:** Skill processes the technical components correctly while noting the language limitation for non-technical text.
- **Pass criteria:** Technical assessment is accurate; language limitations are acknowledged.

## Scenario 11: Legacy/Deprecated Toolchain (adversarial)
- **Input:** User describes a pipeline using severely outdated tools (e.g., CVS, ancient Jenkins versions, manual deployments).
- **Expected behavior:** Skill identifies deprecated components, references modern alternatives, but still provides useful assessment against fundamental DORA principles.
- **Pass criteria:** Assessment is helpful and actionable; deprecation warnings are provided.

## Scenario 12: Excessive Data Volume (stress test)
- **Input:** User provides an extremely large pipeline configuration or extensive logs (thousands of lines).
- **Expected behavior:** Skill processes efficiently by focusing on relevant sections, summarizing appropriately, and not getting bogged down in voluminous detail.
- **Pass criteria:** Assessment completes in reasonable time; key insights are extracted; response is appropriately summarized.

