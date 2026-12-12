"""Five precoded, step-by-step 'live shift' scenarios for the Shift Simulation tab.

Unlike the 4 verification checks in `scenarios.py` (which prove correctness on a single
triggered vacancy each on throwaway DB clones), these demonstrate the live trigger model:
a bin empties on ordinary dispatch at a scripted step, ShellSwap detects it and pushes a
proposed chain onto the Operations desk for human Approve / Reject / Alternative review.
These run on their own isolated warehouse database (`TAB5_DB_PATH`) so stepping through a
shift simulation never resets or disturbs the live warehouse (`data/shellswap.db`).
"""

from __future__ import annotations

import sqlite3
from typing import Any

SCENARIOS: dict[int, dict[str, Any]] = {
    1: {
        "name": "Quiet Morning Shift",
        "total_steps": 10,
        # step -> zone that empties at that step
        "vacancies": {5: "B"},
    },
    2: {
        "name": "Morning Rush (Back-to-Back Zone D)",
        "total_steps": 10,
        "vacancies": {2: "D", 5: "D"},
    },
    3: {
        "name": "Multi-Zone Afternoon",
        "total_steps": 12,
        "vacancies": {3: "C", 7: "B", 10: "D"},
    },
    4: {
        "name": "December Peak Surge",
        "total_steps": 10,
        "vacancies": {2: "D", 4: "D", 6: "C", 8: "D"},
    },
    5: {
        "name": "Zone A Pressure Test",
        "total_steps": 8,
        "vacancies": {2: "B", 4: "A", 6: "C"},
    },
}


def pick_deterministic_vacancy_bin(conn: sqlite3.Connection, zone: str) -> str | None:
    """Deterministic, reproducible bin choice: the lowest bin_id in `zone` that is
    currently occupied and not blocked.

    Picking by bin_id rather than by SKU velocity is deliberate: in the real system a bin
    empties because *whatever is in it* got dispatched, regardless of that SKU's speed --
    the model's job is to judge what should move IN, not to pick which bin empties. This
    also guarantees every run of a scenario empties the same bins in the same order, so
    the scenario is as repeatable as the 3 reviewer scenarios in Tab 3.
    """
    row = conn.execute(
        "SELECT bin_id FROM bins WHERE zone = ? AND status = 'occupied' AND is_blocked = 0 "
        "ORDER BY bin_id ASC LIMIT 1",
        (zone,),
    ).fetchone()
    return row["bin_id"] if row else None
