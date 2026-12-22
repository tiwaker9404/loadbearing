"""The loan file: facts, judgement calls, and the coverage they add up to."""
import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Call:
    """A judgement someone (or an AI) made when adding up the cash flow.

    `used` is the amount in the file. `cautious` is the lowest amount a careful underwriter might allow instead,
    often zero. The answer below holds for anything in between.
    """

    name: str
    used: float
    cautious: float = 0.0
    source: str = ""

    def __post_init__(self):
        if self.cautious > self.used:
            raise ValueError(f"{self.name}: the cautious amount is higher than the one used")

    @property
    def at_stake(self):
        return round(self.used - self.cautious, 2)


@dataclass
class Loan:
    amount: float
    rate: float  # yearly, 0.1025 for 10.25%
    years: int

    @property
    def yearly_payment(self):
        n, r = self.years * 12, self.rate / 12
        monthly = self.amount / n if r == 0 else self.amount * r / (1 - (1 + r) ** -n)
        return round(monthly, 2) * 12


@dataclass
class Deal:
    name: str
    minimum: float  # the lowest coverage allowed, such as 1.25
    facts: dict[str, float]
    calls: list[Call]
    loans: list[Loan] = field(default_factory=list)

    @property
    def payments(self):
        return round(sum(loan.yearly_payment for loan in self.loans), 2)

    @property
    def cash_flow(self):
        return round(sum(self.facts.values()) + sum(c.used for c in self.calls), 2)

    @property
    def coverage(self):
        return self.cash_flow / self.payments

    @property
    def room(self):
        """Dollars of cash flow above the minimum. Below zero, the loan fails."""
        return round(self.cash_flow - self.minimum * self.payments, 2)


def load(path) -> Deal:
    raw = json.loads(Path(path).read_text())
    raw["calls"] = [Call(**c) for c in raw["calls"]]
    raw["loans"] = [Loan(**x) for x in raw["loans"]]
    return Deal(**raw)
