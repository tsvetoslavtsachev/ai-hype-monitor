"""Вселената е свързана докрай (ПРОЛЕТР12, 01.12.2026).

Ново име или нов слой в config/universe.csv трябва да има и:
  - запис в STOCKS на src/backfill_prices.py, иначе няма ценови файл и multiple_v2 го пропуска
    тихо като „no price file“ (така се губеше име, без тест да гръмне);
  - български етикет в SEG_BG на src/v2/strelki_site.py, иначе сегментът излиза на английски.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "v2"))

from backfill_prices import STOCKS  # noqa: E402
from strelki_site import SEG_BG  # noqa: E402


def _universe():
    with open(ROOT / "config" / "universe.csv", encoding="utf-8-sig") as fh:
        return [r for r in csv.DictReader(fh) if str(r.get("enabled", "1")).strip() in ("1", "true", "True")]


def test_every_enabled_name_has_a_price_entry():
    missing = [r["symbol"] for r in _universe() if r["symbol"].strip() not in STOCKS]
    assert not missing, f"във вселената, без запис в STOCKS (няма да имат цена): {missing}"


def test_every_layer_has_a_bulgarian_label():
    missing = sorted({r["layer"].strip() for r in _universe()} - set(SEG_BG))
    assert not missing, f"слой без етикет в SEG_BG: {missing}"
