"""Последният борсов ден на седмица, която свършва в петък (календарът на NYSE по правило).

Защо: проверките за петъка искаха данни от самия петък и падаха при празник (25.12.2026).
Правилото е календар, а не „последната налична точка“: при обикновен петък ``last_session``
е самият петък, затова изпуснато теглене остава червено. Извънредно затваряне (11.09.2001,
национален траур) нарочно не е тук: тогава проверката пада и решава човек.

Само стандартната библиотека. В ai-hype-monitor има дословно копие (src/v2/borsa.py), защото
там ходът е в GitHub без data-core; мени се тук, после се копира.
"""
from __future__ import annotations

import datetime as dt


def _easter(y: int) -> dt.date:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return dt.date(y, month, day + 1)


def _observed(d: dt.date) -> dt.date:
    """Празник в събота се почита в петък, в неделя: в понеделник."""
    return d + dt.timedelta(days={5: -1, 6: 1}.get(d.weekday(), 0))


def _nth_monday(y: int, m: int, n: int) -> dt.date:
    d = dt.date(y, m, 1)
    return d + dt.timedelta(days=(0 - d.weekday()) % 7 + 7 * (n - 1))


def holidays(y: int) -> set[dt.date]:
    """Пълните почивни дни на NYSE за годината (без полудните и извънредните)."""
    ny = dt.date(y, 1, 1)
    memorial = dt.date(y, 5, 31)
    thanks = dt.date(y, 11, 1)
    out = {
        _easter(y) - dt.timedelta(days=2),                              # Разпети петък
        memorial - dt.timedelta(days=memorial.weekday()),
        _observed(dt.date(y, 7, 4)),
        _nth_monday(y, 9, 1),
        thanks + dt.timedelta(days=(3 - thanks.weekday()) % 7 + 21),
        _observed(dt.date(y, 12, 25)),
        _nth_monday(y, 2, 3),
    }
    if ny.weekday() != 5:       # 1 януари в събота: NYSE работи в петъка преди него
        out.add(_observed(ny))
    if y >= 1998:
        out.add(_nth_monday(y, 1, 3))
    if y >= 2022:
        out.add(_observed(dt.date(y, 6, 19)))
    return out


def is_session(d: dt.date) -> bool:
    return d.weekday() < 5 and d not in holidays(d.year)


def last_session(day: dt.date | str) -> dt.date:
    """Последният борсов ден на или преди ``day``."""
    d = dt.date.fromisoformat(day) if isinstance(day, str) else day
    while not is_session(d):
        d -= dt.timedelta(days=1)
    return d


def fits_friday(as_of: str | None, friday: dt.date | str) -> bool:
    """Точката е за седмицата до ``friday``: между последния борсов ден и петъка включително.

    Обикновен петък: само самият петък. Празничен петък: последният борсов ден или петъкът,
    ако друга борса е работила (Brent на 19 юни).
    """
    f = friday if isinstance(friday, str) else friday.isoformat()
    return bool(as_of) and last_session(f).isoformat() <= as_of <= f
