"""Резервата за курса (Yahoo =X): затварянето е краят на лондонския ден, не началото му.

Истинските свещи на EURUSD=X за 10 до 18.12.2026 (закръглени), без мрежа. Мярката е ЕЦБ.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import backfill_prices as bp  # noqa: E402

# ден, отваряне, Close от дневната свещ, последната часова цена
BARS = [("2026-12-10", 1.08903, 1.08921, 1.07631), ("2026-12-11", 1.07673, 1.07619, 1.07910),
        ("2026-12-14", 1.07860, 1.07849, 1.07458), ("2026-12-15", 1.07428, 1.07432, 1.07619),
        ("2026-12-16", 1.07595, 1.07596, 1.06746), ("2026-12-17", 1.06721, 1.06717, 1.07331),
        ("2026-12-18", 1.07331, 1.07307, 1.06712), ("2026-12-19", 1.06689, 1.06689, None)]
ECB_WEEK = (1.0704 / 1.0820 - 1) * 100


def feed(monkeypatch, with_hourly):
    def history(self, period=None, interval="1d", **_):
        if interval == "1h":
            rows = [(f"{d} {t}", v) for d, o, _, c in BARS if c for t, v in (("00:00", o), ("22:00", c))]
            rows = rows if with_hourly else []
            return pd.DataFrame({"Close": [v for _, v in rows]},
                                index=pd.DatetimeIndex([t for t, _ in rows], tz="Europe/London"))
        return pd.DataFrame({"Open": [b[1] for b in BARS], "Close": [b[2] for b in BARS]},
                            index=pd.DatetimeIndex([b[0] for b in BARS], tz="Europe/London"))
    monkeypatch.setattr(bp.yf, "Ticker", type("T", (), {"__init__": lambda s, x: None, "history": history}))


def run_main(monkeypatch, tmp_path):
    """През main(), с празен архив: точно пътят на резервата."""
    import json
    monkeypatch.setattr(bp, "ARCHIVE_ETFS", {})
    monkeypatch.setattr(bp, "STOCKS", {})
    out = tmp_path / "ph.json"
    monkeypatch.setattr(sys, "argv", ["x", "--price-archive-root", str(tmp_path), "--output", str(out),
                                      "--start", "2026-12-01", "--end", "2026-12-20"])
    bp.main()
    return {r["date"]: r["close"] for r in json.loads(out.read_text(encoding="utf-8"))["fx"]["EURUSD"]}


def test_week_matches_ecb(monkeypatch, tmp_path):
    feed(monkeypatch, True)
    c = run_main(monkeypatch, tmp_path)
    assert abs((c["2026-12-18"] / c["2026-12-11"] - 1) * 100 - ECB_WEEK) < 0.10
    assert "2026-12-19" not in c


def test_without_hourly_takes_the_next_open(monkeypatch, tmp_path):
    feed(monkeypatch, False)
    c = run_main(monkeypatch, tmp_path)
    assert c["2026-12-11"] == 1.07860 and c["2026-12-17"] == 1.07331 and "2026-12-18" not in c
