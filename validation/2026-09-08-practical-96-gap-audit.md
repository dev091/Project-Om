# Practical-96 Gap Audit — 2026-09-08

## Objective
Raise Project Om's practical research capability toward an internal **96/100 target** without self-certifying unsupported capability.

## External evidence reviewed

1. *The Hitchhiker's Guide to Autonomous Research: A Survey of Scientific Agents* (IEEE TPAMI, 2026) — emphasizes capability maturity, scientific commitments, workflow integration, evaluation, and reliability under realistic conditions. DOI: 10.1109/TPAMI.2026.3721500
2. *Autonomous Research Agents: A Survey of AI Scientists and the Verification Gap* (2026) — reports that reproducibility-grade and claim-verification artifacts lag behind code release; highlights auditability, novelty verification, seeds/traces, and human review gaps. https://arxiv.org/abs/2608.05179
3. *AutoResearchBench: Benchmarking AI Agents on Complex Scientific Literature Discovery* (2026) — shows scientific literature discovery remains extremely difficult for current agents, motivating dedicated evidence retrieval and verification benchmarks. https://arxiv.org/abs/2604.25256
4. *SciExplore* (ACL Findings 2026) — evaluates scientific navigation, ambiguous retrieval, missing-reference completion, and cross-source synthesis; performance degrades sharply with research complexity. https://aclanthology.org/2026.findings-acl.1117/
5. *A multi-agent system for automating scientific discovery* (Nature, 2026) — demonstrates value of integrating literature-search and data-analysis agents in a semi-autonomous scientific workflow. DOI: 10.1038/s41586-026-10652-y
6. *SciAgentArena* (2026) — finds agents perform better on well-specified workflows than on open-ended novelty and self-directed research. https://arxiv.org/abs/2606.12736
7. AI4S-Benchmark — emphasizes hard, verifiable, frontier scientific tasks with domain-expert verification. https://ai4sbench.org/

## Gaps found in Project Om

### G1. A code-level defect existed in the benchmark harness
`src/council/benchmark.py` referenced a non-existent `ResearchQualityScore` type. This could have prevented the benchmark stack from importing.

**Fix:** replaced it with the actual `QualityAssessment` type and strengthened fail-closed certification with calibration and blinded/external requirements.

### G2. Confidence calibration was not executable
Research-99 required uncertainty discipline but lacked a direct calibration metric.

**Fix:** added `src/council/calibration.py` with Brier scoring, high-confidence-error detection, and a fail-closed calibration report.

### G3. Independent review did not have an executable quorum gate
The executor contract supported isolated runs but did not enforce minimum cross-team review or red-team presence.

**Fix:** added `src/council/quorum.py` with minimum agent/team thresholds, red-team requirements, uncited-confidence limits, and preserved dissent.

### G4. Core quality components lacked executable regression tests
Architecture without tests can silently regress.

**Fix:** added `tests/test_research_stack.py` covering quality scoring, reproducibility fingerprints, physics gates, confidence calibration, and fail-closed benchmark behavior.

## Practical-96 target criteria

Project Om may be rated **Practical-96 candidate** only when all of the following have execution evidence:

- core test suite passes;
- real literature retrieval is used on representative cases and citations are verified;
- independent review quorum is satisfied on consequential cases;
- calibration is measured on labeled benchmark cases;
- relevant physics/math gates pass;
- at least one real simulation adapter is validated where simulation is required;
- benchmark cases include external/blinded evaluation;
- reproducibility manifests are complete and reruns reproduce conclusions within defined tolerances;
- Vishnu and Mahesh gates pass.

## Current conclusion
The architecture is stronger than before and one real implementation defect was corrected. Practical capability is **not certified at 96% yet** because literature, model-execution, simulation, and blinded benchmark evidence still need to be run and measured. This file intentionally prevents progress-by-claim rather than progress-by-evidence.
