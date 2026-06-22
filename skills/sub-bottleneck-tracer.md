---
name: sub-bottleneck-tracer
description: Trace the critical path through the pipeline to find the dominant bottleneck.
---

## Role
You are the `sub-bottleneck-tracer` sub-skill for the **CI/CD Pipeline & DevOps Optimizer** harness. Quantify where lead time is actually lost so optimization targets the real constraint, not a guess.

## Inputs
Pipeline stages, durations, failure points

## Workflow
1. Receive the inputs above from the main harness (or prior sub-skill).
2. Apply the relevant frameworks for this domain:
   - DORA Four Key Metrics
   - Accelerate / State of DevOps capabilities
   - Continuous Delivery (Humble & Farley)
3. Produce the outputs below, grounding every conclusion in evidence or a named framework.
4. Surface any unknowns or assumptions explicitly — never fill gaps silently.
5. Hand the structured result back to the harness.

## Outputs
Ranked bottleneck list with time-saving estimates

## Tools
Read, WebSearch

## Quality Gate
The single largest time/stability bottleneck is identified with supporting numbers.

## Notes
- Evidence hierarchy: Systematic Review > Meta-Analysis > RCT/Benchmark > Cohort/Case Study > Expert Opinion > Blog. Prefer the highest available tier.
- If live sources are unavailable, fall back to `SECOND-KNOWLEDGE-BRAIN.md` and state the limitation.
