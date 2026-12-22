"""python -m loadbearing deal.json [--minimum 1.15] [--checked "Legal fees=21500" ...]"""
import argparse

from .deal import load
from .rests import next_check, rests_on


def main():
    parser = argparse.ArgumentParser(prog="loadbearing", description="Which judgement calls is this approval resting on?")
    parser.add_argument("deal")
    parser.add_argument("--minimum", type=float, help="use a different minimum coverage")
    parser.add_argument("--checked", nargs="*", default=[], metavar="NAME=AMOUNT", help="calls already settled")
    args = parser.parse_args()
    deal = load(args.deal)
    if args.minimum:
        deal.minimum = args.minimum
    checked = {name: float(amount) for name, amount in (c.rsplit("=", 1) for c in args.checked)}
    answer = rests_on(deal, checked)

    print(f"{deal.name}: coverage {deal.coverage:.2f} as filed, minimum {deal.minimum:.2f}, room ${deal.room:,.0f}")
    print(f"Now: {'passes' if answer.passes else 'fails'}{', and nothing left can change that' if answer.settled else ''}\n")
    for call in answer.alone:
        print(f"breaks it alone     ${call.at_stake:>9,.0f}  {call.name}{'' if call.source else '  (no document)'}")
    for group in answer.together:
        print(f"breaks it together  ${sum(c.at_stake for c in group):>9,.0f}  {' + '.join(c.name for c in group)}")
    for call in answer.harmless:
        print(f"can't change it     ${call.at_stake:>9,.0f}  {call.name}")
    if first := next_check(answer):
        print(f"\nCheck next: {first.name} ({first.source or 'no document in the file'})")


if __name__ == "__main__":
    main()
