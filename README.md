# loadbearing: what is this loan approval resting on?

A small business loan file ends in one number: cash flow divided by loan payments. Since October 1, 2026, a first
business purchase with an SBA loan needs [at least 1.25](https://starfieldsmith.com/2026/09/best-practices-change-of-ownership-transactions-under-sop-50-10-8-1-what-sba-lenders-need-to-know/).
[Before that it was 1.15](https://joinaccredited.com/blog/sba-sop-50-10-8-1-acquisition-rules).

That number is built on judgement calls. Was the legal bill really one-time? What will the new owner pay themselves?
loadbearing takes each call, with the amount used and the lowest amount a careful underwriter might allow, and sorts them:

- **breaks it alone**: if this one goes the other way, the loan fails
- **breaks it together**: it takes this one and at least one other
- **can't change it**: whatever happens to this one, the answer is the same

As the underwriter settles each call, it updates. When nothing left can change the answer, it says so.

## Quick start

No dependencies beyond Python 3.10.

```bash
python -m loadbearing examples/cedar_ridge.json
python -m loadbearing examples/cedar_ridge.json --minimum 1.15
python -m loadbearing examples/cedar_ridge.json --checked "Buyer's salary=-78000" "Legal fees, called one-time=21500"
```

## Why it's exact

Cash flow is a plain sum, so the dollars at stake can be added up. A set of calls breaks the approval when its dollars
come to more than the room above the minimum. `rests.py` finds every smallest set that does. A call in none of them can't
matter: if adding it to some group broke the approval, a smallest set inside that group would have to contain it.

The tests compare this with trying every combination, on 150 made-up deals.

## How many checks it saves

On 2,000 made-up deals with six or seven calls each (`python -m bench.run`), the answer was settled after 2.8 checks on
average when starting with the most dollars at stake, and 3.8 when going down the list. No settled answer was wrong. The
savings depend on the deals, and these are invented. The zero doesn't, as long as each real amount falls between the one
in the file and the cautious one.

## Limits

- It doesn't judge the calls. It shows a person which ones to judge.
- It trusts the cautious amounts it's given.
- It only looks at coverage, with one year of cash flow. Credit history, collateral and other SBA rules are separate.
- The example deal is made up.
- It tries every group of calls, which is fine for a dozen or so, not for fifty.

## Run the tests

```bash
pip install pytest
python -m pytest
```
