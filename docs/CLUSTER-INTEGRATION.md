# Cluster Integration: Software DevOps Skills

## Overview

This document describes the integration of the **cicd-devops-optimizer** skill with other skills in the `software-devops` cluster, enabling shared sub-skill reuse and standardized outputs.

## Cluster Skills Map

### Primary Skill: cicd-devops-optimizer
**ID:** 102
**Purpose:** Audit CI/CD pipelines and DevOps practices on speed, stability, and automation.
**Key Sub-skills:**
- `sub-evaluation-framework-selector` — Select governing standards
- `sub-scoring-engine` — Multi-dimensional scoring
- `sub-improvement-roadmap` — Prioritized improvement planning
- `sub-bottleneck-tracer` — Critical path analysis

### Related Cluster Skills

#### 1. infrastructure-as-code-auditor
**ID:** 101
**Purpose:** Audit infrastructure as code for security, compliance, and best practices.
**Shared Sub-skills:**
- `sub-evaluation-framework-selector` — Reuses framework selection logic
- `sub-scoring-engine` — Reuses multi-dimensional scoring approach
- **Shared:** Scoring dimensions, evidence hierarchy, quality gates

#### 2. security-compliance-scanner
**ID:** 103
**Purpose:** Scan code and infrastructure for security vulnerabilities and compliance issues.
**Shared Sub-skills:**
- `sub-improvement-roadmap` — Reuses roadmap generation with effort/impact
- `sub-scoring-engine` — Reuses vulnerability severity scoring
- **Shared:** Remediation prioritization, success metric definitions

#### 3. performance-optimization-advisor
**ID:** 104
**Purpose:** Analyze system performance and provide optimization recommendations.
**Shared Sub-skills:**
- `sub-bottleneck-tracer` — Reuses bottleneck identification logic
- `sub-improvement-roadmap` — Reuses optimization roadmap
- **Shared:** Time-saving estimates, constraint identification

## Shared Components

### 1. Evaluation Framework Selector

**Reusable by:** All cluster skills that need framework-grounded assessment.

**Interface:**
```yaml
Inputs:
  - artifact_metadata: Object
  - sub_domain: String (e.g., "ci/cd", "iac", "security")
Outputs:
  - selected_frameworks: Array[{name, citation, checklist}]
  - rationale: String
Quality Gate: At least one named framework with citation
```

**Implementations:**
- `cicd-devops-optimizer`: DORA, Accelerate, Continuous Delivery
- `infrastructure-as-code-auditor`: CIS Benchmarks, NIST, CSAF
- `security-compliance-scanner`: OWASP, NIST, SOC2

### 2. Scoring Engine

**Reusable by:** All cluster skills that produce numerical assessments.

**Interface:**
```yaml
Inputs:
  - normalized_profile: Object
  - framework_rubric: Object
Outputs:
  - dimension_scores: Array[{dimension, score, evidence}]
  - weighted_total: Number
  - ranked_weaknesses: Array[{dimension, severity, evidence}]
Quality Gate: Every dimension has numeric score AND evidence
```

**Scoring Schema (Standardized):**
```json
{
  "dimension": "Lead time for changes",
  "score": 45,
  "max_score": 100,
  "band": "C",
  "evidence": "Based on DORA elite performers benchmark...",
  "framework": "DORA Four Key Metrics",
  "confidence": 0.85
}
```

### 3. Improvement Roadmap

**Reusable by:** All cluster skills that provide actionable recommendations.

**Interface:**
```yaml
Inputs:
  - scored_weaknesses: Array
  - user_constraints: Object
Outputs:
  - roadmap: Array[{title, effort, impact, success_metric, category}]
Quality Gate: Every item has effort, impact, and measurable success metric
```

**Roadmap Schema (Standardized):**
```json
{
  "id": "rec-001",
  "title": "Implement automated testing",
  "category": "quick_win",
  "effort": "2-3 days",
  "impact": "high",
  "estimated_improvement": "+20% deployment frequency",
  "success_metric": "Test automation coverage > 80%",
  "dependencies": [],
  "framework_reference": "Continuous Delivery (Humble & Farley)"
}
```

### 4. Bottleneck Tracer

**Reusable by:** Skills that analyze flow or process efficiency.

**Interface:**
```yaml
Inputs:
  - pipeline_stages: Array
  - durations: Object
  - failure_points: Array
Outputs:
  - ranked_bottlenecks: Array[{stage, impact, time_saving_potential}]
  - critical_path: Array[stage]
Quality Gate: Largest bottleneck identified with supporting numbers
```

## Cross-Skill Communication

### Skill Handoff Protocol

When one skill's output becomes another skill's input:

1. **Format:** Use standardized JSON schemas
2. **Metadata:** Include source skill ID, timestamp, version
3. **Validation:** Schema validation before handoff
4. **Error Handling:** Graceful degradation on missing fields

**Example Handoff:**
```json
{
  "source_skill_id": 102,
  "source_skill_name": "cicd-devops-optimizer",
  "timestamp": "2026-06-22T14:30:00Z",
  "data": {
    "identified_bottlenecks": [...],
    "infrastructure_impact": [...]
  },
  "handoff_to": ["infrastructure-as-code-auditor", "performance-optimization-advisor"]
}
```

### Shared Knowledge Base

All cluster skills can reference:
- `SECOND-KNOWLEDGE-BRAIN.md` — Living domain knowledge
- Common evaluation frameworks citations
- Shared evidence hierarchy

## Integration Examples

### Example 1: Pipeline + Infrastructure Audit

**User:** "Audit our entire delivery pipeline and infrastructure"

**Flow:**
1. `cicd-devops-optimizer` scores pipeline
2. Passes infrastructure-related findings to `infrastructure-as-code-auditor`
3. Both use shared `sub-scoring-engine` for consistency
4. Combined report with cross-referenced findings

### Example 2: Security + Performance

**User:** "Optimize deployment for both security and speed"

**Flow:**
1. `cicd-devops-optimizer` identifies deployment bottleneck
2. `security-compliance-scanner` evaluates security gates at bottleneck
3. `performance-optimization-advisor` proposes optimization
4. `sub-improvement-roadmap` generates unified plan

## Version Compatibility

**Current Schema Version:** 1.0.0

**Backwards Compatibility:**
- Skills must support previous minor versions (0.x.x)
- Breaking changes require major version increment

**Schema Location:** `docs/schemas/v1/`
- `scoring-output.json`
- `roadmap-output.json`
- `bottleneck-analysis.json`

## Future Reuse Opportunities

### Candidate Sub-skills for Extraction

1. **Evidence Gatherer** — Aggregate and cite evidence across domains
2. **Framework Library** — Centralized framework metadata
3. **Metric Calculator** — Standardized DORA and other metric calculations
4. **Report Generator** — Consistent report formatting

### Proposed Cluster Skills

1. **observability-auditor** — Monitoring and alerting assessment
2. **devops-maturity-assessor** — Organizational capability evaluation
3. **release-automation-validator** — Release process validation

## Maintenance

**Updating this document:**
- When adding new cluster skills
- When modifying shared sub-skills
- When schema versions change

**Review schedule:** Quarterly
