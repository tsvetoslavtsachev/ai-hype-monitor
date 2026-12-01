"""Нова датирана снимка на списъка с CIK от SEC за теста на вселената (ПРОЛЕТР12, 01.12.2026).

Тестът tests/test_corpus_integrity.py::test_universe_cik_matches_snapshot сверява всеки CIK във
config/universe.csv със снимката с най-новата дата в tests/fixtures/company_tickers_<дата>.json.
Ново име, листнато след последната снимка, се добавя така: пускаш този скрипт (иска
SEC_USER_AGENT), той записва днешната снимка, и тестът минава на нея сам. Старите снимки остават
като история; тестът не се пипа.

    python src/v2/cik_snapshot.py
"""
import sys
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sec_ua import sec_headers  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
URL = "https://www.sec.gov/files/company_tickers.json"


def main():
    r = requests.get(URL, headers=sec_headers({"Accept-Encoding": "gzip, deflate"}), timeout=30)
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, dict) or len(data) < 5000:
        raise SystemExit(f"неочакван отговор от SEC: {type(data).__name__}, {len(data)} записа")
    out = ROOT / "tests" / "fixtures" / f"company_tickers_{date.today().isoformat()}.json"
    out.write_bytes(r.content)
    print(f"{out.name}: {len(data)} записа")


if __name__ == "__main__":
    main()
