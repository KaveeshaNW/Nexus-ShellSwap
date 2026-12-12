"""UI-only helpers for the ShellSwap dashboard: English/Sinhala copy, the visual design
system (CSS) and small HTML components. Nothing here touches the solver, gate or DB."""

from __future__ import annotations

import html

import streamlit as st

LANGS = {"en": "English", "si": "සිංහල"}

# Zone colour coding (muted): A is next to the dispatch door, D is farthest.
ZONE_COLOR = {"A": "#21C354", "B": "#4C9AFF", "C": "#FFBD45", "D": "#FF6C6C"}

# Design tokens
INK = "#FAFAFA"
MUTED = "#A3A8B8"
ACCENT = "#FF4B4B"
GOOD = "#21C354"
WARN = "#FFBD45"
BAD = "#FF6C6C"
NEUTRAL = "#808495"

TEXT: dict[str, dict[str, str]] = {
    # ---- header / overview -----------------------------------------------------
    "app_subtitle": {"en": "Warehouse Slotting Console", "si": "ගබඩා ස්ථානගත කිරීමේ කොන්සෝලය"},
    "card_shelves": {"en": "Bin occupancy", "si": "බහාලුම් භාවිතය"},
    "card_shelves_sub": {"en": "{occ} of {total} locations occupied", "si": "ස්ථාන {total} න් {occ} ක් භාවිතයේ"},
    "card_fast": {"en": "Fast movers in Zone A", "si": "A කලාපයේ වේගවත් භාණ්ඩ"},
    "card_fast_sub": {"en": "Target ≥ 80%", "si": "ඉලක්කය ≥ 80%"},
    "card_decisions": {"en": "Decisions logged", "si": "සටහන් කළ තීරණ"},
    "card_decisions_sub": {"en": "Every move requires approval", "si": "සෑම ගෙනයාමකටම අනුමැතිය අවශ්‍යයි"},
    "todo_waiting": {"en": "{n} pending approval(s)", "si": "අනුමැතිය සඳහා {n} ක් රැඳී ඇත"},
    "todo_clear": {"en": "No pending approvals", "si": "රැඳී ඇති අනුමැති නැත"},
    # ---- tabs ------------------------------------------------------------------
    "tab1": {"en": "Operations", "si": "මෙහෙයුම්"},
    "tab2": {"en": "Performance", "si": "කාර්ය සාධනය"},
    "tab_stress": {"en": "Stress Tests", "si": "ආතති පරීක්ෂණ"},
    "tab3": {"en": "Layout & Audit", "si": "සැලැස්ම සහ විගණනය"},
    "tab4": {"en": "Shift Simulation", "si": "සේවා මුර අනුකරණය"},
    # ---- sidebar ---------------------------------------------------------------
    "sb_lang": {"en": "Language", "si": "භාෂාව"},
    "sb_blocked": {"en": "Closed aisles", "si": "වසා ඇති මංතීරු"},
    "sb_pos_link": {"en": "🛒 Open POS / Inventory Desk", "si": "🛒 විකුණුම් සහ තොග කවුළුව විවෘත කරන්න"},
    "sb_pos_cap": {
        "en": "Opens the POS / Inventory Desk in a new tab (shares the live warehouse DB both locally and when hosted). Record a sale there, then return here to review the triggered vacancy.",
        "si": "විකුණුම් සහ තොග කවුළුව නව ටැබයක විවෘත කරයි (දේශීයව සහ සජීවීව එකම දත්ත ගබඩාව භාවිතා කරයි). එහි විකුණුමක් සටහන් කර මෙහි සැලසුම සමාලෝචනය කරන්න.",
    },
    "sb_manager": {"en": "Administration", "si": "පරිපාලනය"},
    "sb_seed": {"en": "Simulation seed", "si": "අනුකරණ බීජය"},
    "sb_move_cost": {"en": "Move cost (m/day equivalent)", "si": "ගෙනයාමේ පිරිවැය (දිනකට මීටර් සමාන)"},
    "sb_rules": {"en": "Safety rules", "si": "ආරක්ෂක නීති"},
    "r_urgent": {"en": "Urgent expiry threshold (days)", "si": "හදිසි කල් ඉකුත්වීමේ සීමාව (දින)"},
    "r_high": {"en": "Top-rack perishable limit (days)", "si": "ඉහළ රාක්කයේ නරක්වන භාණ්ඩ සීමාව (දින)"},
    "r_depth": {"en": "Maximum moves per plan", "si": "සැලසුමකට උපරිම ගෙනයාම්"},
    "r_weight": {"en": "Weight warning threshold", "si": "බර අනතුරු ඇඟවීමේ සීමාව"},
    "r_save": {"en": "Save rules", "si": "නීති සුරකින්න"},
    "r_saved": {"en": "Rules saved and applied.", "si": "නීති සුරැකී ක්‍රියාත්මක විය."},
    "r_unsaved": {
        "en": "Unsaved changes apply to this session only.",
        "si": "නොසුරැකි වෙනස්කම් මෙම සැසියට පමණක් අදාළ වේ.",
    },
    "sb_reset": {"en": "Reset warehouse to Day 0", "si": "ගබඩාව 0 වන දිනට යළි සකසන්න"},
    "sb_resetting": {"en": "Resetting warehouse…", "si": "ගබඩාව යළි සකසමින්…"},
    "sb_reset_done": {"en": "Warehouse reset to Day 0.", "si": "ගබඩාව 0 වන දිනට යළි සකසන ලදී."},
    # ---- status words ----------------------------------------------------------
    "st_occupied": {"en": "Occupied", "si": "භාවිතයේ"},
    "st_empty": {"en": "Empty", "si": "හිස්"},
    "st_held": {"en": "On hold", "si": "රඳවා ඇත"},
    "zone": {"en": "Zone", "si": "කලාපය"},
    # ---- operations ------------------------------------------------------------
    "t1_ext_banner": {
        "en": "{n} location(s) vacated at point of sale are awaiting review.",
        "si": "විකුණුම් ස්ථානයේදී හිස් වූ ස්ථාන {n} ක් සමාලෝචනය සඳහා රැඳී ඇත.",
    },
    "t1_ext_pick": {"en": "Vacated location", "si": "හිස් වූ ස්ථානය"},
    "t1_ext_btn": {"en": "Review plan", "si": "සැලසුම සමාලෝචනය"},
    "t1_step1": {"en": "Select location", "si": "ස්ථානය තෝරන්න"},
    "t1_pick": {"en": "Location", "si": "ස්ථානය"},
    "t1_type": {"en": "Or enter a location code", "si": "නැතහොත් ස්ථාන කේතය ඇතුළත් කරන්න"},
    "t1_err_missing": {"en": "Location '{b}' was not found.", "si": "'{b}' ස්ථානය හමු නොවීය."},
    "t1_err_blocked": {
        "en": "Location '{b}' is in a closed aisle.",
        "si": "'{b}' ස්ථානය වසා ඇති මංතීරුවක ඇත.",
    },
    "t1_using": {"en": "{b} · {zone} {z} · {status}", "si": "{b} · {zone} {z} · {status}"},
    "t1_occupied_warn": {
        "en": "**{b}** is occupied. Use **Relocate item** for this location.",
        "si": "**{b}** භාවිතයේ ඇත. මෙම ස්ථානය සඳහා **භාණ්ඩය නැවත ස්ථානගත කරන්න** භාවිතා කරන්න.",
    },
    "t1_step2": {"en": "Choose action", "si": "ක්‍රියාව තෝරන්න"},
    "t1_hold_btn": {"en": "Generate refill plan", "si": "පිරවුම් සැලසුම සාදන්න"},
    "t1_clear_btn": {"en": "Release", "si": "මුදා හරින්න"},
    "t1_reloc_btn": {"en": "Relocate item", "si": "භාණ්ඩය නැවත ස්ථානගත කරන්න"},
    "t1_queue": {"en": "Misplaced items (highest priority)", "si": "වැරදි ස්ථානවල භාණ්ඩ (ප්‍රමුඛතාව අනුව)"},
    "t1_step3": {"en": "Review & approve", "si": "සමාලෝචනය සහ අනුමැතිය"},
    "t1_idle": {
        "en": "Select an empty location, then choose **Generate refill plan**.",
        "si": "හිස් ස්ථානයක් තෝරා **පිරවුම් සැලසුම සාදන්න** තෝරන්න.",
    },
    "t1_from_pos": {"en": "Point-of-sale vacancy", "si": "විකුණුම් ස්ථානයේ පුරප්පාඩුව"},
    "t1_from_scn": {
        "en": "Shift simulation · Scenario {id} ({name}) · Step {step}",
        "si": "සේවා මුර අනුකරණය · අවස්ථාව {id} ({name}) · පියවර {step}",
    },
    "t1_reloc_head": {"en": "Item relocation", "si": "භාණ්ඩ නැවත ස්ථානගත කිරීම"},
    # ---- review (vacancy chain) -----------------------------------------------
    "rv_no_chain": {
        "en": "No beneficial moves found for **{b}**. Current placement is already optimal.",
        "si": "**{b}** සඳහා ප්‍රයෝජනවත් ගෙනයාම් හමු නොවීය. වත්මන් ස්ථානගත කිරීම දැනටමත් ප්‍රශස්තයි.",
    },
    "rv_ready": {
        "en": "**{n}-move plan** to refill **{b}**{alt}",
        "si": "**{b}** පිරවීමට **ගෙනයාම් {n} ක සැලසුමක්**{alt}",
    },
    "rv_alt": {"en": " · alternative {n}", "si": " · විකල්පය {n}"},
    "rv_walk": {"en": "Travel saved", "si": "ඉතිරි වූ ගමන් දුර"},
    "rv_walk_val": {"en": "{v} m/day", "si": "දිනකට මී. {v}"},
    "rv_time": {"en": "Est. duration", "si": "ඇස්තමේන්තු කාලය"},
    "rv_min": {"en": "{v} min", "si": "මිනිත්තු {v}"},
    "rv_warn": {"en": "Advisory: ", "si": "උපදෙස: "},
    "rv_name": {"en": "Approver", "si": "අනුමත කරන්නා"},
    "rv_yes": {"en": "Approve", "si": "අනුමත කරන්න"},
    "rv_no": {"en": "Reject", "si": "ප්‍රතික්ෂේප කරන්න"},
    "rv_other": {"en": "Show alternative", "si": "විකල්පයක් පෙන්වන්න"},
    "rv_no_more": {
        "en": "No further safe alternatives exist for this location.",
        "si": "මෙම ස්ථානය සඳහා වෙනත් ආරක්ෂිත විකල්ප නොමැත.",
    },
    "rv_why": {"en": "Alternatives considered", "si": "සලකා බැලූ විකල්ප"},
    "rv_map": {"en": "Floor map", "si": "බිම් සැලැස්ම"},
    "rv_map_cap": {
        "en": "Grey: vacancy · Red: source · Green: destination",
        "si": "අළු: පුරප්පාඩුව · රතු: මූලාශ්‍රය · කොළ: ගමනාන්තය",
    },
    "rv_cost": {"en": "Move cost", "si": "ගෙනයාමේ පිරිවැය"},
    "rv_alt_none": {
        "en": "No other beneficial plan exists once this plan's source locations are excluded.",
        "si": "මෙම සැලසුමේ මූලාශ්‍ර ස්ථාන ඉවත් කළ පසු වෙනත් ප්‍රයෝජනවත් සැලසුමක් නැත.",
    },
    "step_lbl": {"en": "STEP", "si": "පියවර"},
    # ---- move rows -------------------------------------------------------------
    "card_take": {"en": "From", "si": "සිට"},
    "card_put": {"en": "To", "si": "දක්වා"},
    "card_dist": {"en": "{a} m → {b} m", "si": "මී. {a} → මී. {b}"},
    "card_dist_lbl": {"en": "Distance to dispatch", "si": "පිටත් කිරීමට දුර"},
    # ---- relocation ------------------------------------------------------------
    "rl_none": {
        "en": "No safe destination is available for the item in **{b}**. No changes were made.",
        "si": "**{b}** හි භාණ්ඩයට ආරක්ෂිත ගමනාන්තයක් නොමැත. කිසිදු වෙනසක් සිදු නොවීය.",
    },
    "rl_ready_chain": {
        "en": "**{total}-move plan.** {n} moves refill **{src}**; its current item moves to **{dst}**.",
        "si": "**ගෙනයාම් {total} ක සැලසුම.** ගෙනයාම් {n} කින් **{src}** පිරවේ; එහි භාණ්ඩය **{dst}** වෙත යයි.",
    },
    "rl_ready_nochain": {
        "en": "The item in **{src}** moves to **{dst}**. {src} will remain empty.",
        "si": "**{src}** හි භාණ්ඩය **{dst}** වෙත යයි. {src} හිස්ව පවතී.",
    },
    "rl_item_title": {"en": "Item being relocated", "si": "ස්ථානගත කරන භාණ්ඩය"},
    "rl_fill_title": {"en": "Refill moves", "si": "පිරවුම් ගෙනයාම්"},
    "rl_fast": {"en": "Fast mover", "si": "වේගවත් භාණ්ඩය"},
    "rl_slow": {"en": "Slow mover", "si": "මන්දගාමී භාණ්ඩය"},
    "rl_demotion": {
        "en": "This fast mover will be placed farther from dispatch ({a} m → {b} m). No closer safe location was available.",
        "si": "මෙම වේගවත් භාණ්ඩය පිටත් කිරීමේ ස්ථානයෙන් ඈතට යයි (මී. {a} → මී. {b}). ළඟ ආරක්ෂිත ස්ථානයක් නොතිබුණි.",
    },
    "rl_yes": {"en": "Approve", "si": "අනුමත කරන්න"},
    # ---- result ----------------------------------------------------------------
    "pf_done": {"en": "Approved and saved · Record #{id}", "si": "අනුමත කර සුරකින ලදී · වාර්තාව #{id}"},
    "pf_cancel": {
        "en": "Rejected · No changes made · Record #{id}",
        "si": "ප්‍රතික්ෂේප විය · වෙනසක් නැත · වාර්තාව #{id}",
    },
    "pf_dismiss": {"en": "Dismiss", "si": "ඉවත් කරන්න"},
    "pf_table_title": {
        "en": "Database changes — before vs. after (live read from SQLite)",
        "si": "දත්ත සමුදාය වෙනස්කම් — පෙර සහ පසු (SQLite වෙතින් සජීවීව කියවා ඇත)",
    },
    "pf_empty": {"en": "— empty —", "si": "— හිස් —"},
    "pf_yes": {"en": "Changed", "si": "වෙනස් විය"},
    "pf_no": {"en": "No change", "si": "වෙනසක් නැත"},
    "pf_col_bin": {"en": "Bin", "si": "ස්ථානය"},
    "pf_col_item": {"en": "SKU before → after", "si": "SKU පෙර → පසු"},
    "pf_col_status": {"en": "Status before → after", "si": "තත්ත්වය පෙර → පසු"},
    # ---- lookup ----------------------------------------------------------------
    "gl_title": {"en": "Location & item lookup", "si": "ස්ථාන සහ භාණ්ඩ සෙවීම"},
    "gl_input": {"en": "Location or item code", "si": "ස්ථාන හෝ භාණ්ඩ කේතය"},
    "gl_missing": {"en": "No location or item matches `{q}`.", "si": "`{q}` ට ගැළපෙන ස්ථානයක් හෝ භාණ්ඩයක් නැත."},
    "gl_bin": {"en": "**Location {q}** · current state", "si": "**ස්ථානය {q}** · වත්මන් තත්ත්වය"},
    "gl_sku": {"en": "**Item {q}** · {d} · current locations", "si": "**භාණ්ඩය {q}** · {d} · වත්මන් ස්ථාන"},
    "gl_sku_none": {"en": "Not currently stored.", "si": "දැනට ගබඩා කර නැත."},
    "gl_hist": {"en": "**Decision history** · {n}", "si": "**තීරණ ඉතිහාසය** · {n}"},
    "gl_hist_none": {"en": "No decisions recorded.", "si": "තීරණ සටහන් වී නැත."},
    # ---- performance -----------------------------------------------------------
    "t2_title": {"en": "30-day performance", "si": "දින 30 කාර්ය සාධනය"},
    "t2_intro": {"en": "ShellSwap compared with a no-reslotting baseline.", "si": "නැවත ස්ථානගත නොකරන මූලික තත්ත්වය සමඟ සැසඳීම."},
    "t2_run": {"en": "Run 30-day replay", "si": "දින 30 ප්‍රතිධාවනය"},
    "t2_spinner": {"en": "Running 30-day replay…", "si": "දින 30 ප්‍රතිධාවනය සිදු වෙමින්…"},
    "t2_done": {"en": "Replay complete.", "si": "ප්‍රතිධාවනය සම්පූර්ණයි."},
    "t2_empty": {"en": "Run the 30-day replay to view results.", "si": "ප්‍රතිඵල බැලීමට දින 30 ප්‍රතිධාවනය ක්‍රියාත්මක කරන්න."},
    "t2_k1": {"en": "Fast movers in Zone A", "si": "A කලාපයේ වේගවත් භාණ්ඩ"},
    "t2_k1_sub": {"en": "Day 0: {a}% · Target > 80%", "si": "0 වන දිනය: {a}% · ඉලක්කය > 80%"},
    "t2_k2": {"en": "Travel reduction", "si": "ගමන් දුර අඩුවීම"},
    "t2_k2_sub": {"en": "Cumulative {c}% · Target > 10%", "si": "සමුච්චිත {c}% · ඉලක්කය > 10%"},
    "t2_k3": {"en": "Planner effort", "si": "සැලසුම්කරු කාලය"},
    "t2_k3_val": {"en": "{h} h/wk", "si": "සතියට පැය {h}"},
    "t2_k3_sub": {"en": "Baseline 4.0 · Target < 1.5", "si": "මූලික 4.0 · ඉලක්කය < 1.5"},
    "t2_k4": {"en": "Rule violations", "si": "නීති උල්ලංඝන"},
    "t2_k4_sub": {"en": "{n} plans evaluated · Target 0", "si": "සැලසුම් {n} ක් ඇගයූ · ඉලක්කය 0"},
    "t2_c1": {"en": "Fast movers in Zone A (%)", "si": "A කලාපයේ වේගවත් භාණ්ඩ (%)"},
    "t2_c2": {"en": "Daily travel distance (m)", "si": "දෛනික ගමන් දුර (මී.)"},
    "t2_with": {"en": "ShellSwap", "si": "ShellSwap"},
    "t2_without": {"en": "Baseline", "si": "මූලික"},
    "t2_details": {"en": "Model accuracy & data export", "si": "ආකෘති නිරවද්‍යතාව සහ දත්ත අපනයනය"},
    "t2_model": {
        "en": "**Demand model vs. 14-day moving average**",
        "si": "**ඉල්ලුම් ආකෘතිය සහ දින 14 චලනය වන සාමාන්‍යය**",
    },
    "t2_download": {"en": "Download daily series (CSV)", "si": "දෛනික දත්ත බාගන්න (CSV)"},
    "t2_seed_exp": {"en": "Robustness check (alternate seed)", "si": "ස්ථාවරත්ව පරීක්ෂාව (වෙනත් බීජයක්)"},
    "t2_alt_seed": {"en": "Seed", "si": "බීජය"},
    "t2_alt_run": {"en": "Run comparison", "si": "සැසඳීම ක්‍රියාත්මක කරන්න"},
    "t2_overlay": {"en": "**Fast movers in Zone A · seed comparison**", "si": "**A කලාපයේ වේගවත් භාණ්ඩ · බීජ සැසඳීම**"},
    "t2_what_changed": {
        "en": "**What changed over 30 days:** {vac} vacancies opened → **{chains} swap chains** approved (**{moves} pallet moves**), {no_chain} declined as unprofitable. Total pick walking saved: **{km} km**.",
        "si": "**දින 30 තුළ සිදු වූ වෙනස්කම්:** පුරප්පාඩු {vac} ක් → **සැලසුම් {chains}** ක් අනුමත විය (**ගෙනයාම් {moves}**), {no_chain} ක් ප්‍රතික්ෂේප විය. මුළු ඉතිරි වූ ගමන් දුර: **කි.මී. {km}**.",
    },
    "t2_zone_mig": {"en": "Zone migration (Day 0 → Day 30)", "si": "කලාප මාරුවීම (0 වන දිනය → 30 වන දිනය)"},
    "t2_zone_mig_cap": {
        "en": "Shows how top-20% fast-moving SKUs physically migrated from back zones (C/D) into Zone A over the 30-day replay.",
        "si": "දින 30 ප්‍රතිධාවනය තුළ වේගවත් භාණ්ඩ පසුපස කලාපවලින් (C/D) A කලාපය වෙත මාරු වූ ආකාරය පෙන්වයි.",
    },
    "t2_day_insp": {"en": "Day-by-day activity inspector", "si": "දිනපතා ක්‍රියාකාරකම් පරීක්ෂකය"},
    "t2_day_insp_cap": {
        "en": "Pick any simulated day to inspect the exact vacancies, swap chains, and pallet moves executed on that day.",
        "si": "එදින සිදු වූ පුරප්පාඩු, සැලසුම් සහ ගෙනයාම් පරීක්ෂා කිරීමට ඕනෑම දිනයක් තෝරන්න.",
    },
    "t2_day_pick": {"en": "Inspect day", "si": "පරීක්ෂා කරන දිනය"},
    "t2_live_day": {
        "en": "Day {d}/{t} ({date}) · {vac} vacancies → {ch} chains ({mv} moves) · Zone A fast movers: {za}% (baseline {ctrl}%) · Saved {saved} m today",
        "si": "දිනය {d}/{t} ({date}) · පුරප්පාඩු {vac} → සැලසුම් {ch} (ගෙනයාම් {mv}) · A කලාපය: {za}% (මූලික {ctrl}%) · අද ඉතිරිය මී. {saved}",
    },
    "t2_stale_cache": {
        "en": "This cached report was created before detailed day-by-day logging was added. Click **Run 30-day replay** above to generate full zone migration and per-day move logs.",
        "si": "සවිස්තරාත්මක දිනපතා සටහන් බැලීමට ඉහත **දින 30 ප්‍රතිධාවනය** ක්ලික් කරන්න.",
    },
    # ---- stress tests ----------------------------------------------------------
    "ts_title": {"en": "Stress & exception testing", "si": "ආතති සහ විශේෂ අවස්ථා පරීක්ෂණ"},
    "ts_intro": {
        "en": "Run each stress replay or targeted safety check **individually** — each test runs on an isolated copy of the warehouse and reports **Input, Baseline, Result, and Metric**.",
        "si": "සෑම ආතති හෝ ආරක්ෂක පරීක්ෂණයක්ම **වෙන වෙනම** ක්‍රියාත්මක කරන්න — සෑම පරීක්ෂණයක්ම වෙනම ගබඩා පිටපතක ධාවනය වේ.",
    },
    "ts_sec_replays": {"en": "30-day stress replays (ShellSwap vs. Baseline)", "si": "දින 30 ආතති ප්‍රතිධාවන (ShellSwap සහ මූලික තත්ත්වය)"},
    "ts_sec_checks": {"en": "Targeted exception & safety checks (isolated DB clones)", "si": "විශේෂ අවස්ථා සහ ආරක්ෂක පරීක්ෂණ"},
    "ts_a_title": {"en": "Stress A · +30% Order Surge & Blocked Zone A Aisles (1–2)", "si": "ආතති A · +30% ඇණවුම් වැඩිවීම සහ A කලාපයේ මංතීරු 1–2 වැසීම"},
    "ts_a_desc": {
        "en": "Simulates a **+30% order surge**, **7–10 vacancies/day**, and **40% of Zone A closed** (Aisles 1 & 2 blocked for maintenance). Tests whether ShellSwap adapts around closures with zero violations.",
        "si": "+30% ඇණවුම් වැඩිවීමක් සහ A කලාපයේ මංතීරු 1–2 වසා ඇති විට ආරක්ෂිතව ක්‍රියාත්මක වේදැයි පරීක්ෂා කරයි.",
    },
    "ts_a_btn": {"en": "Run Stress A (+30% Surge & Blocked Aisles)", "si": "ආතති A ධාවනය කරන්න"},
    "ts_b_title": {"en": "Stress B · 30% Noisy Demand + 10% Missing Stock Records", "si": "ආතති B · 30% දෝෂ සහිත ඉල්ලුම + 10% අතුරුදහන් තොග වාර්තා"},
    "ts_b_desc": {
        "en": "Corrupts solver velocity inputs on **30% of SKUs** (0.1×–2.5× noise) and zeroes out **10% of SKUs** as missing stock records — while evaluating walking distance against **true ground-truth demand**.",
        "si": "දෝෂ සහිත දත්ත සහ අතුරුදහන් තොග වාර්තා යටතේ සත්‍ය ඉල්ලුමට සාපේක්ෂව කාර්ය සාධනය පරීක්ෂා කරයි.",
    },
    "ts_b_btn": {"en": "Run Stress B (Noisy Demand & Missing Records)", "si": "ආතති B ධාවනය කරන්න"},
    "ts_c1_title": {"en": "Check 1 · Seasonal Peak Surge (3–5 Move Chain)", "si": "පරීක්ෂණය 1 · උච්ච සමය (ගෙනයාම් 3–5)"},
    "ts_c1_btn": {"en": "Run Check 1", "si": "පරීක්ෂණය 1 ධාවනය"},
    "ts_c2_title": {"en": "Check 2 · Constraint Safety (Frozen SKU Spike + Blocked Aisle 1)", "si": "පරීක්ෂණය 2 · ආරක්ෂක නීති (ශීතකළ භාණ්ඩ + වසා ඇති මංතීරුව)"},
    "ts_c2_btn": {"en": "Run Check 2", "si": "පරීක්ෂණය 2 ධාවනය"},
    "ts_c3_title": {"en": "Check 3 · Human Gate Atomicity (Reject vs. Approve)", "si": "පරීක්ෂණය 3 · මානව අනුමැතිය (ප්‍රතික්ෂේප සහ අනුමත)"},
    "ts_c3_btn": {"en": "Run Check 3", "si": "පරීක්ෂණය 3 ධාවනය"},
    "ts_c4_title": {"en": "Check 4 · 'No Chain' Under Prohibitive Move Cost", "si": "පරීක්ෂණය 4 · අධික පිරිවැය යටතේ සැලසුම් ප්‍රතික්ෂේප කිරීම"},
    "ts_c4_btn": {"en": "Run Check 4", "si": "පරීක්ෂණය 4 ධාවනය"},
    "ts_not_run": {"en": "Not run yet — click the button above to test this scenario.", "si": "තවම ධාවනය කර නැත — පරීක්ෂා කිරීමට ඉහත බොත්තම ක්ලික් කරන්න."},
    # ---- layout & audit --------------------------------------------------------
    "t4_title": {"en": "Warehouse layout & audit trail", "si": "ගබඩා සැලැස්ම සහ විගණන සටහන"},
    "t4_heat": {"en": "**Fast-mover placement by aisle and level**", "si": "**මංතීරුව සහ මට්ටම අනුව වේගවත් භාණ්ඩ ස්ථානගත කිරීම**"},
    "t4_heat_cap": {
        "en": "Aisle 1 is nearest dispatch. Green: fast movers in prime locations · Red: slow movers occupying them · Grey: empty.",
        "si": "මංතීරු 1 පිටත් කිරීමේ ස්ථානයට ළඟම. කොළ: හොඳ ස්ථානවල වේගවත් භාණ්ඩ · රතු: එම ස්ථානවල මන්දගාමී භාණ්ඩ · අළු: හිස්.",
    },
    "t4_zone": {"en": "Zone summary", "si": "කලාප සාරාංශය"},
    "t4_audit": {"en": "Recent decisions", "si": "මෑත තීරණ"},
    "t4_audit_none": {"en": "No decisions recorded yet.", "si": "තවම තීරණ සටහන් වී නැත."},
    "t4_audit_full": {"en": "Full audit log", "si": "සම්පූර්ණ විගණන සටහන"},
    "t4_approved": {"en": "Approved", "si": "අනුමතයි"},
    "t4_rejected": {"en": "Rejected", "si": "ප්‍රතික්ෂේපයි"},
    "t4_jump": {"en": "Inspect a decision", "si": "තීරණයක් පරීක්ෂා කරන්න"},
    "t4_jump_pick": {"en": "Decision", "si": "තීරණය"},
    "t4_jump_btn": {"en": "Inspect decision", "si": "තීරණය පරීක්ෂා කරන්න"},
    "t4_jump_cap": {"en": "Decision on vacancy {b} · moves made", "si": "ස්ථානය {b} පිළිබඳ තීරණය · සිදු කළ මාරුවීම්"},
    "t4_dec_applied": {
        "en": "Approved — these {n} move(s) were written to the database.",
        "si": "අනුමතයි — මෙම මාරුවීම් {n} ක් දත්ත සමුදායට ලිවිණි.",
    },
    "t4_dec_not_applied": {
        "en": "Rejected — these {n} proposed move(s) were NOT applied; the database is unchanged.",
        "si": "ප්‍රතික්ෂේපයි — මෙම යෝජිත මාරුවීම් {n} ක් අදාළ නොකළේය; දත්ත සමුදාය වෙනස් වී නැත.",
    },
    "t4_col_sku": {"en": "SKU", "si": "SKU"},
    "t4_col_route": {"en": "From → To", "si": "සිට → දක්වා"},
    "t4_col_dist": {"en": "Distance before → after", "si": "දුර පෙර → පසු"},
    "t4_still_here": {"en": "Still there now", "si": "තවමත් එහි ඇත"},
    "t4_moved_again": {"en": "Moved again since", "si": "පසුව නැවත ගෙනයන ලදී"},
    # ---- shift simulation ------------------------------------------------------
    "t5_title": {"en": "Shift simulation", "si": "සේවා මුර අනුකරණය"},
    "t5_intro": {
        "en": "Step through a scripted shift. Each vacancy generates a plan in **Operations** for approval.",
        "si": "සැලසුම් කළ සේවා මුරයක් පියවරෙන් පියවර ධාවනය කරන්න. සෑම පුරප්පාඩුවක් සඳහාම අනුමැතියට සැලසුමක් **මෙහෙයුම්** තුළ දිස්වේ.",
    },
    "t5_warn": {
        "en": "Runs on a separate simulation database. Live warehouse data is not affected.",
        "si": "වෙනම අනුකරණ දත්ත ගබඩාවක ක්‍රියාත්මක වේ. සජීවී ගබඩා දත්තවලට බලපෑමක් නැත.",
    },
    "t5_choose": {"en": "Scenario", "si": "අවස්ථාව"},
    "t5_fmt": {
        "en": "Scenario {i}: {name} · {s} steps · {v} vacancies",
        "si": "අවස්ථාව {i}: {name} · පියවර {s} · පුරප්පාඩු {v}",
    },
    "t5_start": {"en": "Start scenario", "si": "අවස්ථාව ආරම්භ කරන්න"},
    "t5_spinner": {"en": "Preparing simulation…", "si": "අනුකරණය සූදානම් කරමින්…"},
    "t5_started": {"en": "Scenario started: {name}", "si": "අවස්ථාව ආරම්භ විය: {name}"},
    "t5_idle": {"en": "Select a scenario and choose **Start scenario**.", "si": "අවස්ථාවක් තෝරා **අවස්ථාව ආරම්භ කරන්න** තෝරන්න."},
    "t5_step": {"en": "**Step {s} of {t}** · {name}", "si": "**පියවර {s} / {t}** · {name}"},
    "t5_next": {"en": "Next step", "si": "ඊළඟ පියවර"},
    "t5_done": {"en": "Scenario complete.", "si": "අවස්ථාව සම්පූර්ණයි."},
    "t5_pending": {
        "en": "A plan is awaiting approval in **Operations**.",
        "si": "සැලසුමක් **මෙහෙයුම්** තුළ අනුමැතිය සඳහා රැඳී ඇත.",
    },
    "t5_log": {"en": "Event log", "si": "සිදුවීම් සටහන"},
    "t5_log_none": {"en": "No events yet.", "si": "තවම සිදුවීම් නැත."},
    "log_routine": {
        "en": "Step {s} · Routine activity, no action required.",
        "si": "පියවර {s} · සාමාන්‍ය ක්‍රියාකාරකම්, ක්‍රියාමාර්ගයක් අවශ්‍ය නැත.",
    },
    "log_none_left": {
        "en": "Step {s} · Zone {z}: no occupied location available to vacate.",
        "si": "පියවර {s} · කලාපය {z}: හිස් කිරීමට භාවිතයේ ඇති ස්ථානයක් නැත.",
    },
    "log_chain": {
        "en": "Step {s} · {b} (Zone {z}) vacated · {n}-move plan awaiting approval.",
        "si": "පියවර {s} · {b} (කලාපය {z}) හිස් විය · ගෙනයාම් {n} ක සැලසුමක් අනුමැතියට රැඳී ඇත.",
    },
    "log_nochain": {
        "en": "Step {s} · {b} (Zone {z}) vacated · no beneficial plan.",
        "si": "පියවර {s} · {b} (කලාපය {z}) හිස් විය · ප්‍රයෝජනවත් සැලසුමක් නැත.",
    },
}


def lang() -> str:
    return st.session_state.get("lang", "en")


def t(key: str, **kwargs) -> str:
    """Label in the current language (falls back to English, then the key itself)."""
    entry = TEXT.get(key, {})
    s = entry.get(lang()) or entry.get("en") or key
    return s.format(**kwargs) if kwargs else s


def status_word(status: str) -> str:
    return t(f"st_{status}") if f"st_{status}" in TEXT else status


def bin_option_label(bin_id: str, status: str | None = None) -> str:
    """Plain-text dropdown label: 'A-01-01-1   Zone A · Empty'."""
    label = f"{bin_id}   ·   {t('zone')} {bin_id[:1]}"
    return f"{label}   ·   {status_word(status)}" if status else label


def zone_badge(bin_id: str) -> str:
    """Tinted chip for a bin code, coloured by its zone letter (first character)."""
    zone = (bin_id or "?")[0]
    color = ZONE_COLOR.get(zone, MUTED)
    return (
        f'<span class="ss-bin" style="color:{color};background:{color}1F;border-color:{color}55">'
        f"{html.escape(bin_id)}</span>"
    )


def step_card(step: int, sku_id: str, desc: str, from_bin: str, to_bin: str, d_old: float, d_new: float) -> str:
    """One row of a move list: index, item, route and distance-to-dispatch change."""
    closer = d_new <= d_old
    trend = "ss-up" if closer else "ss-down"
    return (
        '<div class="ss-move">'
        f'<div class="ss-idx">{step:02d}</div>'
        '<div class="ss-item">'
        f'<div class="ss-name">{html.escape(desc or sku_id)}</div>'
        f'<div class="ss-code">{html.escape(sku_id)}</div>'
        "</div>"
        '<div class="ss-route">'
        f"{zone_badge(from_bin)}"
        '<span class="ss-arrow">→</span>'
        f"{zone_badge(to_bin)}"
        "</div>"
        f'<div class="ss-dist {trend}">'
        f'<div class="ss-dist-lbl">{t("card_dist_lbl")}</div>'
        f'{t("card_dist", a=f"{d_old:.0f}", b=f"{d_new:.0f}")}'
        "</div>"
        "</div>"
    )


def move_list(rows_html: str) -> str:
    return f'<div class="ss-list">{rows_html}</div>'


def decision_move_row(
    step: int, sku_id: str, desc: str, from_bin: str, to_bin: str, d_old: float, d_new: float, still_in_place: bool
) -> str:
    """One row of an audited decision's moves: same shape as step_card, plus a chip showing
    whether the destination bin still holds this SKU today (vs. having been moved again since)."""
    closer = d_new <= d_old
    trend = "ss-up" if closer else "ss-down"
    state_chip = status_chip(
        t("t4_still_here") if still_in_place else t("t4_moved_again"),
        "ok" if still_in_place else "neutral",
    )
    return (
        '<div class="ss-move">'
        f'<div class="ss-idx">{step:02d}</div>'
        '<div class="ss-item">'
        f'<div class="ss-name">{html.escape(desc or sku_id)}</div>'
        f'<div class="ss-code">{html.escape(sku_id)}</div>'
        "</div>"
        '<div class="ss-route">'
        f"{zone_badge(from_bin)}"
        '<span class="ss-arrow">→</span>'
        f"{zone_badge(to_bin)}"
        f"{state_chip}"
        "</div>"
        f'<div class="ss-dist {trend}">'
        f'<div class="ss-dist-lbl">{t("card_dist_lbl")}</div>'
        f'{t("card_dist", a=f"{d_old:.0f}", b=f"{d_new:.0f}")}'
        "</div>"
        "</div>"
    )


def diff_row(bin_id: str, left_before: str, left_after: str, right_before: str, right_after: str, changed: bool) -> str:
    """One row of a before/after diff card: a bin, its item change and its status change."""
    chip = status_chip(t("pf_yes"), "ok") if changed else status_chip(t("pf_no"), "neutral")
    return (
        '<div class="ss-diff-row">'
        f"{zone_badge(bin_id)}"
        '<div class="ss-diff-change">'
        f'<span class="ss-diff-before">{html.escape(str(left_before))}</span>'
        '<span class="ss-diff-arrow">→</span>'
        f'<span class="ss-diff-after">{html.escape(str(left_after))}</span>'
        "</div>"
        '<div class="ss-diff-change">'
        f'<span class="ss-diff-before">{html.escape(str(right_before))}</span>'
        '<span class="ss-diff-arrow">→</span>'
        f'<span class="ss-diff-after">{html.escape(str(right_after))}</span>'
        "</div>"
        f"{chip}"
        "</div>"
    )


def diff_card(head_cols: tuple[str, str, str], rows_html: str) -> str:
    """Liquid-glass card wrapping a set of diff_row entries, with a small column header."""
    bin_h, left_h, right_h = head_cols
    return (
        '<div class="ss-diff">'
        '<div class="ss-diff-head">'
        f"<span>{html.escape(bin_h)}</span><span>{html.escape(left_h)}</span>"
        f"<span>{html.escape(right_h)}</span><span></span>"
        "</div>"
        f"{rows_html}"
        "</div>"
    )


def glance_card(title: str, value: str, sub: str, color: str | None = None) -> str:
    """KPI tile. `color` drives only the small status dot, not the number."""
    dot = f'<span class="ss-dot" style="background:{color};color:{color}"></span>' if color else ""
    sub_style = f' style="color:{color};background:{color}1F"' if color else ""
    return (
        '<div class="ss-kpi">'
        f'<div class="ss-kpi-label">{html.escape(title)}</div>'
        f'<div class="ss-kpi-value">{html.escape(value)}</div>'
        f'<div class="ss-kpi-sub"{sub_style}>{dot}{html.escape(sub)}</div>'
        "</div>"
    )


def traffic_color(pct: float, good: float, ok: float) -> str:
    return GOOD if pct >= good else (WARN if pct >= ok else BAD)


def page_header(title: str, subtitle: str, status_text: str, pending: bool) -> str:
    pill_cls = "ss-pill ss-pill-warn" if pending else "ss-pill ss-pill-ok"
    return (
        '<div class="ss-header">'
        '<div class="ss-brand">'
        '<div class="ss-logo">🐚</div>'
        "<div>"
        f'<div class="ss-title">{html.escape(title)}</div>'
        f'<div class="ss-subtitle">{html.escape(subtitle)}</div>'
        "</div></div>"
        f'<div class="{pill_cls}"><span class="ss-pill-dot"></span>{html.escape(status_text)}</div>'
        "</div>"
    )


def status_chip(text: str, kind: str) -> str:
    return f'<span class="ss-chip ss-chip-{kind}">{html.escape(text)}</span>'


def audit_row(approved: bool, audit_id, bin_id: str, approver: str, timestamp: str) -> str:
    chip = status_chip(t("t4_approved"), "ok") if approved else status_chip(t("t4_rejected"), "bad")
    return (
        '<div class="ss-arow">'
        f'<span class="ss-aid">#{html.escape(str(audit_id))}</span>'
        f"{chip}"
        f"{zone_badge(bin_id)}"
        f'<span class="ss-aname">{html.escape(str(approver))}</span>'
        f'<span class="ss-atime">{html.escape(str(timestamp))}</span>'
        "</div>"
    )


def log_list(lines: list[str]) -> str:
    items = "".join(f'<div class="ss-log-row">{html.escape(line)}</div>' for line in lines)
    return f'<div class="ss-log">{items}</div>'


# ---- table column headers & cell values ---------------------------------------
COLS: dict[str, dict[str, str]] = {
    "bin_id": {"en": "Location", "si": "ස්ථානය"},
    "vacancy_bin_id": {"en": "Location", "si": "ස්ථානය"},
    "sku_id": {"en": "Item code", "si": "භාණ්ඩ කේතය"},
    "stock_code": {"en": "Stock code", "si": "තොග කේතය"},
    "description": {"en": "Description", "si": "විස්තරය"},
    "zone": {"en": "Zone", "si": "කලාපය"},
    "aisle": {"en": "Aisle", "si": "මංතීරුව"},
    "rack": {"en": "Rack", "si": "රාක්කය"},
    "level": {"en": "Level", "si": "මට්ටම"},
    "distance_m": {"en": "Distance (m)", "si": "දුර (මී.)"},
    "max_weight_kg": {"en": "Max weight (kg)", "si": "උපරිම බර (කි.ග්‍රෑ.)"},
    "weight_kg": {"en": "Weight (kg)", "si": "බර (කි.ග්‍රෑ.)"},
    "temp_zone": {"en": "Temperature", "si": "උෂ්ණත්වය"},
    "size_class": {"en": "Size", "si": "ප්‍රමාණය"},
    "is_blocked": {"en": "Blocked", "si": "අවහිරයි"},
    "is_perishable": {"en": "Perishable", "si": "නරක් වන"},
    "expiry_days": {"en": "Expiry (days)", "si": "කල් ඉකුත්වීම (දින)"},
    "status": {"en": "Status", "si": "තත්ත්වය"},
    "pred_picks": {"en": "Forecast picks/day", "si": "අපේක්ෂිත දෛනික තේරීම්"},
    "potential_saving": {"en": "Potential saving (m/day)", "si": "හැකි ඉතිරිය (දිනකට මී.)"},
    "id": {"en": "Record", "si": "වාර්තාව"},
    "timestamp": {"en": "Time", "si": "වේලාව"},
    "action": {"en": "Decision", "si": "තීරණය"},
    "approver": {"en": "Approver", "si": "අනුමත කළේ"},
    "chain_json": {"en": "Moves (raw)", "si": "ගෙනයාම් (මූලික දත්ත)"},
    "net_delta_d_m": {"en": "Travel saved (m/day)", "si": "ඉතිරි වූ දුර (දිනකට මී.)"},
    "move_cost_m": {"en": "Move cost (m/day)", "si": "ගෙනයාමේ පිරිවැය (දිනකට මී.)"},
    "notes": {"en": "Notes", "si": "සටහන්"},
    "step": {"en": "Step", "si": "පියවර"},
    "from_bin": {"en": "From", "si": "සිට"},
    "to_bin": {"en": "To", "si": "දක්වා"},
    "d_old_m": {"en": "Old distance (m)", "si": "පැරණි දුර (මී.)"},
    "d_new_m": {"en": "New distance (m)", "si": "නව දුර (මී.)"},
    "expected_picks": {"en": "Forecast picks/day", "si": "අපේක්ෂිත දෛනික තේරීම්"},
    "benefit_m_per_day": {"en": "Benefit (m/day)", "si": "ප්‍රතිලාභය (දිනකට මී.)"},
    "total_bins": {"en": "Locations", "si": "ස්ථාන"},
    "occupied": {"en": "Occupied", "si": "භාවිතයේ"},
    "empty": {"en": "Empty", "si": "හිස්"},
    "held": {"en": "On hold", "si": "රඳවා ඇත"},
    "blocked": {"en": "Blocked", "si": "අවහිරයි"},
    "avg_distance_m": {"en": "Avg. distance (m)", "si": "සාමාන්‍ය දුර (මී.)"},
    "Rank": {"en": "Rank", "si": "ශ්‍රේණිය"},
    "Moves": {"en": "Moves", "si": "ගෙනයාම්"},
    "Net Travel Saved (m/day)": {"en": "Travel saved (m/day)", "si": "ඉතිරි වූ දුර (දිනකට මී.)"},
    "Net Objective (m/day)": {"en": "Net benefit (m/day)", "si": "ශුද්ධ ප්‍රතිලාභය (දිනකට මී.)"},
    "Gap vs. Proposed Chain": {"en": "Gap vs. proposed plan", "si": "යෝජිත සැලසුමට වෙනස"},
    "Model": {"en": "Model", "si": "ආකෘතිය"},
    "MAE": {"en": "MAE", "si": "MAE"},
    "RMSE": {"en": "RMSE", "si": "RMSE"},
    "Top-800 Fast-Mover Recall": {"en": "Top-800 fast-mover recall", "si": "ඉහළ 800 වේගවත් භාණ්ඩ හඳුනාගැනීම"},
}

VALUES: dict[str, dict[str, dict[str, str]]] = {
    "status": {
        "occupied": {"en": "Occupied", "si": "භාවිතයේ"},
        "empty": {"en": "Empty", "si": "හිස්"},
        "held": {"en": "On hold", "si": "රඳවා ඇත"},
    },
    "action": {
        "APPROVE": {"en": "Approved", "si": "අනුමතයි"},
        "REJECT": {"en": "Rejected", "si": "ප්‍රතික්ෂේපයි"},
    },
    "temp_zone": {
        "ambient": {"en": "Ambient", "si": "සාමාන්‍ය"},
        "chilled": {"en": "Chilled", "si": "සිසිල්"},
        "frozen": {"en": "Frozen", "si": "ශීත කළ"},
    },
}
YES_NO_COLS = {"is_blocked", "is_perishable", "is_fast_mover", "is_demotion"}


def localize_df(df):
    """Copy of `df` with human-readable, translated headers and status/decision words.
    Display-only: the underlying data and column keys used by the app are untouched."""
    out = df.copy()
    code = lang()
    for col, mapping in VALUES.items():
        if col in out.columns:
            out[col] = out[col].map(lambda v, m=mapping: m.get(v, {}).get(code, v) if isinstance(v, str) else v)
    yes, no = ("ඔව්", "නැත") if code == "si" else ("Yes", "No")
    for col in YES_NO_COLS & set(out.columns):
        out[col] = out[col].map(lambda v: (yes if v else no) if v in (0, 1, True, False) else v)
    return out.rename(columns={c: COLS[c].get(code) or COLS[c]["en"] for c in out.columns if c in COLS})


def table(df) -> None:
    st.dataframe(localize_df(df), width="stretch", hide_index=True)


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg: #0E1117;
    --ink: #FAFAFA;
    --text: #D5D8E0;
    --muted: #A3A8B8;
    --faint: #6B7082;
    --accent: #FF4B4B;
    --good: #21C354;
    --warn: #FFBD45;
    --bad: #FF6C6C;
    --glass: rgba(255,255,255,0.045);
    --glass-strong: rgba(255,255,255,0.075);
    --glass-border: rgba(255,255,255,0.10);
    --glass-blur: blur(22px) saturate(160%);
    --glass-shadow: 0 12px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08);
    --line: rgba(255,255,255,0.07);
    --radius: 16px;
}

html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select {
    font-family: 'Inter', -apple-system, 'Segoe UI', 'Noto Sans Sinhala', sans-serif !important;
}

/* Dark field with faint coloured glows behind the glass */
.stApp {
    background:
        radial-gradient(900px 520px at 6% -8%, rgba(255,75,75,0.16), transparent 60%),
        radial-gradient(900px 600px at 100% 0%, rgba(76,120,255,0.12), transparent 60%),
        radial-gradient(900px 700px at 90% 100%, rgba(33,195,84,0.10), transparent 60%),
        radial-gradient(700px 500px at 0% 100%, rgba(255,189,69,0.06), transparent 60%),
        var(--bg);
    background-attachment: fixed;
}
.block-container { padding-top: 1.4rem; max-width: 1360px; }

/* Hide Streamlit chrome */
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stToolbarActions"],
.stDeployButton, [data-testid="stAppDeployButton"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* Typography */
h1, h2, h3, h4 { color: var(--ink); letter-spacing: -0.01em; }
h3 { font-size: 1.15rem !important; font-weight: 600 !important; }
p, li { color: var(--text); }

/* Shared glass surface */
.ss-header, .ss-kpi, .ss-list, .ss-audit, .ss-log, .ss-diff,
[data-testid="stExpander"] details, [data-testid="stMetric"] {
    background: var(--glass) !important;
    -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur);
    border: 1px solid var(--glass-border) !important;
    box-shadow: var(--glass-shadow);
    border-radius: var(--radius) !important;
}
/* Alerts keep Streamlit's dark green / amber / blue tints, just rounder and frosted */
[data-testid="stAlert"] { border-radius: 12px !important; -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur); }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(20,22,30,0.72);
    -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur);
    border-right: 1px solid var(--glass-border);
}
section[data-testid="stSidebar"] > div { background: transparent; }
section[data-testid="stSidebar"] label p { font-size: 0.82rem; font-weight: 600; color: var(--muted); }

/* Inputs */
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"] {
    background: var(--glass-strong) !important;
    border-radius: 12px !important;
    border-color: var(--glass-border) !important;
}
[data-baseweb="input"] input, [data-baseweb="base-input"] input { background: transparent !important; }

/* Buttons */
.stButton button, .stDownloadButton button {
    min-height: 2.7rem; border-radius: 12px; font-weight: 600;
    background: var(--glass-strong); color: var(--ink);
    -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur);
    border: 1px solid rgba(255,255,255,0.14);
    box-shadow: 0 4px 14px rgba(0,0,0,0.25), inset 0 1px 0 rgba(255,255,255,0.10);
    transition: transform .12s ease, box-shadow .12s ease, background .12s ease, border-color .12s ease;
}
.stButton button p, .stDownloadButton button p { font-size: 0.92rem; font-weight: 600; }
.stButton button:hover, .stDownloadButton button:hover {
    background: rgba(255,255,255,0.11); color: var(--ink); border-color: rgba(255,75,75,0.55);
    transform: translateY(-1px); box-shadow: 0 8px 22px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.14);
}
.stButton button:active { transform: translateY(0); }
.stButton button:disabled { opacity: 0.4; transform: none; }
.stButton button[kind="primary"] {
    background: linear-gradient(180deg, rgba(255,99,99,0.95) 0%, rgba(230,55,55,0.95) 100%);
    border: 1px solid rgba(255,255,255,0.18); color: #FFFFFF;
    box-shadow: 0 6px 20px rgba(255,75,75,0.30), inset 0 1px 0 rgba(255,255,255,0.30);
}
.stButton button[kind="primary"]:hover {
    background: linear-gradient(180deg, rgba(255,115,115,1) 0%, rgba(240,65,65,1) 100%);
    color: #FFFFFF; border-color: rgba(255,255,255,0.28);
    box-shadow: 0 10px 28px rgba(255,75,75,0.40), inset 0 1px 0 rgba(255,255,255,0.35);
}
.stButton button[kind="primary"] p { color: #FFFFFF; }
/* Approve = green glass, Reject = clear glass with red text */
.st-key-approve_btn button, .st-key-scn_approve_btn button, .st-key-reloc_approve_btn button {
    background: linear-gradient(180deg, rgba(45,210,100,0.92) 0%, rgba(25,165,70,0.95) 100%) !important;
    border: 1px solid rgba(255,255,255,0.18) !important; color: #FFFFFF !important;
    box-shadow: 0 6px 20px rgba(33,195,84,0.28), inset 0 1px 0 rgba(255,255,255,0.30) !important;
}
.st-key-approve_btn button p, .st-key-scn_approve_btn button p, .st-key-reloc_approve_btn button p { color: #FFFFFF; }
.st-key-reject_btn button, .st-key-scn_reject_btn button, .st-key-reloc_reject_btn button { border-color: rgba(255,108,108,0.35); }
.st-key-reject_btn button p, .st-key-scn_reject_btn button p, .st-key-reloc_reject_btn button p { color: var(--bad); }
.st-key-reject_btn button:hover, .st-key-scn_reject_btn button:hover, .st-key-reloc_reject_btn button:hover {
    background: rgba(255,75,75,0.12); border-color: rgba(255,108,108,0.7);
}

/* Tabs: frosted segmented control with red active underline */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.25rem; padding: 0.3rem; width: fit-content; max-width: 100%;
    background: var(--glass); border: 1px solid var(--glass-border); border-radius: 14px;
    -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur);
    box-shadow: var(--glass-shadow);
}
.stTabs [data-baseweb="tab"] { padding: 0.45rem 1rem; border-radius: 10px; background: transparent; height: auto; }
.stTabs [data-baseweb="tab"] p { font-size: 0.92rem; font-weight: 600; color: var(--muted); }
.stTabs [data-baseweb="tab"]:hover p { color: var(--ink); }
.stTabs [aria-selected="true"] {
    background: rgba(255,75,75,0.12);
    box-shadow: inset 0 0 0 1px rgba(255,75,75,0.35), inset 0 1px 0 rgba(255,255,255,0.08);
}
.stTabs [aria-selected="true"] p { color: var(--accent); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* Expanders, metrics, data */
[data-testid="stExpander"] details { overflow: hidden; }
[data-testid="stExpander"] summary p { font-weight: 600; font-size: 0.92rem; color: var(--text); }
[data-testid="stMetric"] { padding: 0.8rem 1.1rem; }
[data-testid="stMetricLabel"] p { font-size: 0.75rem; font-weight: 600; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }
[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 600; color: var(--ink); }
[data-testid="stDataFrame"], [data-testid="stVegaLiteChart"] { border-radius: 12px; overflow: hidden; }
hr { border-color: var(--line) !important; }

/* Header */
.ss-header { display: flex; align-items: center; justify-content: space-between;
             padding: 0.9rem 1.2rem; margin-bottom: 1.1rem; }
.ss-brand { display: flex; align-items: center; gap: 0.8rem; }
.ss-logo { width: 40px; height: 40px; border-radius: 12px; color: #fff;
           background: linear-gradient(145deg, #FF7A7A 0%, #E63737 100%);
           box-shadow: 0 6px 18px rgba(255,75,75,0.35), inset 0 1px 0 rgba(255,255,255,0.35);
           display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 1.35rem;
           line-height: 1; }
.ss-title { font-size: 1.4rem; font-weight: 700; color: var(--ink); line-height: 1.2; }
.ss-subtitle { font-size: 0.85rem; color: var(--muted); }
.ss-pill { display: inline-flex; align-items: center; gap: 0.45rem; padding: 0.4rem 0.9rem;
           border-radius: 999px; font-size: 0.82rem; font-weight: 600; border: 1px solid; }
.ss-pill-dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor;
               box-shadow: 0 0 8px currentColor; }
.ss-pill-ok { color: var(--good); background: rgba(33,195,84,0.12); border-color: rgba(33,195,84,0.30); }
.ss-pill-warn { color: var(--warn); background: rgba(255,189,69,0.12); border-color: rgba(255,189,69,0.30); }

/* KPI tiles (sub-line styled like Streamlit's green delta pill) */
.ss-kpi { padding: 1rem 1.2rem; margin-bottom: 0.9rem; }
.ss-kpi-label { font-size: 0.78rem; font-weight: 600; color: var(--muted); }
.ss-kpi-value { font-size: 2.1rem; font-weight: 600; color: var(--ink); line-height: 1.25; margin: 0.25rem 0 0.4rem; }
.ss-kpi-sub { font-size: 0.8rem; color: var(--muted); display: inline-flex; align-items: center; gap: 0.4rem;
              padding: 0.18rem 0.6rem; border-radius: 999px; background: rgba(255,255,255,0.06); }
.ss-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; flex: none; box-shadow: 0 0 8px currentColor; }

/* Section labels */
.ss-section { display: flex; align-items: center; gap: 0.55rem; margin: 0.6rem 0 0.5rem; }
.ss-step { font-size: 0.7rem; font-weight: 700; color: var(--accent); letter-spacing: .04em;
           background: rgba(255,75,75,0.12); border: 1px solid rgba(255,75,75,0.30);
           border-radius: 999px; padding: 0.14rem 0.55rem; }
.ss-section-label { font-size: 1rem; font-weight: 600; color: var(--ink); }
.ss-sub { font-size: 0.78rem; font-weight: 600; text-transform: uppercase; letter-spacing: .06em;
          color: var(--muted); margin: 0.8rem 0 0.4rem; }

/* Move list */
.ss-list { margin: 0.5rem 0 0.9rem; overflow: hidden; }
.ss-move { display: grid; grid-template-columns: 2.4rem minmax(0, 1.6fr) minmax(0, 1.5fr) minmax(0, 1fr);
           gap: 0.8rem; align-items: center; padding: 0.75rem 1.1rem; border-bottom: 1px solid var(--line); }
.ss-move:last-child { border-bottom: none; }
.ss-move:hover { background: rgba(255,255,255,0.03); }
.ss-idx { font-size: 0.8rem; font-weight: 600; color: var(--faint); font-variant-numeric: tabular-nums; }
.ss-name { font-size: 0.92rem; font-weight: 600; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ss-code { font-size: 0.76rem; color: var(--muted); font-variant-numeric: tabular-nums; }
.ss-route { display: flex; align-items: center; gap: 0.45rem; flex-wrap: wrap; }
.ss-arrow { color: var(--faint); font-weight: 600; }
.ss-bin { font-size: 0.8rem; font-weight: 600; padding: 0.16rem 0.55rem; border-radius: 8px; border: 1px solid;
          white-space: nowrap; font-variant-numeric: tabular-nums; }
.ss-dist { font-size: 0.85rem; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; }
.ss-dist-lbl { font-size: 0.68rem; font-weight: 500; color: var(--faint); text-transform: uppercase; letter-spacing: .05em; }
.ss-up { color: var(--good); }
.ss-down { color: var(--bad); }

/* Chips, audit rows, log */
.ss-chip { font-size: 0.72rem; font-weight: 600; padding: 0.14rem 0.55rem; border-radius: 999px; }
.ss-chip-ok { color: var(--good); background: rgba(33,195,84,0.14); }
.ss-chip-bad { color: var(--bad); background: rgba(255,75,75,0.14); }
.ss-chip-neutral { color: var(--muted); background: rgba(255,255,255,0.07); }

/* Before/after diff rows (DB proof panel, Inspect decision) */
.ss-diff { margin: 0.5rem 0 0.9rem; overflow: hidden; }
.ss-diff-row { display: grid; grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.5fr) minmax(0, 1.2fr) auto;
               gap: 0.8rem; align-items: center; padding: 0.7rem 1.1rem; border-bottom: 1px solid var(--line); }
.ss-diff-row:last-child { border-bottom: none; }
.ss-diff-row:hover { background: rgba(255,255,255,0.03); }
.ss-diff-change { display: flex; align-items: center; gap: 0.4rem; font-size: 0.85rem; min-width: 0; }
.ss-diff-before { color: var(--faint); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ss-diff-after { color: var(--ink); font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ss-diff-arrow { color: var(--faint); font-weight: 600; flex: none; }
.ss-diff-head { display: grid; grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.5fr) minmax(0, 1.2fr) auto;
                gap: 0.8rem; padding: 0.5rem 1.1rem; font-size: 0.68rem; font-weight: 700;
                text-transform: uppercase; letter-spacing: .05em; color: var(--faint); border-bottom: 1px solid var(--line); }
.ss-audit { margin-bottom: 0.8rem; overflow: hidden; }
.ss-arow { display: grid; grid-template-columns: 3rem 6rem 8rem 1fr auto; gap: 0.8rem; align-items: center;
           padding: 0.6rem 1.1rem; border-bottom: 1px solid var(--line); font-size: 0.86rem; }
.ss-arow:last-child { border-bottom: none; }
.ss-aid { color: var(--muted); font-weight: 600; font-variant-numeric: tabular-nums; }
.ss-aname { color: var(--text); }
.ss-atime { color: var(--faint); font-size: 0.8rem; font-variant-numeric: tabular-nums; }
.ss-log { overflow: hidden; }
.ss-log-row { padding: 0.55rem 1.1rem; border-bottom: 1px solid var(--line); font-size: 0.86rem; color: var(--text); }
.ss-log-row:last-child { border-bottom: none; }
</style>
"""


def inject_css() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def section(label: str, step: int | None = None) -> None:
    badge = f'<span class="ss-step">{t("step_lbl")} {step}</span>' if step else ""
    st.markdown(
        f'<div class="ss-section">{badge}<span class="ss-section-label">{html.escape(label)}</span></div>',
        unsafe_allow_html=True,
    )


def subhead(label: str) -> None:
    st.markdown(f'<div class="ss-sub">{html.escape(label)}</div>', unsafe_allow_html=True)
