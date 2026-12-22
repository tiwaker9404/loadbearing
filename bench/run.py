"""python -m bench.run: does the answer hold, and how many calls need checking before it can't change?

The deals are made up. How many checks you save depends on the deals, so treat those numbers as an example. The part
that has to be exact is that a settled answer never turns out wrong.
"""
import json
import random
from pathlib import Path
from statistics import mean

from loadbearing.deal import Call, Deal, Loan
from loadbearing.rests import next_check, rests_on

DEALS = 2000


def make(rng):
    loan = Loan(rng.randrange(300_000, 3_000_000, 10_000), rng.uniform(0.09, 0.115), 10)
    calls = []
    for i in range(rng.randint(4, 9)):
        used = round(rng.lognormvariate(9.4, 0.8), 2)
        calls.append(Call(f"call {i + 1}", used, round(used * rng.choice([0, 0, 0, 0.5]), 2), "x"))
    base = loan.yearly_payment * rng.uniform(1.25, 1.55) - sum(c.used for c in calls)
    return Deal("made up", 1.25, {"base": round(base, 2)}, calls, [loan])


def checks_needed(deal, truth, choose):
    checked = {}
    while not (answer := rests_on(deal, checked)).settled:
        call = choose(answer, [c for c in deal.calls if c.name not in checked])
        checked[call.name] = truth[call.name]
    return len(checked), answer.passes


def main():
    rng = random.Random(50108)
    orders = {
        "in the order they're listed": lambda answer, left: left[0],
        "most at stake first": lambda answer, left: next_check(answer),
    }
    counts, wrong, harmless_wrong = {k: [] for k in orders}, 0, 0
    total, resting = 0, 0
    for _ in range(DEALS):
        deal = make(rng)
        # What the underwriter would allow for each call if they looked: usually the amount used, sometimes less.
        truth = {c.name: c.used if rng.random() < 0.75 else round(rng.uniform(c.cautious, c.used), 2) for c in deal.calls}
        really = round(sum(deal.facts.values()) + sum(truth.values()) - deal.minimum * deal.payments, 2) >= 0
        for name, choose in orders.items():
            n, passes = checks_needed(deal, truth, choose)
            counts[name].append(n)
            wrong += passes != really
        first = rests_on(deal)
        resting += bool(first.alone)
        total += len(deal.calls)
        for call in first.harmless:  # changing it must never matter, whatever the others turn out to be
            others = {c.name: rng.choice([c.used, c.cautious]) for c in deal.calls if c is not call}
            harmless_wrong += len({rests_on(deal, {**others, call.name: v}).passes for v in (call.used, call.cautious)}) > 1
    out = {"deals": DEALS, "calls per deal": total / DEALS, "settled answers that were wrong": wrong,
           "harmless calls that mattered": harmless_wrong, "deals resting on a single call": resting,
           "checks needed": {k: mean(v) for k, v in counts.items()}}
    print(json.dumps(out, indent=1))
    Path(__file__).with_name("results.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
