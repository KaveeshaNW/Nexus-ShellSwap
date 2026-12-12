"""30-day replay simulation comparing ShellSwap against a no-ShellSwap control."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional

import numpy as np
import pandas as pd

from shellswap.forecaster import FastMoverForecaster, ModelComparison
from shellswap.solver import solve_vacancy_chain
from shellswap.validator import validate_chain, validate_single_move


@dataclass
class DailyMetrics:
    day_idx: int
    date: str
    vacancies_triggered: int
    chains_proposed: int
    no_chain_count: int
    rule_violations: int
    shellswap_zone_a_fast_pct: float
    control_zone_a_fast_pct: float
    shellswap_travel_m: float
    control_travel_m: float
    moves_executed: int = 0
    travel_saved_m: float = 0.0


@dataclass
class ReplayReport:
    seed: int
    days_simulated: int
    zone_a_fast_day0_pct: float
    zone_a_fast_day30_shellswap_pct: float
    zone_a_fast_day30_control_pct: float
    day30_travel_reduction_pct: float
    cumulative_travel_reduction_pct: float
    total_chains_proposed: int
    total_no_chain: int
    planner_effort_hrs_per_week: float
    rule_violations: int
    model_comparison: dict
    daily_series: list[dict]
    scenario_label: str = "Normal Conditions"
    total_moves_executed: int = 0
    total_travel_saved_m: float = 0.0
    blocked_aisles: list[int] = field(default_factory=list)
    stress_config: dict[str, Any] = field(default_factory=dict)
    zone_summary_before: list[dict[str, Any]] = field(default_factory=list)
    zone_summary_after: list[dict[str, Any]] = field(default_factory=list)
    day_events: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "scenario_label": self.scenario_label,
            "seed": self.seed,
            "days_simulated": self.days_simulated,
            "zone_a_fast_day0_pct": self.zone_a_fast_day0_pct,
            "zone_a_fast_day30_shellswap_pct": self.zone_a_fast_day30_shellswap_pct,
            "zone_a_fast_day30_control_pct": self.zone_a_fast_day30_control_pct,
            "day30_travel_reduction_pct": self.day30_travel_reduction_pct,
            "cumulative_travel_reduction_pct": self.cumulative_travel_reduction_pct,
            "total_chains_proposed": self.total_chains_proposed,
            "total_no_chain": self.total_no_chain,
            "total_moves_executed": self.total_moves_executed,
            "total_travel_saved_m": self.total_travel_saved_m,
            "planner_effort_hrs_per_week": self.planner_effort_hrs_per_week,
            "rule_violations": self.rule_violations,
            "blocked_aisles": self.blocked_aisles,
            "stress_config": self.stress_config,
            "zone_summary_before": self.zone_summary_before,
            "zone_summary_after": self.zone_summary_after,
            "model_comparison": self.model_comparison,
            "daily_series": self.daily_series,
            "day_events": self.day_events,
        }


def _compute_zone_summary(
    bins_by_id: dict[str, dict[str, Any]],
    fast_sku_set: set[str],
) -> list[dict[str, Any]]:
    """Summarize occupancy and fast-mover placement across Zones A–D."""
    rows: list[dict[str, Any]] = []
    for zone in ("A", "B", "C", "D"):
        zbins = [b for b in bins_by_id.values() if b["zone"] == zone]
        total = len(zbins)
        blocked = sum(1 for b in zbins if int(b.get("is_blocked", 0)) == 1)
        occupied = sum(1 for b in zbins if b["status"] == "occupied")
        fast_cnt = sum(
            1 for b in zbins if b["status"] == "occupied" and b["sku_id"] in fast_sku_set
        )
        rows.append(
            {
                "zone": zone,
                "total_bins": total,
                "blocked_bins": blocked,
                "occupied_bins": occupied,
                "fast_mover_bins": fast_cnt,
                "fast_mover_share_pct": round(100.0 * fast_cnt / max(1, total), 2),
            }
        )
    return rows


def _compute_zone_a_fast_share(
    bins_by_id: dict[str, dict[str, Any]],
    fast_sku_set: set[str],
) -> float:
    zone_a = [b for b in bins_by_id.values() if b["zone"] == "A"]
    fast_cnt = sum(
        1 for b in zone_a if b["status"] == "occupied" and b["sku_id"] in fast_sku_set
    )
    return round(100.0 * fast_cnt / max(1, len(zone_a)), 2)


def _compute_daily_travel_m(
    bins_by_id: dict[str, dict[str, Any]],
    day_picks_by_sku: dict[str, int],
    *,
    demand_multiplier: float = 1.0,
) -> float:
    """Compute demand-weighted one-way pick travel distance across the floorplan.

    If a SKU sits in multiple bins, picks are drawn from its nearest occupied bin.
    """
    nearest_dist: dict[str, float] = {}
    for b in bins_by_id.values():
        if b["status"] == "occupied" and b["sku_id"] is not None:
            sid = b["sku_id"]
            d = float(b["distance_m"])
            if sid not in nearest_dist or d < nearest_dist[sid]:
                nearest_dist[sid] = d

    total_m = 0.0
    for sid, p in day_picks_by_sku.items():
        if p > 0 and sid in nearest_dist:
            total_m += (p * demand_multiplier) * nearest_dist[sid]
    return round(total_m, 2)


def run_30_day_replay(
    conn: sqlite3.Connection,
    *,
    seed: int = 42,
    history_days: int = 90,
    replay_days: int = 30,
    vacancies_per_day_min: int = 5,
    vacancies_per_day_max: int = 7,
    move_cost_per_move_m: float = 8.0,
    blocked_aisles: set[int] | None = None,
    order_surge_multiplier: float = 1.0,
    corrupt_sku_fraction: float = 0.0,
    missing_stock_fraction: float = 0.0,
    scenario_label: str = "Normal Conditions",
    on_day_complete: Optional[Callable[[dict[str, Any]], None]] = None,
    save_report_path: Optional[Path] = None,
) -> ReplayReport:
    """Run a deterministic 30-day replay: ShellSwap vs. No-ShellSwap Control on identical seed."""
    rng = np.random.default_rng(seed)
    stress_rng = np.random.default_rng(seed + 10_000)
    blocked_set = set(blocked_aisles or set())

    bins_df = pd.read_sql_query("SELECT * FROM bins", conn)
    skus_df = pd.read_sql_query("SELECT * FROM skus", conn)
    picks_df = pd.read_sql_query("SELECT * FROM pick_history", conn)

    # Train fast-mover model strictly on historical days [0..history_days-1]
    forecaster = FastMoverForecaster(seed=seed, horizon_days=7)
    comp: ModelComparison = forecaster.fit_and_validate(picks_df, history_days=history_days)

    # Identify top-20% (top 800) velocity SKUs from 90-day baseline for Zone A KPI tracking
    hist_totals = (
        picks_df[picks_df["day_idx"] < history_days]
        .groupby("sku_id")["picks"]
        .sum()
        .reindex(skus_df["sku_id"], fill_value=0)
    )
    fast_sku_set = set(hist_totals.sort_values(ascending=False).head(800).index.tolist())

    # Clone identical Day-0 warehouse state for ShellSwap and Control
    ss_bins = {r["bin_id"]: dict(r) for r in bins_df.to_dict(orient="records")}
    ctrl_bins = {r["bin_id"]: dict(r) for r in bins_df.to_dict(orient="records")}
    skus_by_id = {r["sku_id"]: dict(r) for r in skus_df.to_dict(orient="records")}

    # Apply blocked aisles identically to both ShellSwap and Control
    if blocked_set:
        for b in ss_bins.values():
            if int(b["aisle"]) in blocked_set:
                b["is_blocked"] = 1
        for b in ctrl_bins.values():
            if int(b["aisle"]) in blocked_set:
                b["is_blocked"] = 1

    # Optional stress: pre-select SKUs affected by missing stock records or corrupted demand signals
    all_sku_ids = sorted(skus_by_id.keys())
    missing_skus: set[str] = set()
    corrupt_skus: set[str] = set()
    if missing_stock_fraction > 0.0:
        n_miss = int(round(len(all_sku_ids) * min(1.0, missing_stock_fraction)))
        missing_skus = set(stress_rng.choice(all_sku_ids, size=n_miss, replace=False).tolist())
    if corrupt_sku_fraction > 0.0:
        remaining = [s for s in all_sku_ids if s not in missing_skus]
        n_corr = int(round(len(all_sku_ids) * min(1.0, corrupt_sku_fraction)))
        corrupt_skus = set(
            stress_rng.choice(remaining, size=min(n_corr, len(remaining)), replace=False).tolist()
        )

    day_dates = (
        picks_df[["day_idx", "date"]]
        .drop_duplicates()
        .set_index("day_idx")["date"]
        .to_dict()
    )
    picks_grouped = {
        int(d): grp.set_index("sku_id")["picks"].to_dict()
        for d, grp in picks_df.groupby("day_idx")
    }

    day0_zone_a_pct = _compute_zone_a_fast_share(ss_bins, fast_sku_set)
    zone_summary_before = _compute_zone_summary(ss_bins, fast_sku_set)

    daily_records: list[DailyMetrics] = []
    day_events: list[dict[str, Any]] = []
    total_chains_proposed = 0
    total_no_chain = 0
    total_violations = 0
    total_moves_executed = 0
    cum_ss_travel = 0.0
    cum_ctrl_travel = 0.0

    # Pre-compute weekly GBR velocity scores (re-scored every 5 days during replay, fast & realistic)
    cached_preds: dict[str, float] = {}

    for offset in range(replay_days):
        day_idx = history_days + offset
        day_picks = picks_grouped.get(day_idx, {})
        day_date = str(day_dates.get(day_idx, ""))

        if offset % 5 == 0:
            raw_preds = forecaster.predict_sku_velocities(
                picks_df, cutoff_day=day_idx - 1
            )
            # Apply optional demand surge and signal-corruption stress ONLY to solver inputs;
            # travel evaluation below always uses true ground-truth demand.
            cached_preds = {}
            for sid, val in raw_preds.items():
                adj = val * order_surge_multiplier
                if sid in missing_skus:
                    adj = 0.0
                elif sid in corrupt_skus:
                    # Heavy multiplicative noise (0.1x to 2.5x) simulating bad sensor/feed
                    adj = max(0.0, adj * float(stress_rng.uniform(0.1, 2.5)))
                cached_preds[sid] = adj

        # 1. Measure daily demand-weighted pick travel on both warehouses before handover swap
        ss_travel = _compute_daily_travel_m(
            ss_bins, day_picks, demand_multiplier=order_surge_multiplier
        )
        ctrl_travel = _compute_daily_travel_m(
            ctrl_bins, day_picks, demand_multiplier=order_surge_multiplier
        )
        cum_ss_travel += ss_travel
        cum_ctrl_travel += ctrl_travel
        day_travel_saved = round(ctrl_travel - ss_travel, 2)

        # 2. Sample daily vacancies (Assumption A4: 5 to 10 locations emptied per day)
        n_vac = int(rng.integers(vacancies_per_day_min, vacancies_per_day_max + 1))

        # Select occupied bins that deplete during today's dispatch (prefer active bins in Zones B/C/D)
        occupied_candidates = [
            b["bin_id"]
            for b in ss_bins.values()
            if b["status"] == "occupied" and int(b["is_blocked"]) == 0
        ]
        # Weight slightly toward Zones C/D & active SKUs so vacancies naturally reflect bulk dispatch
        weights = np.array(
            [
                1.6 if ss_bins[bid]["zone"] in ("C", "D") else 0.7
                for bid in occupied_candidates
            ],
            dtype=np.float64,
        )
        weights /= weights.sum()
        vacated_ids = rng.choice(
            occupied_candidates,
            size=min(n_vac, len(occupied_candidates)),
            replace=False,
            p=weights,
        ).tolist()

        day_proposed = 0
        day_no_chain = 0
        day_violations = 0
        day_moves = 0
        day_chains_log: list[dict[str, Any]] = []

        for vac_id in vacated_ids:
            # Emptied bin in ShellSwap is flagged "held"
            shipped_sku = ss_bins[vac_id]["sku_id"]
            vac_zone = ss_bins[vac_id]["zone"]
            ss_bins[vac_id]["status"] = "held"
            ss_bins[vac_id]["sku_id"] = None

            # Control: inbound putaway restocks the vacated slot directly (no re-slotting)
            # (Control keeps same slot assignment, representing status quo)

            chain = solve_vacancy_chain(
                vac_id,
                bins_by_id=ss_bins,
                skus_by_id=skus_by_id,
                predicted_picks=cached_preds,
                move_cost_per_move_m=move_cost_per_move_m,
                blocked_aisles=blocked_set,
            )

            if chain is None:
                # Release hold and inbound putaway refills the emptied bin
                ss_bins[vac_id]["status"] = "occupied"
                ss_bins[vac_id]["sku_id"] = shipped_sku
                day_no_chain += 1
                day_chains_log.append(
                    {
                        "vacancy_bin": vac_id,
                        "vacancy_zone": vac_zone,
                        "outcome": "no_chain",
                        "moves_count": 0,
                        "net_delta_d_m": 0.0,
                        "move_cost_m": 0.0,
                        "moves": [],
                    }
                )
                continue

            val = validate_chain(
                chain.moves,
                bins_by_id=ss_bins,
                skus_by_id=skus_by_id,
                vacancy_bin_id=vac_id,
                blocked_aisles=blocked_set,
            )
            if not val.is_valid:
                day_violations += len(val.violations)
                ss_bins[vac_id]["status"] = "occupied"
                ss_bins[vac_id]["sku_id"] = shipped_sku
                continue

            day_proposed += 1
            day_moves += len(chain.moves)
            day_chains_log.append(
                {
                    "vacancy_bin": vac_id,
                    "vacancy_zone": vac_zone,
                    "outcome": "approved",
                    "moves_count": len(chain.moves),
                    "net_delta_d_m": chain.net_delta_d_m,
                    "move_cost_m": chain.move_cost_m,
                    "moves": [
                        {
                            "step": mv.step,
                            "sku_id": mv.sku_id,
                            "from_bin": mv.from_bin,
                            "to_bin": mv.to_bin,
                            "d_old_m": mv.d_old_m,
                            "d_new_m": mv.d_new_m,
                        }
                        for mv in chain.moves
                    ],
                }
            )
            # Execute approved chain in-memory
            for mv in chain.moves:
                ss_bins[mv.to_bin]["status"] = "occupied"
                ss_bins[mv.to_bin]["sku_id"] = mv.sku_id
                ss_bins[mv.from_bin]["status"] = "empty"
                ss_bins[mv.from_bin]["sku_id"] = None

            # Inbound replenishment claims the tail emptied slot (if compatible),
            # keeping warehouse occupancy steady at 88%
            tail_bin_id = chain.moves[-1].from_bin
            if shipped_sku is not None:
                res = validate_single_move(
                    skus_by_id[shipped_sku],
                    {"bin_id": "_INBOUND", "aisle": 0, "is_blocked": 0, "status": "occupied", "sku_id": shipped_sku, "distance_m": 0.0},
                    ss_bins[tail_bin_id],
                    allow_dest_statuses=("empty",),
                    blocked_aisles=blocked_set,
                )
                if res.is_valid:
                    ss_bins[tail_bin_id]["status"] = "occupied"
                    ss_bins[tail_bin_id]["sku_id"] = shipped_sku

        total_chains_proposed += day_proposed
        total_no_chain += day_no_chain
        total_violations += day_violations
        total_moves_executed += day_moves

        ss_za_pct = _compute_zone_a_fast_share(ss_bins, fast_sku_set)
        ctrl_za_pct = _compute_zone_a_fast_share(ctrl_bins, fast_sku_set)

        daily_records.append(
            DailyMetrics(
                day_idx=day_idx,
                date=day_date,
                vacancies_triggered=len(vacated_ids),
                chains_proposed=day_proposed,
                no_chain_count=day_no_chain,
                rule_violations=day_violations,
                shellswap_zone_a_fast_pct=ss_za_pct,
                control_zone_a_fast_pct=ctrl_za_pct,
                shellswap_travel_m=ss_travel,
                control_travel_m=ctrl_travel,
                moves_executed=day_moves,
                travel_saved_m=day_travel_saved,
            )
        )
        day_event = {
            "day_num": offset + 1,
            "day_idx": day_idx,
            "date": day_date,
            "vacancies_triggered": len(vacated_ids),
            "chains_proposed": day_proposed,
            "no_chain_count": day_no_chain,
            "moves_executed": day_moves,
            "zone_a_fast_pct": ss_za_pct,
            "control_zone_a_fast_pct": ctrl_za_pct,
            "travel_saved_m": day_travel_saved,
            "chains": day_chains_log,
        }
        day_events.append(day_event)

        if on_day_complete is not None:
            on_day_complete(
                {
                    **day_event,
                    "total_days": replay_days,
                    "cum_chains": total_chains_proposed,
                    "cum_moves": total_moves_executed,
                    "cum_travel_saved_m": round(cum_ctrl_travel - cum_ss_travel, 2),
                }
            )

    # Measure final post-Day-30 travel efficiency on Day 30 pick demand
    last_day_picks = picks_grouped.get(history_days + replay_days - 1, {})
    final_ss_travel = _compute_daily_travel_m(
        ss_bins, last_day_picks, demand_multiplier=order_surge_multiplier
    )
    final_ctrl_travel = _compute_daily_travel_m(
        ctrl_bins, last_day_picks, demand_multiplier=order_surge_multiplier
    )
    day30_red = (
        100.0 * (final_ctrl_travel - final_ss_travel) / max(1.0, final_ctrl_travel)
    )
    cum_red = 100.0 * (cum_ctrl_travel - cum_ss_travel) / max(1.0, cum_ctrl_travel)

    # Planner effort KPI: ~2 minutes per proposed chain across 30 days (~4.286 weeks)
    weeks = replay_days / 7.0
    effort_hrs_per_week = round((total_chains_proposed * 2.0 / 60.0) / weeks, 2)
    zone_summary_after = _compute_zone_summary(ss_bins, fast_sku_set)

    report = ReplayReport(
        scenario_label=scenario_label,
        seed=seed,
        days_simulated=replay_days,
        zone_a_fast_day0_pct=day0_zone_a_pct,
        zone_a_fast_day30_shellswap_pct=daily_records[-1].shellswap_zone_a_fast_pct,
        zone_a_fast_day30_control_pct=daily_records[-1].control_zone_a_fast_pct,
        day30_travel_reduction_pct=round(day30_red, 2),
        cumulative_travel_reduction_pct=round(cum_red, 2),
        total_chains_proposed=total_chains_proposed,
        total_no_chain=total_no_chain,
        total_moves_executed=total_moves_executed,
        total_travel_saved_m=round(cum_ctrl_travel - cum_ss_travel, 2),
        planner_effort_hrs_per_week=effort_hrs_per_week,
        rule_violations=total_violations,
        blocked_aisles=sorted(blocked_set),
        stress_config={
            "order_surge_multiplier": order_surge_multiplier,
            "blocked_aisles": sorted(blocked_set),
            "vacancies_per_day": [vacancies_per_day_min, vacancies_per_day_max],
            "move_cost_per_move_m": move_cost_per_move_m,
            "corrupt_sku_fraction": corrupt_sku_fraction,
            "missing_stock_fraction": missing_stock_fraction,
        },
        zone_summary_before=zone_summary_before,
        zone_summary_after=zone_summary_after,
        model_comparison=comp.to_dict(),
        daily_series=[d.__dict__ for d in daily_records],
        day_events=day_events,
    )

    if save_report_path is not None:
        save_report_path = Path(save_report_path)
        save_report_path.parent.mkdir(parents=True, exist_ok=True)
        save_report_path.write_text(
            json.dumps(report.to_dict(), indent=2),
            encoding="utf-8",
        )

    return report


def run_stress_surge_and_blocked_aisles(
    conn: sqlite3.Connection,
    *,
    seed: int = 42,
    move_cost_per_move_m: float = 8.0,
    on_day_complete: Optional[Callable[[dict[str, Any]], None]] = None,
    save_report_path: Optional[Path] = None,
) -> ReplayReport:
    """Stress Scenario A: +30% order surge + Aisles 1 & 2 blocked (40% of Zone A closed)."""
    return run_30_day_replay(
        conn,
        seed=seed,
        vacancies_per_day_min=7,
        vacancies_per_day_max=10,
        move_cost_per_move_m=move_cost_per_move_m,
        blocked_aisles={1, 2},
        order_surge_multiplier=1.30,
        scenario_label="Stress A: +30% Order Surge & Blocked Zone A Aisles (1–2)",
        on_day_complete=on_day_complete,
        save_report_path=save_report_path,
    )


def run_stress_noisy_and_missing_records(
    conn: sqlite3.Connection,
    *,
    seed: int = 42,
    move_cost_per_move_m: float = 8.0,
    on_day_complete: Optional[Callable[[dict[str, Any]], None]] = None,
    save_report_path: Optional[Path] = None,
) -> ReplayReport:
    """Stress Scenario B: 30% corrupted demand signals + 10% missing stock records."""
    return run_30_day_replay(
        conn,
        seed=seed,
        move_cost_per_move_m=move_cost_per_move_m,
        corrupt_sku_fraction=0.30,
        missing_stock_fraction=0.10,
        scenario_label="Stress B: 30% Noisy Demand + 10% Missing Stock Records",
        on_day_complete=on_day_complete,
        save_report_path=save_report_path,
    )
