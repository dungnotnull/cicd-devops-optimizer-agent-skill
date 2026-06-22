# CLAUDE.md — CI/CD Pipeline & DevOps Optimizer

**Skill name:** `cicd-devops-optimizer`
**Tagline:** Audit a CI/CD pipeline & DevOps practice on speed, stability, and automation.
**Source idea:** #102 (cluster: `software-devops`)
**Current phase:** Phase 4 — Testing & Validation (initial build complete)

## Problem This Skill Solves
Teams suffer slow, flaky pipelines and manual gates that throttle delivery. They need a DORA-grounded audit identifying bottlenecks and automation gaps.

## Harness Flow Summary
1. **sub-evaluation-framework-selector** → Bind the audit to named, citable technical standards so findings are defensible.
2. **sub-scoring-engine** → Produce a transparent, dimension-by-dimension score (0-100 or band) with evidence for every sub-score.
3. **sub-improvement-roadmap** → Convert weaknesses into a sequenced, effort/impact-ranked action plan the user can execute.
4. **sub-bottleneck-tracer** → Quantify where lead time is actually lost so optimization targets the real constraint, not a guess.
5. **main (synthesis)** → assemble the scored deliverable + prioritized roadmap and run final quality gates.

## Gates
No safety/compliance gate applies to this cluster; standard quality gates still apply.

## Sub-skills
- `skills/sub-evaluation-framework-selector.md` — Select the governing devops-delivery standards/heuristics for this evaluation.
- `skills/sub-scoring-engine.md` — Multi-dimensional scoring of the pipeline against the selected framework.
- `skills/sub-improvement-roadmap.md` — Prioritized improvement roadmap for the pipeline with effort/impact.
- `skills/sub-bottleneck-tracer.md` — Trace the critical path through the pipeline to find the dominant bottleneck.

## Tools Required
WebSearch, WebFetch, Read, Write, Bash

## Knowledge Sources
- [DORA / DevOps Research](https://dora.dev)
- [Google Cloud DevOps](https://cloud.google.com/devops)
- [SLSA framework](https://slsa.dev)
- [CD Foundation](https://cd.foundation)

ArXiv / research categories crawled: cs.SE

## Supporting Tools
- `tools/knowledge_updater.py` — crawl4ai pipeline that refreshes `SECOND-KNOWLEDGE-BRAIN.md` weekly from the sources above.

## Active Development Tasks
- [x] Scaffold deliverables and sub-skills
- [x] Define scoring dimensions against named frameworks
- [ ] Expand `SECOND-KNOWLEDGE-BRAIN.md` with first crawl batch
- [ ] Add 3 more adversarial test scenarios
- [ ] Wire shared cluster sub-skills for reuse

## Reference Docs
- `PROJECT-detail.md` — full technical spec
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` — phase roadmap
- `SECOND-KNOWLEDGE-BRAIN.md` — living domain knowledge base
