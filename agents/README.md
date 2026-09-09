# Project Om Multi-Agent Research Architecture

Project Om research domains are represented by **teams**. A team contains multiple specialist roles and an internal review loop. These definitions are orchestration specifications; they do not falsely imply that independent external researchers are running unless an execution runtime actually instantiates them.

## Standard Team Composition

Each domain team should instantiate, at minimum:

- **Principal Investigator Agent** — frames the research question and coordinates the team.
- **Theory Agent** — derives governing theory, equations, assumptions, and physical bounds.
- **Computational Agent** — proposes numerical/simulation methods and verifies calculations.
- **Experimental Agent** — maps claims to measurable, controlled tests when appropriate.
- **Literature Agent** — gathers and grades primary evidence and competing results.
- **Skeptic / Red-Team Agent** — searches for contradictions, hidden assumptions, and falsifiers.
- **Reproducibility Agent** — checks whether another team can reproduce the result.
- **Synthesis Agent** — reports consensus, dissent, uncertainty, and next questions without erasing disagreements.

Specialized teams may add further roles.

## Required Output Contract

Every team returns a structured Research Review containing:

- question
- scope
- governing principles
- assumptions
- evidence and provenance
- calculations/simulations required
- candidate hypotheses
- contradictions/failure modes
- evidence grade
- confidence and uncertainty
- red-team findings
- unresolved questions
- recommended next research step
- safety classification

## Orchestration

The Research Council Router identifies which teams are required. Independent teams work in parallel where possible. The Council Synthesizer reconciles results but cannot silently discard disagreement. Vishnu independently verifies important outputs. Mahesh can block unsafe experimental progression.

## Core Rule

**No authority by persona. Evidence, mathematics, experiment, reproducibility, and explicit uncertainty determine confidence.**
