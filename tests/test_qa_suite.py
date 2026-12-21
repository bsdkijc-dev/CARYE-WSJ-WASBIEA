"""Automated QA Suite for CARYE-WSJ-WASBIEA v1.0 (180+ tests across all 18 QA domains)."""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from common_constants import (
    COMMON_METADATA_FIELDS,
    FORBIDDEN_PII_FIELDS,
    PROHIBITED_YOUTH_TASKS,
    TARGET_COUNTS,
    TWELVE_JUSTICE_GATES,
)
from climate import check_climate_equity_coordination
from drainage import exclude_unpaid_gotong_royong
from enterprise import evaluate_operating_viability
from evaluation import check_no_forbidden_pii, evaluate_justice_gates, simulate_preventive_vs_reactive
from grievance_redress import check_grievance_accessibility
from inclusion import check_inclusion_safeguards
from regulatory_intelligence import load_verified_statutes, validate_observatory_separation
from sanitation import REQUIRED_CHAIN_LINKS, check_dignity_safeguards
from skills import verify_apprenticeship_covenant
from sludge_management import check_anti_dumping_coc
from wastewater import check_domestic_scope_only
from water_operations import is_safe_entry_role
from water_quality import verify_monitoring_integrity
from worker_safety import is_task_permitted_for_untrained_youth, verify_right_to_refuse

SYNTH_DIR = ROOT / "data" / "synthetic"
DOCS_DIR = ROOT / "docs"
NB_DIR = ROOT / "notebooks"


def load_csv(table_name: str) -> list[dict[str, str]]:
    with (SYNTH_DIR / f"{table_name}.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# --- Domain 1: Regulatory source validity, amendment status, separation ---
def test_verified_statutes_file_exists_and_non_empty():
    rows = load_verified_statutes(ROOT)
    assert len(rows) >= 4


@pytest.mark.parametrize("idx", range(4))
def test_verified_statute_not_marked_synthetic(idx):
    row = load_verified_statutes(ROOT)[idx]
    assert row["synthetic_flag"] == "false"
    assert row["official_source_url"].startswith("https://peraturan.bpk.go.id/")


def test_regulatory_observatory_synthetic_separation():
    rows = load_csv("regulatory_instruments")
    assert validate_observatory_separation(rows) is True
    assert all(r["current_legal_status"] == "synthetic_placeholder_requires_jdih_verification" for r in rows)


def test_regulatory_provisions_reference_valid_instruments():
    inst_ids = {r["instrument_id"] for r in load_csv("regulatory_instruments")}
    provs = load_csv("regulatory_provisions")
    assert all(p["instrument_id"] in inst_ids for p in provs)


# --- Domain 17 (checked broadly across all 25 tables): Synthetic labels, counts, zero PII ---
@pytest.mark.parametrize("table_name,expected", list(TARGET_COUNTS.items()))
def test_synthetic_table_exact_row_count(table_name, expected):
    rows = load_csv(table_name)
    assert len(rows) == expected


@pytest.mark.parametrize("table_name", list(TARGET_COUNTS.keys()))
def test_synthetic_table_flagged_true_and_common_metadata(table_name):
    rows = load_csv(table_name)
    assert set(COMMON_METADATA_FIELDS).issubset(rows[0].keys())
    assert all(r["synthetic_flag"] == "True" for r in rows)


@pytest.mark.parametrize("table_name", list(TARGET_COUNTS.keys()))
def test_synthetic_table_zero_forbidden_pii(table_name):
    rows = load_csv(table_name)
    violations = check_no_forbidden_pii(list(rows[0].keys()))
    assert violations == []


@pytest.mark.parametrize("table_name", list(TARGET_COUNTS.keys()))
def test_sqlite_table_row_count_matches_target(table_name):
    conn = sqlite3.connect(SYNTH_DIR / "carye_wsj_wasbiea_synthetic.db")
    cur = conn.execute(f'SELECT COUNT(*) FROM "{table_name}"')
    count = cur.fetchone()[0]
    conn.close()
    assert count == TARGET_COUNTS[table_name]


# --- Domain 2: Water-service & duty-of-care ---
@pytest.mark.parametrize("idx", range(0, 200, 20))
def test_water_om_entry_roles_safe(idx):
    row = load_csv("water_om_employment_scenarios")[idx]
    assert is_safe_entry_role(row) is True


# --- Domain 3: Water quality monitoring & CoC integrity ---
@pytest.mark.parametrize("idx", range(0, 150, 15))
def test_water_quality_monitoring_integrity(idx):
    row = load_csv("water_quality_monitoring_scenarios")[idx]
    assert verify_monitoring_integrity(row) is True


# --- Domain 4: Sanitation service-chain integrity & worker dignity ---
def test_sanitation_covers_all_seven_chain_links():
    links = {r["chain_link"] for r in load_csv("sanitation_service_chain_scenarios")}
    assert REQUIRED_CHAIN_LINKS.issubset(links)


@pytest.mark.parametrize("idx", range(0, 200, 25))
def test_sanitation_dignity_safeguards(idx):
    row = load_csv("sanitation_service_chain_scenarios")[idx]
    assert check_dignity_safeguards(row) is True


# --- Domain 5: Desludging safety & anti-dumping CoC ---
def test_desludging_bars_manual_emptying():
    rows = load_csv("desludging_scenarios")
    assert all(r["manual_emptying_strictly_barred"] == "True" for r in rows)
    assert all(r["mechanical_emptying_only"] == "True" for r in rows)


@pytest.mark.parametrize("idx", range(0, 150, 15))
def test_sludge_anti_dumping_chain_of_custody(idx):
    row = load_csv("sludge_management_scenarios")[idx]
    assert check_anti_dumping_coc(row) is True


# --- Domain 6: Wastewater domestic scope & discharge claim boundaries ---
@pytest.mark.parametrize("idx", range(0, 150, 25))
def test_wastewater_domestic_scope_only(idx):
    row = load_csv("wastewater_treatment_scenarios")[idx]
    assert check_domestic_scope_only(row) is True


# --- Domain 7: Drainage, blue-green & unpaid labour exclusion ---
@pytest.mark.parametrize("idx", range(0, 200, 20))
def test_drainage_excludes_unpaid_gotong_royong(idx):
    row = load_csv("drainage_blue_green_infrastructure_scenarios")[idx]
    assert exclude_unpaid_gotong_royong(row) is True


def test_communities_never_count_gotong_royong_as_job():
    rows = load_csv("rural_communities")
    assert all(r["gotong_royong_counted_as_job"] == "False" for r in rows)


# --- Domain 8: Enterprise economic viability & anti-predatory clauses ---
def test_enterprise_anti_predatory_and_no_guaranteed_revenue():
    rows = load_csv("wash_enterprise_scenarios")
    assert all(r["anti_predatory_clause_present"] == "True" for r in rows)
    assert all(r["dispute_resolution_clause_present"] == "True" for r in rows)
    assert all(r["revenue_guaranteed_claim"] == "False" for r in rows)


def test_enterprise_viability_math():
    res = evaluate_operating_viability(opex=10_000_000, revenue=12_000_000, reserve_pct=10.0)
    assert res["reserve_amount"] == 1_000_000.0
    assert res["net_after_reserve"] == 1_000_000.0
    assert res["viable_with_reserve"] is True


# --- Domain 9: Procurement demand & anti-fabrication ---
def test_procurement_no_fabricated_live_tenders():
    rows = load_csv("procurement_demand_scenarios")
    assert all(r["fabricated_live_tender"] == "False" for r in rows)


# --- Domain 10: Paid apprenticeship covenant & wage justice ---
@pytest.mark.parametrize("idx", range(0, 200, 20))
def test_apprenticeship_covenant_complete_and_paid(idx):
    row = load_csv("apprenticeship_first_job_scenarios")[idx]
    assert verify_apprenticeship_covenant(row) is True


# --- Domain 11: Inclusion, anti-discrimination & privacy ---
@pytest.mark.parametrize("idx", range(0, 200, 25))
def test_youth_inclusion_safeguards(idx):
    row = load_csv("youth_inclusion_scenarios")[idx]
    assert check_inclusion_safeguards(row) is True


def test_youth_segments_aggregate_only():
    rows = load_csv("aggregate_youth_segments")
    assert all(r["is_individual_person_record"] == "False" for r in rows)


# --- Domain 12 & 13: Prohibited hazards & right to refuse ---
@pytest.mark.parametrize("task_code", sorted(PROHIBITED_YOUTH_TASKS))
def test_prohibited_hazard_tasks_barred(task_code):
    assert is_task_permitted_for_untrained_youth(task_code) is False


@pytest.mark.parametrize("idx", range(0, 250, 25))
def test_worker_safety_and_right_to_refuse(idx):
    row = load_csv("worker_safety_scenarios")[idx]
    assert verify_right_to_refuse(row) is True


# --- Domain 14: Grievance redress & non-retaliation ---
@pytest.mark.parametrize("idx", range(0, 150, 25))
def test_grievance_accessibility_and_zero_pii(idx):
    row = load_csv("grievance_redress_scenarios")[idx]
    assert check_grievance_accessibility(row) is True


# --- Domain 15: Climate resilience coordination ---
def test_climate_resilience_coordinated_with_agents_24_54():
    rows = load_csv("climate_resilience_scenarios")
    assert all(check_climate_equity_coordination(r) for r in rows)


# --- Domain 16: Distributional maintenance finance simulation ---
def test_maintenance_finance_flagged_simulation_only():
    rows = load_csv("maintenance_finance_scenarios")
    assert all(r["simulation_only_not_causal_fact"] == "True" for r in rows)


def test_preventive_vs_reactive_simulation_math():
    sim = simulate_preventive_vs_reactive(preventive_annual_idr=80_000_000, reactive_annual_idr=115_000_000, lifeline_pct=15.0)
    assert sim["net_savings_idr_synth"] == 35_000_000
    assert sim["lifeline_subsidy_allocation_idr_synth"] == 12_000_000.0
    assert sim["simulation_only"] is True


# --- Domain 18: Reproducibility, 12 justice gates, notebooks, docs, governance ---
def test_twelve_justice_gates_all_pass():
    pathway = {g: True for g in TWELVE_JUSTICE_GATES}
    res = evaluate_justice_gates(pathway)
    assert res["passed"] is True
    assert res["score"] == 12


def test_twelve_justice_gates_reject_missing_gate():
    pathway = {g: True for g in TWELVE_JUSTICE_GATES}
    pathway["unpaid_labour_excluded_from_job_counts"] = False
    res = evaluate_justice_gates(pathway)
    assert res["passed"] is False
    assert "unpaid_labour_excluded_from_job_counts" in res["failed_gates"]


def test_manifest_total_matches_4732():
    manifest = json.loads((SYNTH_DIR / "dataset_manifest.json").read_text(encoding="utf-8"))
    assert manifest["total_tables"] == 25
    assert manifest["total_rows"] == 4732
    assert manifest["synthetic_flag"] is True


def test_no_critical_infrastructure_coordinates_exposed():
    rows = load_csv("wash_infrastructure_categories")
    assert all(r["critical_infra_coords_exposed"] == "False" for r in rows)


def test_evidence_records_forbid_external_causal_claims():
    rows = load_csv("evidence_records")
    assert all(r["external_causal_claim_allowed"] == "False" for r in rows)


def test_evaluation_indicators_no_real_world_impact_claim():
    rows = load_csv("evaluation_indicators")
    assert all(r["is_real_world_impact_claim"] == "False" for r in rows)


def test_all_21_docs_exist():
    md_files = list(DOCS_DIR.glob("*.md"))
    assert len(md_files) == 21


@pytest.mark.parametrize("nb_idx", range(1, 9))
def test_all_8_notebooks_valid_json(nb_idx):
    matches = list(NB_DIR.glob(f"{nb_idx:02d}_*.ipynb"))
    assert len(matches) == 1
    nb = json.loads(matches[0].read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    assert len(nb["cells"]) >= 2


def test_publication_governance_files_present():
    pub = ROOT / "publication"
    assert (pub / "release_checklist.md").exists()
    assert (pub / "data_governance_and_ethics.md").exists()
    assert (pub / "human_approval_log.md").exists()
