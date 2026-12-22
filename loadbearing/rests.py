"""Which calls can change the answer?

The room above the minimum is a plain sum, so a set of calls breaks the approval when the dollars at stake in it add up
to more than the room. The smallest such sets are what the approval rests on. A call in none of them can't change the
answer, whatever happens to the others.
"""
from dataclasses import dataclass
from itertools import combinations

from .deal import Call, Deal


@dataclass
class Answer:
    passes: bool
    settled: bool  # nothing still open can change it
    alone: list[Call]  # each of these breaks the approval by itself
    together: list[tuple[Call, ...]]  # these break it only as a group
    harmless: list[Call]  # these can't change it


def breaking_sets(calls: list[Call], room: float) -> list[tuple[Call, ...]]:
    """Every smallest set of calls that uses up more than the room."""
    found: list[tuple[int, ...]] = []
    for size in range(1, len(calls) + 1):
        for group in combinations(range(len(calls)), size):
            if any(set(smaller) <= set(group) for smaller in found):
                continue
            if round(sum(calls[i].at_stake for i in group), 2) > room:
                found.append(group)
    return [tuple(calls[i] for i in group) for group in found]


def rests_on(deal: Deal, checked: dict[str, float] | None = None) -> Answer:
    """`checked` holds the calls the underwriter has settled, with the amount they allowed."""
    checked = checked or {}
    unknown = set(checked) - {c.name for c in deal.calls}
    if unknown:
        raise ValueError(f"not in this deal: {', '.join(sorted(unknown))}")
    room = round(deal.room + sum(checked[c.name] - c.used for c in deal.calls if c.name in checked), 2)
    left = [c for c in deal.calls if c.name not in checked]
    if room < 0:  # the open calls are already at their highest
        return Answer(False, True, [], [], left)
    sets = breaking_sets(left, room)
    in_a_set = {c.name for group in sets for c in group}
    return Answer(
        True,
        not sets,
        sorted((g[0] for g in sets if len(g) == 1), key=lambda c: -c.at_stake),
        [g for g in sets if len(g) > 1],
        [c for c in left if c.name not in in_a_set],
    )


def next_check(answer: Answer) -> Call | None:
    """The open call with the most dollars at stake."""
    open_calls = answer.alone + [c for group in answer.together for c in group]
    return max(open_calls, key=lambda c: c.at_stake, default=None)
