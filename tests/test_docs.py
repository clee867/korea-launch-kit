"""The documents quote the tools. These tests fail when the two drift apart."""

import json
import re
from datetime import datetime
from pathlib import Path

import pytest

from korea_kit.market import TICK_BANDS, first_day_limits, price_limits, settlement_date
from korea_kit.orders import HALT_REASONS, RISK_FLAGS, MarketData, check_order
from korea_kit.rules import order_rules

ROOT = Path(__file__).parents[1]
GUIDE = (ROOT / "docs/KOREA_MARKET_GUIDE.md").read_text("utf-8")
PAGES = [
    ROOT / "README.md",
    *sorted((ROOT / "docs").glob("*.md")),
    *sorted((ROOT / "prds").glob("*.md")),
]


def test_guide_lists_every_error_code():
    source = (ROOT / "src/korea_kit/orders.py").read_text("utf-8")
    in_code = set(re.findall(r'Issue\(\s*"([A-Z_]+)"', source))
    table = GUIDE.split("## 12. Error codes")[1].split("\n## ")[0]
    assert set(re.findall(r"^\| `([A-Z_]+)`", table, re.M)) == in_code


def test_guide_lists_every_risk_flag():
    table = GUIDE.split("## 10. Risky stocks")[1].split("\n## ")[0]
    assert set(re.findall(r"`([A-Z_]+)`", table)) == set(RISK_FLAGS)


def test_guide_example_is_what_the_checker_says():
    blocks = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", GUIDE, re.S)]
    screen = next(b for b in blocks if "price_steps" in b)
    good, wrong = [b for b in blocks if "side" in b]
    answer = next(b for b in blocks if "problems" in b)
    market = MarketData.load(ROOT / "data/market")
    at = datetime.fromisoformat("2026-12-28T10:30+09:00")

    rules = order_rules("005930:XKRX", market, at).to_dict()
    assert screen == {k: rules[k] for k in screen}

    assert check_order(good, market, at).status == "accepted"
    decision = check_order(wrong, market, at)
    assert answer["suggested_order"] == decision.suggested_order
    assert answer["problems"] == [
        {"code": i.code, "field": i.field, "message": i.message, "fix": i.fix}
        for i in decision.issues
    ]


def test_guide_prices_match_the_rules():
    column = re.findall(r"^\| .*\d.* \| ([\d,]+) \|$", GUIDE, re.M)
    steps = [int(n.replace(",", "")) for n in column]
    assert steps[: len(TICK_BANDS)] == [tick for _, tick in TICK_BANDS]
    for base, limits in (
        (183_700, price_limits(183_700)),
        (94_300, price_limits(94_300)),
        (15_000, first_day_limits(15_000)),
    ):
        assert f"| {base:,} | {limits[0]:,} | {limits[1]:,} |" in GUIDE


def test_guide_settlement_example():
    trade = datetime(2026, 12, 29).date()
    assert settlement_date(trade).isoformat() == "2027-01-04"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_links_between_pages_work(page):
    def anchor(heading):
        return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")

    for target in re.findall(r"\]\((?!https?:)([^)]+)\)", page.read_text("utf-8")):
        name, _, section = target.partition("#")
        path = (page.parent / name).resolve() if name else page
        assert path.exists(), target
        if section:
            headings = re.findall(r"^#+ (.+)$", path.read_text("utf-8"), re.M)
            assert section in {anchor(h) for h in headings}, target


def test_halt_reasons_are_documented():
    rules = (ROOT / "docs/RULES.md").read_text("utf-8")
    assert all(f"`{code}`" in rules for code in HALT_REASONS)


def test_paper_test_sends_the_orders_that_the_prd_describes():
    page = (ROOT / "prds/2-order-rules.md").read_text("utf-8")
    table = page.split("## What Alpaca answers today")[1].split("\n## ")[0]
    script = (ROOT / "examples/paper_test.py").read_text("utf-8")
    for price in ("150.00", "1.00", "150.001"):
        assert f"${price}" in table and f'"{price}"' in script
