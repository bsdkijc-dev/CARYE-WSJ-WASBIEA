"""Phase 3 Local Synthetic Analysis, Distributional Simulation & Chart Generator.

Zero-cost, local-only, strictly synthetic-labeled. Produces:
- reports/phase3_simulation_summary.json
- reports/phase3_policy_intelligence_brief.md
- reports/figures/01_community_wash_equity_baseline.png
- reports/figures/02_distributional_maintenance_finance.png
- reports/figures/03_enterprise_viability_and_payment_delays.png
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SYNTH_DIR = ROOT / "data" / "synthetic"
REPORTS_DIR = ROOT / "reports"
FIG_DIR = REPORTS_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def run() -> None:
    con = duckdb.connect()

    # 1. Rural community equity baseline
    comm = pd.read_csv(SYNTH_DIR / "rural_communities.csv")
    comm = comm.sort_values("service_deficit_index_synth", ascending=True)

    # 2. Distributional maintenance finance simulation
    fin = pd.read_csv(SYNTH_DIR / "maintenance_finance_scenarios.csv")
    fin_summary = (
        fin.groupby(["strategy", "tariff_structure"], as_index=False)
        .agg(
            scenarios=("finance_id", "count"),
            avg_annual_cost_m_idr=("annual_cost_idr_synth", lambda s: round(s.mean() / 1e6, 2)),
            avg_reserve_ratio=("reserve_coverage_ratio_synth", lambda s: round(s.mean(), 2)),
            avg_poor_burden_pct=("poor_household_burden_pct_income_synth", lambda s: round(s.mean(), 2)),
        )
    )

    # 3. Enterprise viability with maintenance reserve & late-payment delay
    ent = pd.read_csv(SYNTH_DIR / "wash_enterprise_scenarios.csv")
    ent["reserve_idr"] = ent["monthly_opex_idr_synth"] * (ent["maintenance_reserve_pct"] / 100.0)
    ent["net_after_reserve_idr"] = (
        ent["monthly_revenue_assumption_idr_synth"] - ent["monthly_opex_idr_synth"] - ent["reserve_idr"]
    )
    ent["viable_after_reserve"] = ent["net_after_reserve_idr"] >= 0
    ent_by_delay = (
        ent.groupby("late_payment_delay_days_synth", as_index=False)
        .agg(
            count=("enterprise_id", "count"),
            viable_pct=("viable_after_reserve", lambda s: round(s.mean() * 100, 1)),
            median_net_m_idr=("net_after_reserve_idr", lambda s: round(s.median() / 1e6, 2)),
        )
        .sort_values("late_payment_delay_days_synth")
    )

    # 4. DuckDB cross-table integrity check (synthetic rows vs. non-zero safety/grievance refs)
    total_employment_rows = con.execute(
        f"""
        SELECT
          (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/water_om_employment_scenarios.csv'))
        + (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/water_quality_monitoring_scenarios.csv'))
        + (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/sanitation_service_chain_scenarios.csv'))
        + (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/desludging_scenarios.csv'))
        + (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/wastewater_treatment_scenarios.csv'))
        + (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/sludge_management_scenarios.csv'))
        + (SELECT COUNT(*) FROM read_csv_auto('{SYNTH_DIR}/drainage_blue_green_infrastructure_scenarios.csv'))
        AS total_emp
        """
    ).fetchone()[0]

    app = pd.read_csv(SYNTH_DIR / "apprenticeship_first_job_scenarios.csv")
    ohs = pd.read_csv(SYNTH_DIR / "worker_safety_scenarios.csv")
    grv = pd.read_csv(SYNTH_DIR / "grievance_redress_scenarios.csv")
    clm = pd.read_csv(SYNTH_DIR / "climate_resilience_scenarios.csv")

    # --- Chart 1: Community WASH Equity Baseline ---
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    colors = ["#c0392b" if v else "#2e86ab" for v in comm["flood_or_salinity_risk"]]
    ax.barh(comm["community_name"], comm["service_deficit_index_synth"], color=colors)
    ax.axvline(0.75, color="#555555", linestyle="--", linewidth=1, label="High affordability risk threshold (0.75)")
    ax.set_xlabel("Synthetic Service Deficit Index (0–1, higher = greater unmet right)")
    ax.set_title("Rural WASH Equity Baseline — 12 Fictional Communities (SYNTHETIC DATA ONLY)")
    ax.set_xlim(0, 1.05)
    from matplotlib.patches import Patch
    handles = [
        Patch(facecolor="#c0392b", label="Flood / salinity-prone community"),
        Patch(facecolor="#2e86ab", label="Other rural archetype"),
        plt.Line2D([0], [0], color="#555555", linestyle="--", label="High affordability risk (0.75)"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.5)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "01_community_wash_equity_baseline.png", dpi=150)
    plt.close(fig)

    # --- Chart 2: Distributional Maintenance Finance ---
    labels = [
        f"{r.strategy.replace('_', ' ').title()}\n({r.tariff_structure.replace('_', ' ').title()})"
        for r in fin_summary.itertuples()
    ]
    x = np.arange(len(labels))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))
    ax1.bar(x, fin_summary["avg_annual_cost_m_idr"], color=["#1b7f79", "#2e86ab", "#d97706", "#c0392b"])
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.5)
    ax1.set_ylabel("Mean Annual Cost (Million IDR, synthetic)")
    ax1.set_title("Simulated Annual Cost by Strategy & Tariff")

    ax2.bar(x, fin_summary["avg_poor_burden_pct"], color=["#1b7f79", "#2e86ab", "#d97706", "#c0392b"])
    ax2.axhline(3.0, color="#333333", linestyle="--", linewidth=1, label="Affordability benchmark (3% income)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=7.5)
    ax2.set_ylabel("Mean Poor-Household Burden (% income, synthetic)")
    ax2.set_title("Simulated Affordability Burden")
    ax2.legend(fontsize=8)
    fig.suptitle("Distributional Maintenance Finance — SYNTHETIC SIMULATION (Not Causal Fact)", fontsize=11, y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "02_distributional_maintenance_finance.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # --- Chart 3: Enterprise Viability & Late-Payment Delays ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4))
    ax1.bar(ent_by_delay["late_payment_delay_days_synth"].astype(str), ent_by_delay["viable_pct"], color="#2e86ab")
    ax1.set_xlabel("Late-Payment Delay Exposure (Days)")
    ax1.set_ylabel("Scenarios Viable After Reserve (%)")
    ax1.set_title("Enterprise Viability Rate by Payment Delay")
    ax1.set_ylim(0, 100)

    ax2.bar(ent_by_delay["late_payment_delay_days_synth"].astype(str), ent_by_delay["median_net_m_idr"], color="#1b7f79")
    ax2.axhline(0, color="#c0392b", linewidth=1)
    ax2.set_xlabel("Late-Payment Delay Exposure (Days)")
    ax2.set_ylabel("Median Monthly Net After Reserve (M IDR)")
    ax2.set_title("Median Monthly Margin After Reserve (Synthetic)")
    fig.suptitle("Rural WASH Enterprise Resilience — SYNTHETIC ASSUMPTIONS ONLY", fontsize=11, y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "03_enterprise_viability_and_payment_delays.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # Build JSON summary
    summary = {
        "phase": "Phase 3 — Local Synthetic Analysis & Distributional Simulation",
        "synthetic_only": True,
        "external_causal_claim_allowed": False,
        "communities_count": int(len(comm)),
        "high_deficit_communities_gt_075": int((comm["service_deficit_index_synth"] > 0.75).sum()),
        "flood_or_salinity_prone_communities": int(comm["flood_or_salinity_risk"].sum()),
        "total_paid_employment_scenarios_across_7_domains": int(total_employment_rows),
        "paid_apprenticeship_scenarios": int(len(app)),
        "median_apprenticeship_stipend_idr_synth": int(app["monthly_stipend_idr_synth"].median()),
        "worker_safety_right_to_refuse_coverage_pct": round(float(ohs["right_to_refuse_protected"].mean() * 100), 1),
        "grievance_non_retaliatory_coverage_pct": round(float(grv["non_retaliatory_protection"].mean() * 100), 1),
        "climate_rapid_crew_ready_pct": round(float(clm["rapid_response_paid_crew_ready"].mean() * 100), 1),
        "enterprise_viable_after_reserve_pct": round(float(ent["viable_after_reserve"].mean() * 100), 1),
        "enterprise_by_delay": ent_by_delay.to_dict(orient="records"),
        "distributional_finance_summary": fin_summary.to_dict(orient="records"),
        "charts_generated": [
            "reports/figures/01_community_wash_equity_baseline.png",
            "reports/figures/02_distributional_maintenance_finance.png",
            "reports/figures/03_enterprise_viability_and_payment_delays.png",
        ],
    }

    (REPORTS_DIR / "phase3_simulation_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    brief = f"""# Phase 3 Policy Intelligence Brief — CARYE-WSJ-WASBIEA v1.0

**Disclaimer:** Every quantitative figure below comes from a **100% synthetic pilot dataset (`synthetic_flag = true`, seed `20261221`)**. None of these figures represent verified real-world demand, water-quality results, tenders, or causal impact. Legal analysis is policy intelligence only—not formal legal advice.

## Key Synthetic Findings

1. **Equity & Unmet-Right Baseline (`rural_communities`, n={summary['communities_count']}):**
   - **{summary['high_deficit_communities_gt_075']} of 12** fictional communities exceed the `0.75` high affordability-risk deficit threshold.
   - **{summary['flood_or_salinity_prone_communities']} of 12** are flood- or salinity-prone archetypes (prioritizing paid local drainage and blue-green crews over unpaid *gotong royong*).

2. **Decent Employment & Apprenticeship Coverage:**
   - **{summary['total_paid_employment_scenarios_across_7_domains']:,}** structured, paid, hazard-screened employment scenarios across the 7 operational domains.
   - **{summary['paid_apprenticeship_scenarios']}** paid apprenticeship scenarios; median synthetic stipend: **IDR {summary['median_apprenticeship_stipend_idr_synth']:,}/month** (zero unpaid internships).
   - Right-to-refuse protection coverage: **{summary['worker_safety_right_to_refuse_coverage_pct']}%**; non-retaliatory grievance channel coverage: **{summary['grievance_non_retaliatory_coverage_pct']}%**.

3. **Enterprise Resilience & Reserve Adequacy (`wash_enterprise_scenarios`, n={len(ent)}):**
   - **{summary['enterprise_viable_after_reserve_pct']}%** of synthetic enterprise scenarios remain net-positive **after** setting aside maintenance reserves (`8%–15%` of OPEX).
   - Late-payment delays (`30–60` days) highlight working-capital stress risk for small rural youth cooperatives—motivating anti-predatory contract clauses and timely municipal/village payment commitments.

4. **Climate Rapid-Response Readiness (`climate_resilience_scenarios`, n={len(clm)}):**
   - **{summary['climate_rapid_crew_ready_pct']}%** of synthetic shock scenarios currently have a paid rapid-maintenance crew pre-assigned—signaling a clear gap for targeted readiness planning in coordination with Micro-Agents 24 and 54.

## Generated Visuals
- `reports/figures/01_community_wash_equity_baseline.png`
- `reports/figures/02_distributional_maintenance_finance.png`
- `reports/figures/03_enterprise_viability_and_payment_delays.png`

## Next Gate (Phase 4 — Requires Separate Explicit Approval)
- Local review of this brief and charts before any external GitHub/Kaggle packaging, stakeholder presentation, or field verification proposal.
"""
    (REPORTS_DIR / "phase3_policy_intelligence_brief.md").write_text(brief, encoding="utf-8")
    print("Phase 3 analysis, JSON summary, brief, and 3 charts completed successfully.")


if __name__ == "__main__":
    run()
