# ShellSwap — A Vacancy-Chain Re-slotting Agent for Space-Constrained Urban Warehouses

**NEXUS 2026 Ideathon · Round 2 Prototype · Team Heights (University of Moratuwa)**

ShellSwap tackles **slotting drift** in cramped mid-sized urban distribution warehouses (~8,000 m², ~4,000 SKUs, ~88% occupied). Inspired by hermit crab vacancy chains, whenever a storage bin empties during daily dispatch, ShellSwap places a temporary `"held"` lock on it and proposes a short, rule-checked cascade of **2 to 5 bin swaps** (`k ≤ 5`) to bring high-demand items closer to dispatch — leaving final **Approve / Reject** authority to the Shift Warehouse Planner before any inventory record changes.

---

## Evaluator Quick-Start

- **Hosted Demo Link:** *(Add your Streamlit Community Cloud URL here before uploading to Google Drive — no login required)*
- **Local One-Command Run (Windows):** double-click or run `setup_and_run.bat`
- **Local Cross-Platform Run:**
  ```bash
  python -m venv .venv
  # Windows: .venv\Scripts\activate
  # macOS/Linux: source .venv/bin/activate
  pip install -r requirements.txt
  python scripts/setup_and_run.py --seed 42 --launch-ui
  ```
- **Run Automated Test Suite:** `python -m pytest -v` (28 tests covering forecaster, deterministic safety validator, solver, human approval gate, relocation chains, tunable rule thresholds, 30-day normal & stress replays, and all 4 verification checks).

---

## Architecture

### The 7-stage pipeline (every proposed chain passes through all stages)

| # | Stage | Component | Type |
|---|-------|-----------|------|
| 1 | Data | `shellswap/db.py`, `shellswap/warehouse_gen.py` — 5,000 bins (`50 aisles × 25 racks × 4 levels`), 4,000 SKUs, 120 days of demand history, SQLite + CSV mirror | Data |
| 2 | Vacancy trigger | `shellswap/gate.py::hold_vacancy_bin` — emptied bin flagged `'held'` so inbound putaway cannot claim it mid-planning | Rule |
| 3 | Demand model | `shellswap/forecaster.py` — `scikit-learn` `GradientBoostingRegressor` on rolling pick rates (7d/14d/30d/60d), trend, and calendar seasonality; benchmarked against a 14-day moving-average baseline | Machine learning |
| 4 | Chain solver | `shellswap/solver.py` — depth-limited DFS (`2 ≤ k ≤ 5`) from the vacancy, maximizing net daily travel saved (`ΔD`) minus move-effort cost; returns `None` ("no chain") when nothing clears the cost | Optimisation |
| 5 | Rule validator | `shellswap/validator.py` — pure conditional Python (zero ML): weight limits, temperature zones (`ambient`/`chilled`/`frozen`), size classes (`S`/`M`/`L`), expiry-order/FEFO, blocked aisles | Deterministic code |
| 6 | Planner console | `app.py`, `ui_text.py` — bilingual (English / සිංහල) dashboard with chain preview, floor map, live 30-day replay, individual stress tests, and audit trail | Human |
| 7 | Gated commit | `shellswap/gate.py::approve_chain` / `reject_chain` — **Approve** re-verifies live state, commits all moves in one SQLite transaction, appends to `audit_log`; **Reject** leaves bin assignments untouched | Gated write |

**Vacancy triggers are pluggable.** Any process that writes `status = 'held'` into the shared `bins` table counts as a trigger — Tab 1's manual selection, Tab 5's scripted shift simulation, and the standalone **POS/Inventory app** (`pos_app.py`) all produce the exact same event.

### Two apps, one shared database (local POS demo)

```
                         data/shellswap.db  (single SQLite file)
                      ┌───────────────────────────────┐
                      │ skus · bins · pick_history ·   │
                      │ audit_log · sales_log ·        │
                      │ sim_meta                       │
                      └───────────────┬───────────────┘
                     reads & writes   │   reads & writes
              ┌──────────────────────┼──────────────────────┐
              │                      │                      │
      app.py (port 8501)                          pos_app.py (port 8502)
      ShellSwap Warehouse Slotting Console         Inventory & Sales Desk (demo)
      · 5 Tabs (see below)                         · Stands in for a real POS/WMS
      · Solves, validates, gates every chain        · "Record Sale" dispenses the
      · Tab 1 watches for bins held by                last unit -> calls the same
        external systems (POS banner ->               hold_vacancy_bin() and logs
        "Review plan")                                to sales_log
```

### Opening the POS / Inventory Desk (works locally & hosted)

Click **🛒 Open POS / Inventory Desk** in the left sidebar of `app.py` to open the POS desk in a new browser tab (`/?view=pos`). Because both tabs run against the same `data/shellswap.db`, recording a sale there immediately triggers the **Point-of-sale vacancy** banner back in Tab 1 (**Operations**) — both locally with a single command and when hosted on Streamlit Community Cloud.

You can also run the two apps as separate local processes on two ports:
```bash
# Terminal 1 — main dashboard
python -m streamlit run app.py --server.port 8501

# Terminal 2 — standalone POS/Inventory demo app (shares data/shellswap.db)
python -m streamlit run pos_app.py --server.port 8502
```

---

## Dashboard Guide (`app.py` — 5 Tabs, English & සිංහල)

1. **Operations** — Shift planner desk:
   - Select any location (dropdown covering Zones A–D, or type any of the 5,000 bin codes directly).
   - **Generate refill plan** (for empty/held vacancies) or **Relocate item** (for occupied bins: finds a profitable backfill chain *and* guarantees the current item a safe landing spot without discarding it, flagging advisory demotion warnings if a fast mover moves farther from dispatch).
   - **Review & approve** panel with step-by-step move cards, **Floor map**, **Alternatives considered**, **Show alternative**, **Approve / Reject** human gate, and a live SQLite **before vs. after diff** read directly from disk.
   - **Location & item lookup** expander to inspect live bin/SKU state and full past decision history.
   - **Sidebar controls**: English / සිංහල language switch, closed aisles selector, and **Administration** expander (seed, move cost, tunable safety rule thresholds persisted to SQLite, and Reset to Day 0).
2. **Performance** — Transparent **30-Day Replay** (ShellSwap vs. No-Reslotting Baseline):
   - Streams **live day-by-day progress** as it simulates (date, vacancies, chains approved, pallet moves, Zone A fast-mover %, daily metres saved).
   - Summarizes **what changed over 30 days**, renders a **Zone Migration table (Day 0 → Day 30)** across Zones A–D, and provides a **Day-by-Day Activity Inspector** to examine the exact vacancies and move cards executed on any day (Day 1–30).
   - Includes the honest **Demand Model vs. 14-Day Moving Average** table, CSV download, and **Alternate Seed Robustness Check**.
3. **Stress Tests** — **Individually runnable** stress replays & targeted safety checks (run one at a time; every run is isolated):
   - **Stress A (+30% Order Surge & Blocked Zone A Aisles 1–2):** 30-day replay with 40% of Zone A offline and 7–10 vacancies/day, reporting Input / Baseline / Result / Metric + live day-by-day progress.
   - **Stress B (30% Noisy Demand + 10% Missing Stock Records):** 30-day replay where solver velocity feeds are corrupted/zeroed while walking distance is evaluated against **true ground-truth demand**.
   - **4 Targeted Exception & Safety Checks** (isolated DB clones, each runnable independently):
     1. *Seasonal Peak Surge* — December-peak vacancy produces a valid 3–5 move profitable chain.
     2. *Constraint Safety* — blocks Aisle 1 and injects a 150 picks/day `frozen` SKU spike; proves zero-ML validator explicitly rejects unsafe moves (`TEMPERATURE_MISMATCH`, `BLOCKED_SOURCE`).
     3. *Human Gate Atomicity* — proves **Reject** leaves SQLite bit-for-bit unchanged and **Approve** commits atomically with an `audit_log` entry.
     4. *"No Chain" Under Prohibitive Move Cost* — verifies the solver returns `None` rather than forcing unprofitable moves.
4. **Layout & Audit** — Fast-mover slotting heatmap (aisle × level), zone occupancy summary, full `audit_log`, and **Inspect decision** to view the exact moves applied (or rejected) for any past decision alongside current live bin state.
5. **Shift Simulation** — 5 scripted, multi-step shift scenarios running on an isolated database (`data/shellswap_tab5.db`) so stepping through a demo shift never disturbs the live warehouse.

---

## Reproducible Benchmark Results (Seed 42, Clean Day-0 Warehouse)

All 30-day simulations compare **ShellSwap** against an identical seeded **No-Reslotting Baseline** on the pre-Christmas window (`2011-11-09` to `2011-12-08`) from Online Retail II:

| Scenario | Input Conditions | Baseline (No-Reslot) | ShellSwap Result (Day 30) | Key Metrics |
| :--- | :--- | :--- | :--- | :--- |
| **Normal Conditions** (`replay_report.json`) | 5–7 vacancies/day, move cost `8 m/day`, all 50 aisles open | Zone A fast movers flat at **55.0%** | Zone A fast movers **55.0% → 85.6%**; 178 chains (875 pallet moves) | **-26.93%** Day-30 travel (**-19.57%** cumulative, **806.9 km** saved), **1.38 h/wk** effort, **0** violations |
| **Stress A: Surge + Blocked Aisles** (`stress_surge_blocked_report.json`) | **+30% orders**, 7–10 vacancies/day, **Aisles 1–2 blocked** (40% of Zone A closed) | Zone A fast movers flat at **55.0%** under +30% surge | Zone A fast movers **55.0% → 76.4%** (packs open Aisles 3–5); 253 chains (1,129 moves) | **-28.18%** Day-30 travel (**-21.46%** cumulative, **1,149.8 km** saved), **1.97 h/wk** effort, **0** blocked-aisle/rule violations |
| **Stress B: Noisy & Missing Data** (`stress_noisy_data_report.json`) | **30% SKUs** with 0.1×–2.5× forecast noise + **10% SKUs** missing stock/pick feed | Zone A fast movers flat at **55.0%** (evaluated on *true* picks) | Zone A fast movers **55.0% → 79.8%**; 178 chains (880 moves) | **-21.24%** true Day-30 travel (**-14.79%** cumulative, **609.7 km** saved), **1.38 h/wk** effort, **0** violations |

---

## Data Honesty Statement

- **Real Demand & Seasonality:** Daily SKU pick counts and the pre-Christmas surge come from **Online Retail II** (Chen, 2012, UCI Machine Learning Repository, CC BY 4.0).
- **Synthetic Warehouse Attributes:** Floorplan geometry (5,000 bins, 500-bin Zone A), Day-0 slotting drift (~55% Zone A fast-mover share), pallet weights, temperature zones, size classes, and expiry days are deterministically generated from `seed=42`. Simulated results are clearly labelled as simulation benchmarks, not real-world warehouse savings.
- **POS/Sales activity** (`sales_log` from `pos_app.py`) is synthetic demo activity demonstrating the external-trigger pathway.
- **Forecaster benchmark, stated plainly:** `GradientBoostingRegressor` does **not** beat the 14-day moving-average baseline on raw forecast error (MAE `0.2497` vs. `0.2445`). Its advantage is specifically on ranking fast movers (**Top-800 recall `82.63%` vs. `81.50%`**), which is what candidate selection needs — and `data/processed/model_comparison.json` records both metrics transparently (`gbr_beats_ma_mae: false`).

---

## Hosting / Cloud Deployment (Streamlit Community Cloud)

Preprocessed, lightweight demand files (`data/processed/retail_sku_catalog.csv` and gzipped `data/processed/retail_daily_picks.csv.gz`, ~1.2 MB) and cached seed-42 benchmark JSONs are kept un-ignored in `.gitignore` so a fresh cloud deployment boots in seconds without downloading or parsing the 45 MB UCI Excel workbook.

To deploy on **Streamlit Community Cloud**:
1. Push your branch to GitHub (`git push`).
2. Create a new app pointing to `app.py` on `main`.
3. No secrets or environment variables are required.

---

## Project Structure

```
app.py                      Main ShellSwap Dashboard (5 tabs, English/සිංහල, port 8501)
ui_text.py                  Bilingual copy (EN/SI), CSS theme, and HTML card components
pos_app.py                  Standalone POS/Inventory demo app (shares data/shellswap.db, port 8502)
setup_and_run.bat           One-command Windows setup + verification + UI launch
requirements.txt            Python dependencies

shellswap/
  data_loader.py            Downloads & preprocesses Online Retail II (with .csv.gz fast cache)
  warehouse_gen.py          Seeded 5,000-bin / 4,000-SKU warehouse generator with Day-0 drift
  db.py                     SQLite schema + CSV mirror export/import (shared DB + isolated Tab 5 DB)
  rules_config.py           Planner-tunable safety-rule thresholds persisted in sim_meta
  forecaster.py             Fast-mover demand model (GBR vs. 14-day moving-average baseline)
  solver.py                 Bounded vacancy-chain DFS solver (k <= 5) + chain-aware relocation
  validator.py              Deterministic zero-ML safety rule validator
  gate.py                   Atomic human-approval gate with live-state re-verification & audit log
  simulation.py             30-day replay engine (live progress, zone migration, day logs, Stress A & B)
  scenarios.py              4 isolated verification checks (surge, safety, human gate, no-chain)
  day_scenarios.py          5 scripted multi-step shift scenarios (Shift Simulation tab)

scripts/
  setup_and_run.py          CLI bootstrap: DB init, 30-day replay, 4 checks, optional UI launch

tests/                      28 pytest unit & integration tests
data/processed/             Lightweight demand cache (.csv.gz) + reproducible JSON benchmark reports
```
