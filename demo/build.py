"""Build the demo page from the example deal and the benchmark.   python -m demo.build page.html"""
import json
import sys
from pathlib import Path

from loadbearing.deal import load

ROOT = Path(__file__).parent.parent


def main(out):
    deal = load(ROOT / "examples/cedar_ridge.json")
    data = {"cash": deal.cash_flow, "payments": deal.payments,
            "calls": [{"name": c.name, "used": c.used, "cautious": c.cautious, "source": c.source} for c in deal.calls]}
    page = (ROOT / "demo/page.html").read_text().replace("/*DEAL*/null", json.dumps(data))
    Path(out).write_text(page)


if __name__ == "__main__":
    main(sys.argv[1])
