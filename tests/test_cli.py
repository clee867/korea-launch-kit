import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from korea_kit import alpaca
from korea_kit.cli import main

ROOT = Path(__file__).parents[1]
AT = "2026-12-28T10:30+09:00"


@pytest.fixture
def keys(monkeypatch):
    monkeypatch.setenv("APCA_API_KEY_ID", "test-key")
    monkeypatch.setenv("APCA_API_SECRET_KEY", "test-secret")


@pytest.fixture
def server():
    """A stand-in for Alpaca on this machine. Tests never touch the network."""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.server.seen = (dict(self.headers), body)
            status, answer = self.server.answer
            self.send_response(status)
            self.end_headers()
            self.wfile.write(json.dumps(answer).encode())

        def log_message(self, *args):
            pass

    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    httpd.url = f"http://127.0.0.1:{httpd.server_port}/v2/orders"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def test_demo_runs(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "REPORT ON HOLD" in out and "REPORT DRAFTED" in out
    assert (tmp_path / "out" / "end-investor-report-2026-Q4.csv").exists()


def test_check_prints_json_and_fails_on_rejection(capsys):
    assert main(["check", str(ROOT / "examples" / "korea-order.json"), "--at", AT]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["issues"][0]["code"] == "TICK_SIZE"
    assert result["suggested_order"]["limit_price"] == "183700"


def test_korean_submit_is_a_simulation_and_never_calls_alpaca(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr("korea_kit.cli.submit_paper_order", lambda order: pytest.fail("sent"))
    good = json.loads((ROOT / "examples" / "korea-order.json").read_text())
    path = tmp_path / "order.json"
    path.write_text(json.dumps(good | {"limit_price": "183700"}))
    assert main(["submit", str(path), "--at", AT]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "accepted"


def test_us_submit_without_keys_explains_what_to_do(capsys, monkeypatch):
    monkeypatch.delenv("APCA_API_KEY_ID", raising=False)
    assert main(["submit", str(ROOT / "examples" / "us-order.json")]) == 2
    assert "paper keys" in capsys.readouterr().err


def test_paper_order_sends_keys_and_body(keys, server):
    server.answer = (200, {"id": "abc", "status": "accepted"})
    order = {"symbol": "AAPL", "side": "buy", "qty": "1", "type": "market", "time_in_force": "day"}
    assert alpaca.submit_paper_order(order, server.url)["status"] == "accepted"
    headers, body = server.seen
    assert body == order
    assert {k.upper(): v for k, v in headers.items()}["APCA-API-KEY-ID"] == "test-key"


def test_paper_order_shows_alpacas_own_reason(keys, server):
    server.answer = (422, {"code": 42210000, "message": "invalid limit_price"})
    with pytest.raises(alpaca.AlpacaError, match="42210000"):
        alpaca.submit_paper_order({"symbol": "AAPL"}, server.url)


def test_only_the_paper_address_is_used():
    assert alpaca.PAPER_ORDERS_URL == "https://paper-api.alpaca.markets/v2/orders"


def test_time_without_a_zone_is_refused():
    with pytest.raises(SystemExit):
        main(["check", "x.json", "--at", "2026-12-28T10:30"])
