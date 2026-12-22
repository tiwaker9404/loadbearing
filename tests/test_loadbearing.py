import random
from itertools import product

import pytest

from bench.run import make
from loadbearing.deal import Call, Deal, Loan, load
from loadbearing.rests import next_check, rests_on

EXAMPLE = "examples/cedar_ridge.json"


def names(calls):
    return [c.name for c in calls]


def test_the_payment_matches_a_loan_worked_by_hand():
    # $100,000 at 12% over 10 years is the textbook $1,434.71 a month.
    assert Loan(100_000, 0.12, 10).yearly_payment == pytest.approx(1434.71 * 12)
    assert Loan(120_000, 0, 10).yearly_payment == 12_000


def test_the_example():
    deal = load(EXAMPLE)
    answer = rests_on(deal)
    assert round(deal.coverage, 2) == 1.31 and answer.passes and not answer.settled
    assert names(answer.alone) == ["Legal fees, called one-time", "Buyer's salary"]
    assert len(answer.together) == 3 and all(len(g) == 2 for g in answer.together)
    assert names(answer.harmless) == ["Seller's phone plan"]


def test_the_old_minimum_rests_on_no_single_call():
    deal = load(EXAMPLE)
    deal.minimum = 1.15
    assert rests_on(deal).alone == []


def test_checking_calls_settles_it():
    deal = load(EXAMPLE)
    ok = {c.name: c.used for c in deal.calls}
    some = {k: ok[k] for k in ["Buyer's salary", "Legal fees, called one-time", "Seller's sister on payroll", "Truck repair, called one-time"]}
    answer = rests_on(deal, some)
    assert answer.passes and answer.settled and next_check(answer) is None
    answer = rests_on(deal, {"Legal fees, called one-time": 0})
    assert not answer.passes and answer.settled


def test_exactly_at_the_minimum_passes():
    deal = Deal("edge", 1.0, {"base": 12_000}, [Call("a", 500), Call("b", 0)], [Loan(120_000, 0, 10)])
    assert deal.room == 500
    assert rests_on(deal).settled and rests_on(deal, {"a": 0}).passes
    assert not rests_on(deal, {"a": -0.01}).passes


def test_bad_input_is_refused():
    with pytest.raises(ValueError):
        Call("a", used=5, cautious=10)
    with pytest.raises(ValueError):
        rests_on(load(EXAMPLE), {"no such call": 1})


def test_against_every_combination():
    """Work the answer out the slow way: try every mix of used and cautious amounts."""
    rng = random.Random(7)
    for _ in range(150):
        deal = make(rng)
        need = round(deal.minimum * deal.payments, 2)
        fails = {}
        for mix in product([0, 1], repeat=len(deal.calls)):
            cash = sum(deal.facts.values()) + sum(c.cautious if m else c.used for c, m in zip(deal.calls, mix))
            fails[mix] = round(cash - need, 2) < 0
        matters = {c.name for i, c in enumerate(deal.calls)
                   if any(fails[m] != fails[m[:i] + (1 - m[i],) + m[i + 1:]] for m in fails)}
        alone = {c.name for i, c in enumerate(deal.calls) if fails[tuple(int(j == i) for j in range(len(deal.calls)))]}
        answer = rests_on(deal)
        assert set(names(answer.alone)) == alone
        assert set(names(answer.harmless)) == {c.name for c in deal.calls} - matters
        assert answer.settled == (not any(fails.values()))
