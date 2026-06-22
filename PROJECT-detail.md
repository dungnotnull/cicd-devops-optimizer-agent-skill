# PROJECT-detail.md — CI/CD Pipeline & DevOps Optimizer

## Executive Summary
`cicd-devops-optimizer` turns Claude into a staff DevOps/platform engineer who optimizes delivery pipelines at scale. It runs a research-first harness that intakes the user's case, binds it to named world-renowned frameworks, scores it on 8 dimensions, and returns a prioritized improvement roadmap with effort/impact. The skill is self-improving: `tools/knowledge_updater.py` continuously refreshes its knowledge base from authoritative sources.

## Problem Statement
Teams suffer slow, flaky pipelines and manual gates that throttle delivery. They need a DORA-grounded audit identifying bottlenecks and automation gaps.

## Target Users & Use Cases
- Primary: practitioners and non-experts who need an expert-grade, evidence-based assessment of their ci/cd pipeline & devops optimizer artifact.
- Trigger examples:
  - User says: "Full assessment" → skill score every dimension with evidence, highlight lead time for changes and deployment frequency findings, deliver a prioritized roadmap
  - User says: "Targeted concern" → skill diagnose the change failure rate issue against the named framework and return focused, measurable fixes
  - User says: "Benchmark / improvement loop" → skill re-score against the same rubric, show the before/after delta per dimension, and update the roadmap

## Harness Architecture
```
intake/requirements
    │  evaluation-framework-selector → scoring-engine → improvement-roadmap → bottleneck-tracer → synthesis
    ▼
[named frameworks] → [multi-dimensional scoring] → [prioritized roadmap] → [quality/compliance gates] → DELIVERABLE
```

## Evaluation Frameworks (world-renowned, citable)
- **DORA Four Key Metrics** — Delivery performance benchmarking
- **Accelerate / State of DevOps capabilities** — Capability maturity
- **Continuous Delivery (Humble & Farley)** — Pipeline design principles
- **Trunk-based development** — Branching/integration health
- **Supply-chain security (SLSA levels)** — Build-integrity maturity

## Scoring Dimensions
1. Lead time for changes
2. Deployment frequency
3. Change failure rate
4. MTTR
5. Pipeline reliability (flakiness)
6. Test automation depth
7. Security/scan gating
8. Rollback & progressive delivery

## Full Sub-Skill Catalog
### `sub-evaluation-framework-selector`
- **Purpose:** Bind the audit to named, citable technical standards so findings are defensible.
- **Inputs:** Artifact metadata, sub-domain
- **Outputs:** Selected standard set with citations and the checklist each implies
- **Tools:** Read, WebSearch, WebFetch
- **Quality gate:** At least one named standard selected with citation and mapped checklist.
### `sub-scoring-engine`
- **Purpose:** Produce a transparent, dimension-by-dimension score (0-100 or band) with evidence for every sub-score.
- **Inputs:** Normalized profile, selected framework + rubric
- **Outputs:** Per-dimension scores, weighted total, strengths, and ranked weaknesses each tied to evidence
- **Tools:** Read, WebSearch
- **Quality gate:** Every dimension has a numeric score AND a one-line evidence/justification; no unscored dimension.
### `sub-improvement-roadmap`
- **Purpose:** Convert weaknesses into a sequenced, effort/impact-ranked action plan the user can execute.
- **Inputs:** Scored weaknesses, user constraints
- **Outputs:** Prioritized roadmap (Quick wins / Major projects / Long-term) with effort, impact, and success metric per item
- **Tools:** Read, Write
- **Quality gate:** Every recommendation has effort, impact, and a measurable success criterion.
### `sub-bottleneck-tracer`
- **Purpose:** Quantify where lead time is actually lost so optimization targets the real constraint, not a guess.
- **Inputs:** Pipeline stages, durations, failure points
- **Outputs:** Ranked bottleneck list with time-saving estimates
- **Tools:** Read, WebSearch
- **Quality gate:** The single largest time/stability bottleneck is identified with supporting numbers.

## Skill File Format Specification
Each skill file uses YAML frontmatter (`name`, `description`) followed by: Role & Persona, Workflow (Harness Flow), Sub-skills Available, Tools, Output Format, Quality Gates. `skills/main.md` is the harness entry point and invokes the sub-skills above in order.

## E2E Execution Flow
1. Parse the user request and uploaded artifact(s).
2. Run intake/requirements sub-skill; flag unknowns (no silent assumptions).
3. (No safety gate for this cluster.)
4. Select governing framework(s) and rubric.
5. Score every dimension with cited evidence.
6. Generate the prioritized roadmap (effort/impact + success metric).
7. Run quality/devil's-advocate review.
8. Synthesize the final professional deliverable; pass all quality gates before display.

## SECOND-KNOWLEDGE-BRAIN Integration
- Sources: DORA / DevOps Research, Google Cloud DevOps, SLSA framework, CD Foundation
- ArXiv categories: cs.SE
- Search queries: "DORA metrics continuous delivery", "ci cd pipeline optimization", "build supply chain security"
- Append format: dated entries with Title, Authors, Year, Venue, DOI/Link, Relevance.

## Supporting Tools Spec
`tools/knowledge_updater.py`: crawl4ai → fetch → parse → score (recency × relevance) → dedupe (URL/DOI hash) → append to `SECOND-KNOWLEDGE-BRAIN.md`. Schedule: weekly cron.

## Quality Gates (must all pass before output)
- Every scored dimension has evidence.
- At least one named framework cited.
- Roadmap items each have effort, impact, and a measurable success metric.
- Devil's-advocate review passed.

## Test Scenarios
1. **Full assessment** — Input: User submits a complete ci/cd pipeline & devops optimizer artifact and asks for a full evaluation → Expected: Score every dimension with evidence, highlight lead time for changes and deployment frequency findings, deliver a prioritized roadmap
2. **Targeted concern** — Input: User reports a specific weakness in change failure rate → Expected: Diagnose the change failure rate issue against the named framework and return focused, measurable fixes
3. **Benchmark / improvement loop** — Input: User wants to compare a revised version against a prior baseline → Expected: Re-score against the same rubric, show the before/after delta per dimension, and update the roadmap

## Key Design Decisions
1. Scoring is always bound to named, citable frameworks — never ad hoc.
2. Intake forbids silent assumptions; unknowns are surfaced.
3. Roadmap is effort/impact-ranked and measurable.
4. Knowledge base is self-updating for trend alignment.
5. Devil's-advocate review is mandatory before output.
