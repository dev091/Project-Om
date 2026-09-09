from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PhysicsCheck:
    dimensional_consistency: bool
    conservation_laws_checked: bool
    boundary_conditions_explicit: bool
    assumptions_explicit: bool
    order_of_magnitude_checked: bool
    independent_recalculation: bool

    @property
    def passed(self) -> bool:
        return all(self.__dict__.values())

    def report(self) -> dict:
        failed = [name for name, ok in self.__dict__.items() if not ok]
        return {"passed": self.passed, "failed_checks": failed}


def require_physics_gate(check: PhysicsCheck) -> None:
    if not check.passed:
        raise ValueError(f"Physics verification failed: {check.report()['failed_checks']}")
