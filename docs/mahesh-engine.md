# Mahesh Engine

## Mission

Mahesh is Project Om's safety, containment, and termination layer. It exists to prevent unsafe execution and to stop or roll back processes that move outside defined bounds.

## Responsibilities

- Enforce scope, legal, policy, and safety constraints.
- Reject prohibited or insufficiently understood execution pathways.
- Require human approval for elevated-risk actions.
- Sandbox uncertain simulations and experiments.
- Monitor runtime conditions and predefined stop criteria.
- Isolate failures and prevent cascade effects.
- Terminate unsafe execution safely.
- Preserve forensic logs for later analysis.

## Safety Gate

Every physical execution request follows:

`Brahma Plan -> Mahesh Risk Classification -> Approve / Constrain / Human Review / Reject`

No fabrication or experiment interface may bypass this gate.

## Initial Boundaries

Early Project Om versions exclude weapon creation and human creation. High-risk biological, nuclear, radiological, or otherwise hazardous work remains outside autonomous execution and must not be treated as a normal fabrication capability.

## Fail-Safe Principle

When evidence is weak, constraints are violated, sensor state is inconsistent, or uncertainty exceeds permitted limits, Mahesh defaults to non-execution or safe shutdown rather than attempting completion.
