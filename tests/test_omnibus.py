import csv
import shutil
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from korea_kit.omnibus import (
    REPORT_COLUMNS,
    OmnibusData,
    last_trading_day,
    quarter_dates,
    reconcile,
    report_due,
    report_rows,
)
from korea_kit.orders import MarketData

DATA = Path(__file__).parents[1] / "data"
CLEAN = DATA / "2026-q4-corrected"
QUARTER = "2026-Q4"
NAMES = {s.symbol: s.name for s in MarketData.load(DATA / "market").securities.values()}
CLIENT_HEADER = ["client_id", "name_code", "id_code", "country", "type"]


@pytest.fixture
def data():
    return OmnibusData.load(CLEAN)


def test_clean_quarter_reconciles(data):
    result = reconcile(data, QUARTER)
    assert result.clean
    assert {h.symbol: h.unsettled for h in result.holdings} == {
        "000660:XKRX": 0,
        "005930:XKRX": 25,
        "247540:XKOS": 40,
    }


def test_unassigned_trade_is_found_and_explains_the_gap():
    result = reconcile(OmnibusData.load(DATA / "2026-q4-first-run"), QUARTER)
    (b,) = result.fill_breaks
    assert (b.trade_date, b.symbol, b.client_qty, b.omnibus_qty) == (
        date(2026, 12, 16),
        "000660:XKRX",
        5,
        8,
    )
    assert "not assigned" in b.cause
    (gap,) = [h for h in result.holdings if h.gap]
    assert (gap.gap, gap.unexplained) == (3, 0)


def test_trade_recorded_twice_is_named(data):
    twice = next(t for t in data.client_trades if t.trade_id == "T-1206")
    result = reconcile(replace(data, client_trades=[*data.client_trades, twice]), QUARTER)
    (b,) = result.fill_breaks
    assert b.duplicate_ids == ("T-1206",)
    assert [(h.gap, h.unexplained) for h in result.holdings if h.gap] == [(50, 0)]


def test_client_trade_missing_from_the_omnibus_account(data):
    omnibus = [t for t in data.omnibus_trades if t.trade_id != "K-011"]
    result = reconcile(replace(data, omnibus_trades=omnibus), QUARTER)
    (b,) = result.fill_breaks
    assert "not traded" in b.cause
    # That trade settles in January, so quarter-end holdings still agree. It must block anyway.
    assert not any(h.gap for h in result.holdings)
    assert not result.clean


def test_balance_change_without_a_trade_is_unexplained(data):
    statement = data.statement | {"005930:XKRX": 300}
    result = reconcile(replace(data, statement=statement), QUARTER)
    assert not result.fill_breaks
    assert [h.unexplained for h in result.holdings if h.gap] == [-10]
    assert not result.clean


def test_stock_only_on_the_statement_is_reported(data):
    statement = data.statement | {"035420:XKRX": 7}
    result = reconcile(replace(data, statement=statement), QUARTER)
    assert [(h.symbol, h.unexplained) for h in result.holdings if h.gap] == [("035420:XKRX", 7)]


def test_netting_a_buy_against_a_sell_is_caught(data):
    buy = next(t for t in data.client_trades if t.trade_id == "T-1201")
    sell = replace(buy, trade_id="T-1299", client_id="C001", side="sell")
    # The clients traded 45 each way, but the omnibus account shows only the 15 left after netting.
    client_trades = [*data.client_trades, sell]
    omnibus = [replace(t, qty=15) if t.trade_id == "K-005" else t for t in data.omnibus_trades]
    result = reconcile(replace(data, client_trades=client_trades, omnibus_trades=omnibus), QUARTER)
    assert [(b.side, b.client_qty, b.omnibus_qty) for b in result.fill_breaks] == [
        ("buy", 60, 15),
        ("sell", 45, 0),
    ]


def test_report_covers_only_this_quarter_and_only_codes(data):
    rows = report_rows(data, QUARTER, NAMES)
    in_quarter = [t for t in data.client_trades if t.trade_date.month >= 10]
    assert len(rows) == len(in_quarter) == len(data.client_trades) - 1
    assert sum(r["total_amount"] for r in rows) == sum(t.qty * t.price for t in in_quarter)
    codes = {(c.name_code, c.id_code) for c in data.clients.values()}
    assert all((r["investor_name"], r["investor_id"]) in codes for r in rows)
    assert not any("client_id" in r for r in rows)


def test_report_has_the_official_fields(data):
    first = report_rows(data, QUARTER, NAMES)[0]
    assert tuple(first) == REPORT_COLUMNS
    assert (first["stock_name"], first["stock_code"]) == ("EcoPro BM", "247540")
    assert len(first["investor_name"]) <= 100 and first["investor_name"].isalpha()
    assert len(first["investor_id"]) <= 20 and first["investor_id"].isalnum()


def test_report_needs_every_stock_name(data):
    with pytest.raises(ValueError, match="no stock name for 247540:XKOS"):
        report_rows(data, QUARTER, {"005930:XKRX": "Samsung Electronics"})


def test_no_report_while_a_break_is_open():
    with pytest.raises(ValueError, match="does not reconcile"):
        report_rows(OmnibusData.load(DATA / "2026-q4-first-run"), QUARTER, NAMES)


def test_due_dates_follow_the_quarter():
    assert report_due("2026-Q4") == (date(2027, 1, 10), date(2027, 1, 15))
    assert report_due("2026-Q3") == (date(2026, 10, 10), date(2026, 10, 15))


def test_last_trading_day_skips_weekends_and_holidays():
    assert last_trading_day(date(2027, 1, 10)) == date(2027, 1, 8)
    assert last_trading_day(date(2026, 10, 10)) == date(2026, 10, 8)
    assert last_trading_day(date(2026, 12, 10)) == date(2026, 12, 10)


def test_quarter_dates():
    assert quarter_dates("2026-Q1") == (date(2026, 1, 1), date(2026, 3, 31))
    assert quarter_dates("2026-Q4") == (date(2026, 10, 1), date(2026, 12, 31))
    for wrong in ("2026-12", "2026-Q5", "2026Q4"):
        with pytest.raises(ValueError, match="write the quarter like"):
            quarter_dates(wrong)


def _copy_with_clients(tmp_path, header, row):
    folder = tmp_path / "data"
    shutil.copytree(CLEAN, folder)
    with open(folder / "clients.csv", "w", newline="") as f:
        csv.writer(f).writerows([header, row])
    return folder


def test_personal_data_is_refused_on_load(tmp_path):
    folder = _copy_with_clients(
        tmp_path, [*CLIENT_HEADER, "name"], ["C001", "a" * 40, "a" * 20, "SG", "INDIVIDUAL", "Kim"]
    )
    with pytest.raises(ValueError, match="must not be here"):
        OmnibusData.load(folder)


@pytest.mark.parametrize(
    ("name", "id_number"),
    [
        ("a" * 40, "M12345678"),  # shaped like a passport number
        ("a" * 40, "SAMPLE00000000000000"),  # shaped like a legal entity identifier
        ("Sample Person", "a" * 20),
    ],
)
def test_real_names_and_id_numbers_are_refused_on_load(tmp_path, name, id_number):
    folder = _copy_with_clients(
        tmp_path, CLIENT_HEADER, ["C001", name, id_number, "SG", "INDIVIDUAL"]
    )
    with pytest.raises(ValueError, match="not encrypted") as error:
        OmnibusData.load(folder)
    assert name not in str(error.value) and id_number not in str(error.value)


@pytest.mark.parametrize("client_type", ["PENSION", ""])
def test_client_types_that_may_not_use_an_omnibus_account_are_refused(tmp_path, client_type):
    folder = _copy_with_clients(
        tmp_path, CLIENT_HEADER, ["C001", "a" * 40, "a" * 20, "SG", client_type]
    )
    with pytest.raises(ValueError, match="C001 has type"):
        OmnibusData.load(folder)


def test_two_clients_cannot_share_a_code(tmp_path):
    folder = tmp_path / "data"
    shutil.copytree(CLEAN, folder)
    lines = (folder / "clients.csv").read_text().splitlines()
    (folder / "clients.csv").write_text("\n".join([*lines, lines[1].replace("C001", "C005")]))
    with pytest.raises(ValueError, match="share one id_code"):
        OmnibusData.load(folder)


def test_trade_for_an_unknown_client_is_refused(tmp_path):
    folder = _copy_with_clients(
        tmp_path, CLIENT_HEADER, ["C001", "a" * 40, "a" * 20, "SG", "INDIVIDUAL"]
    )
    with pytest.raises(ValueError, match="unknown client ids"):
        OmnibusData.load(folder)
