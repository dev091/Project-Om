"""The seam where a model's output enters the evidence system, and the gate on it.

Two models were asked for. Neither can run here: Hermes needs an `ollama`
binary this container does not have, and Jev needs `OM_JEV_API_KEY` and
`OM_JEV_BASE_URL`, which are absent and which this project's standing
constraint forbids adding. Until now there was also nowhere for either of
them to plug in -- `providers.py` declared them and nothing consumed a
declaration.

This is that place, and it is deliberately narrow.

**A proposer sits in the generate zone and may never be its own gate.** What
it produces is a *candidate*: a claim id, a statement, and the source ids it
cites. `EvidenceProposal` carries no evidence grade and no verdict, because
grading is the reviewer's job and a proposer that grades its own output is
one zone doing two jobs.

**A proposer may cite, never mint.** Every source id it names must already be
in the index, and must be authenticated rather than identifier-only. A model
that invents a plausible citation is the failure mode this gate exists for,
and it is the one a reader is least able to catch.

**An unmeasured proposer is refused, not trusted provisionally.** Nothing has
measured the rate at which either model proposes a claim its sources do not
support. Below a single-unit accuracy of 0.5 more proposals make the index
worse, so the sign of that rate is unknown, not merely its size. Wiring up a
provider therefore changes nothing on its own: admission waits on a
measurement, which is `skills/fidelity-calibration`.

Nothing here calls a model, holds a credential, or reaches the network. The
autonomous cycle does not import this module and must not: its claim is that
it runs with no model in the path.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique

from src.council.identifiers import parse_identifier
from src.council.panel import MeasuredRate

__all__ = [
    "EvidenceProposal",
    "ProposalGate",
    "ProposalReview",
    "ProposalVerdict",
    "proposer_readiness",
]


@unique
class ProposalVerdict(Enum):
    """What the gate decided. REFUSED always carries a reason."""

    ADMITTED = "admitted"
    REFUSED = "refused"

    @property
    def permits_use(self) -> bool:
        return self is ProposalVerdict.ADMITTED


@dataclass(frozen=True)
class EvidenceProposal:
    """A candidate from a model. Deliberately cannot carry a grade.

    There is no `evidence_state` field and there will not be one. A proposer
    that grades its own output has judged in the zone that produced the work,
    and the grade would then travel downstream as though a reviewer had set
    it.
    """

    claim_id: str
    statement: str
    source_ids: tuple[str, ...]
    proposed_by: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "claim_id", parse_identifier(self.claim_id, "CLM", "claim_id")
        )
        for name in ("statement", "proposed_by"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"a proposal needs a non-empty {name}; an unattributed "
                    "proposal cannot be audited or re-measured"
                )
            object.__setattr__(self, name, value.strip())
        if isinstance(self.source_ids, (str, bytes, bytearray)):
            raise ValueError(
                "source_ids must be a sequence of ids, not a bare string; "
                "tuple('SRC:A') would silently become one id per character"
            )
        sources = tuple(self.source_ids)
        if len(set(sources)) != len(sources):
            raise ValueError(
                f"proposal {self.claim_id} cites a source more than once; "
                "repetition is not corroboration"
            )
        object.__setattr__(self, "source_ids", sources)


@dataclass(frozen=True)
class ProposalReview:
    """One decision, with the reason it was reached."""

    proposal: EvidenceProposal
    verdict: ProposalVerdict
    reason: str

    def __post_init__(self) -> None:
        if not isinstance(self.verdict, ProposalVerdict):
            raise ValueError("verdict must be a ProposalVerdict member")
        if not self.reason.strip():
            raise ValueError(
                "every verdict states its reason; a refused proposal whose "
                "reason is lost cannot teach the next cycle anything"
            )


def proposer_readiness(provider_name: str) -> dict:
    """What stands between this provider and being usable. Read-only."""
    from src.runtime.providers import ProviderUnavailable, registry, resolve

    known = registry()
    if provider_name not in known:
        raise ValueError(f"{provider_name!r} is not a declared provider")
    provider = known[provider_name]
    try:
        resolve(provider_name)
        provisioned, detail = True, "resolves in this environment"
    except ProviderUnavailable as unavailable:
        provisioned, detail = False, str(unavailable)
    return {
        "provider": provider_name,
        "locality": provider.locality.value,
        "provisioned": provisioned,
        "detail": detail,
        "required_env": tuple(provider.required_env),
        "required_binaries": tuple(provider.required_binaries),
        # Provisioning is necessary and not sufficient. Admission also needs
        # a measured proposal fidelity, which no provider here has.
        "fidelity_measured": False,
        "admits_proposals": False,
    }


class ProposalGate:
    """Decides whether a proposal may enter the index. Never writes to it.

    The gate reads and rules; applying an admitted proposal is the caller's
    step. Reading and writing in one call is the zone collapse this module
    exists to prevent.
    """

    def __init__(
        self,
        index,
        proposer_fidelity: MeasuredRate | None = None,
        max_false_proposal_rate: float = 0.05,
    ) -> None:
        if index is None:
            raise ValueError(
                "a gate with no index cannot check a citation, and would "
                "admit every invented source"
            )
        if proposer_fidelity is not None and not isinstance(
            proposer_fidelity, MeasuredRate
        ):
            raise ValueError(
                "proposer_fidelity must be a MeasuredRate; a bare float "
                "carries no interval and no run behind it"
            )
        if not 0.0 < float(max_false_proposal_rate) < 1.0:
            raise ValueError(
                "max_false_proposal_rate must be strictly between 0 and 1"
            )
        self.index = index
        self.proposer_fidelity = proposer_fidelity
        self.max_false_proposal_rate = float(max_false_proposal_rate)

    def review(self, proposal: EvidenceProposal) -> ProposalReview:
        if not isinstance(proposal, EvidenceProposal):
            raise ValueError("review takes an EvidenceProposal")

        def refuse(reason: str) -> ProposalReview:
            return ProposalReview(proposal, ProposalVerdict.REFUSED, reason)

        if self.proposer_fidelity is None:
            return refuse(
                f"{proposal.proposed_by} has no measured false-proposal rate, "
                "so the effect of admitting its output is unknown -- including "
                "its sign. See skills/fidelity-calibration."
            )
        bound = self.proposer_fidelity.upper
        if bound > self.max_false_proposal_rate:
            return refuse(
                f"{proposal.proposed_by} false-proposal rate is at most "
                f"{bound:.2%} at 95%, above the {self.max_false_proposal_rate:.2%} "
                "admission ceiling. The bound decides, not the point estimate."
            )
        if not proposal.source_ids:
            return refuse(
                f"{proposal.claim_id} cites no source; an unsourced claim is "
                "a statement, and the index already refuses those"
            )
        for source_id in proposal.source_ids:
            if not self.index.has_source(source_id):
                return refuse(
                    f"{source_id} is not in the index. A proposer may cite, "
                    "never mint: an invented citation is the failure mode a "
                    "reader is least able to catch."
                )
            if self.index.source(source_id).is_identifier_only:
                return refuse(
                    f"{source_id} is identifier-only and carries no attested "
                    "content, so it cannot support a claim"
                )
        if self.index.has_claim(proposal.claim_id):
            return refuse(
                f"{proposal.claim_id} is already in the index; a proposer "
                "does not re-assert what is held, it adds what is not"
            )
        return ProposalReview(
            proposal,
            ProposalVerdict.ADMITTED,
            f"{len(proposal.source_ids)} attested source(s) in the index, and "
            f"{proposal.proposed_by} is measured at no worse than {bound:.2%}",
        )

    def review_all(self, proposals) -> tuple[ProposalReview, ...]:
        """Review every proposal. Order is preserved and nothing short-circuits.

        One refusal must not suppress the review of the rest: the refused
        record and its reason are what the next cycle learns from.
        """
        if isinstance(proposals, (str, bytes, bytearray)):
            raise ValueError("proposals must be a sequence of EvidenceProposal")
        return tuple(self.review(proposal) for proposal in proposals)
