"""100% Synthetic Pilot Dataset Generator for CARYE-WSJ-WASBIEA v1.0.

Generates all 25 logical tables (4,782 synthetic rows) with strict provenance,
synthetic_flag=true, IDR currency assumptions, safety/right-to-refuse triggers,
privacy-by-design (zero PII), and unpaid-labour exclusion tags.
"""

from __future__ import annotations

import csv
import json
import random
import sqlite3
from pathlib import Path
from typing import Any

from common_constants import (
    COMMON_METADATA_FIELDS,
    CREATION_DATE,
    CURRENCY,
    EMPLOYMENT_SCENARIO_FIELDS,
    REFERENCE_PERIOD,
    TARGET_COUNTS,
)

SEED = 20261221
ROOT = Path(__file__).resolve().parent.parent
SYNTH_DIR = ROOT / "data" / "synthetic"
SCHEMA_DIR = ROOT / "data" / "schemas"

PROVINCES = [
    "Central Java (synthetic)", "East Java (synthetic)",
    "West Nusa Tenggara (synthetic)", "East Nusa Tenggara (synthetic)",
    "South Sulawesi (synthetic)", "Central Kalimantan (synthetic)",
    "Lampung (synthetic)", "West Sumatra (synthetic)",
]

JUSTICE_DIMS = [
    "substantive_justice", "labour_wage_justice",
    "environmental_climate_justice", "procedural_justice",
    "distributive_anti_discrimination", "non_exploitation_right_to_refuse",
]

HUMAN_RIGHTS_NEXUS = [
    "right_to_safe_drinking_water", "right_to_sanitation",
    "right_to_healthy_environment", "right_to_decent_work",
    "right_to_non_discrimination", "right_to_effective_remedy",
]

VULNERABLE_GROUPS = [
    "young_women", "landless_youth", "remote_adat_youth",
    "youth_with_disabilities", "limited_formal_schooling_youth",
    "flood_prone_low_income_households",
]

REMEDY_TYPES = [
    "village_grievance_desk", "district_ombudsman_interface",
    "labour_inspection_referral", "legal_aid_paralegal_referral",
    "environmental_complaint_channel", "cooperative_dispute_panel",
]

SERVICE_CATS = [
    "community_water_om", "water_repair_preventive", "water_quality_monitoring",
    "sanitation_service_chain", "scheduled_desludging", "domestic_wastewater_om",
    "sludge_residual_management", "drainage_flood_resilience",
    "blue_green_infrastructure", "rural_wash_cooperative",
    "paid_apprenticeship", "transparent_procurement",
]


def _meta(
    rng: random.Random,
    table: str,
    idx: int,
    service_cat: str,
    occ_cat: str,
    employment_type: str = "paid_lawful_employment",
) -> dict[str, Any]:
    prefix = "".join(p[0].upper() for p in table.split("_")[:3])
    rec_id = f"SYN-{prefix}-{idx:04d}"
    return {
        "record_id": rec_id,
        "source_id": f"SRC-SYN-{prefix}-2026",
        "source_type": "synthetic_experimental_data",
        "source_url": None,
        "source_title": f"Synthetic Pilot Scenario — {table} ({REFERENCE_PERIOD})",
        "source_date": CREATION_DATE,
        "verification_date": CREATION_DATE,
        "legal_status": "synthetic_non_binding",
        "synthetic_flag": True,
        "confidence_level": rng.choice(["assumption_low", "assumption_moderate"]),
        "geographic_scope": rng.choice(PROVINCES),
        "service_category": service_cat,
        "occupation_category": occ_cat,
        "employment_type": employment_type,
        "justice_dimension": rng.choice(JUSTICE_DIMS),
        "human_rights_nexus": rng.choice(HUMAN_RIGHTS_NEXUS),
        "vulnerable_group_focus": rng.choice(VULNERABLE_GROUPS),
        "remedy_pathway_type": rng.choice(REMEDY_TYPES),
        "data_quality_status": "synthetic_validated_schema",
        "privacy_classification": "public_synthetic_zero_pii",
        "approval_status": "phase2_synthetic_only_not_for_external_use",
        "created_at": CREATION_DATE,
        "updated_at": CREATION_DATE,
    }


def _emp_fields(
    rng: random.Random,
    occ_id: str,
    occ_title: str,
    task: str,
    wage_min: int = 2_400_000,
    wage_max: int = 4_200_000,
) -> dict[str, Any]:
    wage = rng.randrange(wage_min, wage_max + 1, 100_000)
    op_cost = rng.randrange(300_000, 1_500_000, 50_000)
    return {
        "occupation_id": occ_id,
        "occupation_title": occ_title,
        "service_demand_basis": "synthetic_public_service_deficit_model",
        "task_description": task,
        "skill_requirements": "foundational_wash_safety_and_routine_checklist",
        "qualification_requirements": "entry_level_certified_or_supervised_trainee",
        "supervision_requirements": "licensed_technician_or_qualified_supervisor_present",
        "estimated_workload": f"{rng.choice([20, 30, 35, 40])} hours/week",
        "employment_duration": rng.choice(["6_months_renewable", "12_months_contract", "ongoing_coop_member"]),
        "payment_model": rng.choice(["monthly_living_wage_contract", "fixed_service_retainer", "cooperative_scheduled_fee"]),
        "wage_assumption": f"{wage} {CURRENCY}/month (synthetic assumption, {REFERENCE_PERIOD})",
        "payment_protection_terms": "written_contract_on_time_monthly_pay_no_wage_deduction_penalty",
        "operating_cost_assumption": f"{op_cost} {CURRENCY}/month (synthetic assumption, {REFERENCE_PERIOD})",
        "worker_safety_requirements": "ppe_issued_hygiene_kit_permit_to_work_no_confined_space",
        "right_to_refuse_trigger": "refuse_without_penalty_if_toxic_gas_confined_space_electrical_or_missing_ppe",
        "equipment_requirements": "standard_insulated_hand_tools_ppe_water_test_logbook",
        "grievance_channel_ref": f"GRV-SYN-{rng.randint(1, 150):04d}",
        "employer_or_customer_category": rng.choice([
            "village_owned_enterprise_bumdes", "rural_wash_cooperative",
            "district_public_water_utility_pdam_interface", "village_government_service_contract",
        ]),
        "demand_verification_status": "synthetic_unverified_requires_field_approval",
    }


def build_all_tables() -> dict[str, list[dict[str, Any]]]:
    rng = random.Random(SEED)
    tables: dict[str, list[dict[str, Any]]] = {}

    # 1. rural_communities (12)
    comm_profiles = [
        ("Desa Sumber Harapan", "highland_spring", True, False, 0.72),
        ("Desa Pesisir Lestari", "coastal_salinity_prone", True, True, 0.85),
        ("Desa Lembah Hijau", "riverine_flood_prone", True, False, 0.68),
        ("Desa Adat Bukit Damai", "remote_adat_upland", True, False, 0.91),
        ("Desa Rawa Makmur", "peatland_swamp_interface", True, True, 0.79),
        ("Desa Kering Sejahtera", "semi_arid_drought_prone", True, False, 0.88),
        ("Desa Muara Bersih", "downstream_estuary", True, True, 0.82),
        ("Desa Tani Mandiri", "peri_rural_market_hub", False, False, 0.54),
        ("Desa Karang Jaya", "island_small_community", True, True, 0.93),
        ("Desa Tirta Mulya", "irrigated_valley", False, False, 0.61),
        ("Desa Wana Lestari", "forest_edge_watershed", True, False, 0.76),
        ("Desa Sinar Pagi", "resettlement_low_income", True, True, 0.84),
    ]
    tables["rural_communities"] = [
        {
            **_meta(rng, "rural_communities", i, "community_water_om", "community_baseline"),
            "community_id": f"COM-SYN-{i:03d}",
            "community_name": name,
            "archetype": arch,
            "is_remote_or_vulnerable": vuln,
            "flood_or_salinity_risk": flood,
            "service_deficit_index_synth": deficit,
            "estimated_households_synth": rng.randint(180, 950),
            "affordability_risk_band": "high" if deficit > 0.75 else "moderate",
            "downstream_pollution_risk": rng.choice(["high", "moderate", "low"]),
            "gotong_royong_counted_as_job": False,
        }
        for i, (name, arch, vuln, flood, deficit) in enumerate(comm_profiles, start=1)
    ]

    # 2. aggregate_youth_segments (500)
    tables["aggregate_youth_segments"] = [
        {
            **_meta(rng, "aggregate_youth_segments", i, rng.choice(SERVICE_CATS), "youth_labour_segment"),
            "segment_id": f"YSEG-SYN-{i:04d}",
            "community_id": f"COM-SYN-{rng.randint(1, 12):03d}",
            "age_band": rng.choice(["18-20", "21-24", "25-29"]),
            "gender_group_agg": rng.choice(["young_women", "young_men", "undisclosed_agg"]),
            "barrier_profile": rng.choice(VULNERABLE_GROUPS),
            "education_band": rng.choice(["junior_secondary", "senior_secondary", "vocational_smk", "non_formal"]),
            "aggregate_headcount_synth": rng.randint(5, 35),
            "is_individual_person_record": False,
            "accessibility_accommodation_needed": rng.choice([True, False]),
        }
        for i in range(1, TARGET_COUNTS["aggregate_youth_segments"] + 1)
    ]

    # 3. wash_infrastructure_categories (100)
    infra_types = [
        "gravity_fed_water_system", "community_storage_tank", "slow_sand_filter",
        "distribution_pipeline_branch", "public_standpipe", "pumping_station_small",
        "communal_septic_tank", "domestic_wastewater_ipal_komunal", "septage_transfer_station",
        "sludge_drying_bed_iplt", "open_drainage_channel", "bioswale_rain_garden",
        "retention_pond", "constructed_wetland", "permeable_paving_zone",
    ]
    tables["wash_infrastructure_categories"] = [
        {
            **_meta(rng, "wash_infrastructure_categories", i, rng.choice(SERVICE_CATS), "asset_category"),
            "infra_cat_id": f"INF-SYN-{i:03d}",
            "asset_type": rng.choice(infra_types),
            "equity_priority_tier": rng.choice(["tier_1_underserved", "tier_2_reliability", "tier_3_upgrade"]),
            "maintenance_backlog_months_synth": rng.randint(1, 36),
            "downtime_pct_synth": round(rng.uniform(2.0, 42.0), 1),
            "requires_licensed_operator": rng.choice([True, False]),
            "critical_infra_coords_exposed": False,
        }
        for i in range(1, TARGET_COUNTS["wash_infrastructure_categories"] + 1)
    ]

    # Helper for scenario tables with employment fields
    def make_emp_table(name: str, count: int, service_cat: str, occ_titles: list[str], extra_fn) -> list[dict[str, Any]]:
        rows = []
        for i in range(1, count + 1):
            title = rng.choice(occ_titles)
            base = {
                **_meta(rng, name, i, service_cat, title.lower().replace(" ", "_")),
                **_emp_fields(
                    rng,
                    f"OCC-{service_cat[:4].upper()}-{i:03d}",
                    title,
                    f"Lawful, supervised rural WASH duties for {title} (synthetic scenario {i})",
                ),
                "community_id": f"COM-SYN-{rng.randint(1, 12):03d}",
                "unpaid_labour_excluded": True,
                "prohibited_hazard_excluded": True,
                "justice_gates_passed": 12,
            }
            base.update(extra_fn(i))
            rows.append(base)
        return rows

    # 4. water_system_scenarios (150)
    tables["water_system_scenarios"] = [
        {
            **_meta(rng, "water_system_scenarios", i, "community_water_om", "water_system_planning"),
            "scenario_id": f"WSS-SYN-{i:04d}",
            "community_id": f"COM-SYN-{rng.randint(1, 12):03d}",
            "system_type": rng.choice(["gravity_spring", "borehole_solar_pump", "surface_treatment_small", "rainwater_augmented"]),
            "continuity_hours_per_day_synth": rng.randint(4, 24),
            "non_revenue_water_pct_synth": round(rng.uniform(12.0, 52.0), 1),
            "lifeline_tariff_applicable": rng.choice([True, False]),
            "affordability_gap_flag": rng.choice([True, False]),
        }
        for i in range(1, TARGET_COUNTS["water_system_scenarios"] + 1)
    ]

    # 5. water_om_employment_scenarios (200)
    tables["water_om_employment_scenarios"] = make_emp_table(
        "water_om_employment_scenarios",
        TARGET_COUNTS["water_om_employment_scenarios"],
        "community_water_om",
        [
            "Water System Maintenance Assistant", "Pump Technician Assistant",
            "Rural Plumbing Assistant", "Pipeline Inspection Worker",
            "Storage Tank Maintenance Tech", "Leak Detection Assistant",
            "Preventive Maintenance Coordinator",
        ],
        lambda i: {
            "role_boundary": rng.choice(["entry_level_support", "supervised_technical"]),
            "electrical_work_permitted_untrained": False,
            "chemical_dosing_permitted_untrained": False,
        },
    )

    # 6. water_quality_monitoring_scenarios (150)
    tables["water_quality_monitoring_scenarios"] = make_emp_table(
        "water_quality_monitoring_scenarios",
        TARGET_COUNTS["water_quality_monitoring_scenarios"],
        "water_quality_monitoring",
        [
            "Sampling Logistics Assistant", "Chain of Custody Clerk",
            "Lab Documentation Assistant", "Monitoring Data Entry Officer",
            "Community Water Transparency Reporter",
        ],
        lambda i: {
            "authorized_protocol_ref": "Permenkes 2/2023 SBMKL alignment (synthetic test)",
            "chain_of_custody_complete": True,
            "fabricated_results_prohibited": True,
            "public_summary_plain_language": True,
        },
    )

    # 7. sanitation_service_chain_scenarios (200)
    chain_links = [
        "containment", "collection", "scheduled_desludging",
        "transport", "treatment", "safe_residual_management", "authorized_reuse_or_disposal",
    ]
    tables["sanitation_service_chain_scenarios"] = make_emp_table(
        "sanitation_service_chain_scenarios",
        TARGET_COUNTS["sanitation_service_chain_scenarios"],
        "sanitation_service_chain",
        [
            "Sanitation Chain Coordinator", "Containment Inspection Assistant",
            "Dignified Sanitation Operator", "Hygiene & PPE Steward",
            "Safe Reuse Documentation Clerk",
        ],
        lambda i: {
            "chain_link": rng.choice(chain_links),
            "anti_stigma_commitment": True,
            "ppe_and_hygiene_kit_guaranteed": True,
            "social_protection_enrolled_target": True,
        },
    )

    # 8. desludging_scenarios (150)
    tables["desludging_scenarios"] = make_emp_table(
        "desludging_scenarios",
        TARGET_COUNTS["desludging_scenarios"],
        "scheduled_desludging",
        [
            "Scheduled Desludging Logistics Assistant", "Vacuum Truck Safety Mate",
            "Desludging Route Planner", "Manifest Verification Clerk",
        ],
        lambda i: {
            "mechanical_emptying_only": True,
            "manual_emptying_strictly_barred": True,
            "destination_iplt_verified_synth": True,
            "frequency_years_synth": rng.choice([2, 3, 4]),
        },
    )

    # 9. wastewater_treatment_scenarios (150)
    tables["wastewater_treatment_scenarios"] = make_emp_table(
        "wastewater_treatment_scenarios",
        TARGET_COUNTS["wastewater_treatment_scenarios"],
        "domestic_wastewater_om",
        [
            "IPAL Komunal Operations Assistant", "Routine Process Inspector",
            "Wastewater Preventive Maintenance Helper", "Discharge Compliance Clerk",
        ],
        lambda i: {
            "wastewater_type": "domestic_municipal_only",
            "industrial_wastewater_excluded": True,
            "statutory_discharge_standard_override": False,
        },
    )

    # 10. sludge_management_scenarios (150)
    tables["sludge_management_scenarios"] = make_emp_table(
        "sludge_management_scenarios",
        TARGET_COUNTS["sludge_management_scenarios"],
        "sludge_residual_management",
        [
            "Sludge Drying Bed Assistant", "Residual Chain of Custody Clerk",
            "Anti Dumping Monitor Assistant", "Authorized Biosolids Support Worker",
        ],
        lambda i: {
            "chain_of_custody_id": f"COC-SYN-{i:04d}",
            "illegal_dumping_prohibited": True,
            "downstream_watershed_protected": True,
            "end_use_authorization_status": "requires_verified_local_permit",
        },
    )

    # 11. drainage_blue_green_infrastructure_scenarios (200)
    tables["drainage_blue_green_infrastructure_scenarios"] = make_emp_table(
        "drainage_blue_green_infrastructure_scenarios",
        TARGET_COUNTS["drainage_blue_green_infrastructure_scenarios"],
        "blue_green_infrastructure",
        [
            "Drainage Maintenance Worker", "Rain Garden & Bioswale Steward",
            "Retention Pond Maintenance Tech", "Constructed Wetland Caretaker",
            "Mangrove & Riparian Buffer Worker",
        ],
        lambda i: {
            "asset_class": rng.choice([
                "drainage_channel", "rain_garden", "bioswale",
                "retention_pond", "constructed_wetland", "vegetated_corridor",
            ]),
            "gotong_royong_voluntary_excluded": True,
            "paid_contract_verified_synth": True,
            "agent_54_boundary_respected": True,
        },
    )

    # 12. wash_enterprise_scenarios (200)
    tables["wash_enterprise_scenarios"] = [
        {
            **_meta(rng, "wash_enterprise_scenarios", i, "rural_wash_cooperative", "enterprise_model"),
            "enterprise_id": f"ENT-SYN-{i:04d}",
            "model_type": rng.choice(["youth_wash_cooperative", "bumdes_unit", "licensed_micro_enterprise"]),
            "monthly_opex_idr_synth": rng.randrange(5_000_000, 35_000_000, 500_000),
            "monthly_revenue_assumption_idr_synth": rng.randrange(6_000_000, 42_000_000, 500_000),
            "maintenance_reserve_pct": rng.choice([8, 10, 12, 15]),
            "late_payment_delay_days_synth": rng.choice([0, 15, 30, 45, 60]),
            "anti_predatory_clause_present": True,
            "dispute_resolution_clause_present": True,
            "revenue_guaranteed_claim": False,
        }
        for i in range(1, TARGET_COUNTS["wash_enterprise_scenarios"] + 1)
    ]

    # 13. wash_skills_profiles (250)
    tables["wash_skills_profiles"] = [
        {
            **_meta(rng, "wash_skills_profiles", i, rng.choice(SERVICE_CATS), "skills_certification"),
            "skill_id": f"SKL-SYN-{i:04d}",
            "competency_domain": rng.choice([
                "pump_preventive_maintenance", "pipe_joining_leak_repair",
                "water_sampling_coc", "sanitation_hygiene_safety",
                "ipal_routine_inspection", "drainage_bioswale_stewardship",
                "cooperative_bookkeeping", "right_to_refuse_and_grievance_literacy",
            ]),
            "skkni_alignment_status": "requires_official_bnsp_verification",
            "licensing_required_for_independent": rng.choice([True, False]),
            "entry_level_accessible": True,
        }
        for i in range(1, TARGET_COUNTS["wash_skills_profiles"] + 1)
    ]

    # 14. apprenticeship_first_job_scenarios (200)
    tables["apprenticeship_first_job_scenarios"] = [
        {
            **_meta(rng, "apprenticeship_first_job_scenarios", i, "paid_apprenticeship", "apprenticeship", "paid_apprenticeship"),
            "apprenticeship_id": f"APP-SYN-{i:04d}",
            "duration_months": rng.choice([3, 6, 9, 12]),
            "monthly_stipend_idr_synth": rng.randrange(1_800_000, 3_000_000, 100_000),
            "unpaid_internship_allowed": False,
            "qualified_supervisor_assigned": True,
            "safety_training_and_ppe_included": True,
            "transition_criteria_transparent": True,
            "grievance_access_included": True,
            "covenant_complete": True,
        }
        for i in range(1, TARGET_COUNTS["apprenticeship_first_job_scenarios"] + 1)
    ]

    # 15. worker_safety_scenarios (250)
    hazards = [
        "biological_agents", "confined_space", "toxic_gas_h2s_ch4",
        "hazardous_chemicals", "electrical_system", "mechanical_pinch",
        "sludge_exposure", "waterborne_disease", "heat_stress", "flood_drowning", "transport_hazard",
    ]
    tables["worker_safety_scenarios"] = [
        {
            **_meta(rng, "worker_safety_scenarios", i, rng.choice(SERVICE_CATS), "worker_safety_ohs"),
            "safety_id": f"OHS-SYN-{i:04d}",
            "hazard_type": rng.choice(hazards),
            "barred_for_untrained_youth": True,
            "permit_to_work_required": rng.choice([True, False]),
            "ppe_provided_by_employer": True,
            "right_to_refuse_protected": True,
            "retaliation_prohibited": True,
            "emergency_response_defined": True,
            "diy_hazard_instruction_excluded": True,
        }
        for i in range(1, TARGET_COUNTS["worker_safety_scenarios"] + 1)
    ]

    # 16. youth_inclusion_scenarios (200)
    tables["youth_inclusion_scenarios"] = [
        {
            **_meta(rng, "youth_inclusion_scenarios", i, rng.choice(SERVICE_CATS), "inclusive_employment"),
            "inclusion_id": f"INC-SYN-{i:04d}",
            "target_group": rng.choice(VULNERABLE_GROUPS),
            "equal_pay_for_equal_work": True,
            "safe_transport_assessed": True,
            "worksite_lighting_and_sanitation": True,
            "reasonable_accommodation_available": True,
            "anti_harassment_policy_active": True,
            "sensitive_personal_data_collected": False,
        }
        for i in range(1, TARGET_COUNTS["youth_inclusion_scenarios"] + 1)
    ]

    # 17. climate_resilience_scenarios (150)
    shocks = [
        "drought", "flash_flood", "salinity_intrusion",
        "landslide", "extreme_heat", "power_outage", "source_failure", "ipal_inundation",
    ]
    tables["climate_resilience_scenarios"] = [
        {
            **_meta(rng, "climate_resilience_scenarios", i, "drainage_flood_resilience", "climate_continuity"),
            "climate_id": f"CLM-SYN-{i:04d}",
            "community_id": f"COM-SYN-{rng.randint(1, 12):03d}",
            "shock_type": rng.choice(shocks),
            "marginalized_impact_severity": rng.choice(["high", "moderate"]),
            "rapid_response_paid_crew_ready": rng.choice([True, False]),
            "est_recovery_hours_synth": rng.randint(4, 120),
            "agent_24_54_coordinated": True,
        }
        for i in range(1, TARGET_COUNTS["climate_resilience_scenarios"] + 1)
    ]

    # 18. procurement_demand_scenarios (150)
    tables["procurement_demand_scenarios"] = [
        {
            **_meta(rng, "procurement_demand_scenarios", i, "transparent_procurement", "public_procurement"),
            "procurement_id": f"PRC-SYN-{i:04d}",
            "buyer_category": rng.choice([
                "village_dana_desa_program", "district_pupr_wash",
                "public_water_utility_pdam", "public_school_puskesmas_facility",
            ]),
            "est_contract_value_idr_synth": rng.randrange(15_000_000, 250_000_000, 5_000_000),
            "small_coop_barrier": rng.choice(["excessive_bonding", "delayed_payment_terms", "opaque_tender", "none"]),
            "fabricated_live_tender": False,
            "official_source_verification_status": "synthetic_placeholder_not_live_tender",
        }
        for i in range(1, TARGET_COUNTS["procurement_demand_scenarios"] + 1)
    ]

    # 19. maintenance_finance_scenarios (150)
    tables["maintenance_finance_scenarios"] = [
        {
            **_meta(rng, "maintenance_finance_scenarios", i, "community_water_om", "maintenance_finance"),
            "finance_id": f"FIN-SYN-{i:04d}",
            "strategy": rng.choice(["preventive_maintenance", "reactive_breakdown_only"]),
            "tariff_structure": rng.choice(["progressive_with_lifeline_subsidy", "flat_tariff_no_subsidy"]),
            "annual_cost_idr_synth": rng.randrange(40_000_000, 220_000_000, 5_000_000),
            "reserve_coverage_ratio_synth": round(rng.uniform(0.35, 1.35), 2),
            "poor_household_burden_pct_income_synth": round(rng.uniform(0.8, 5.2), 2),
            "who_loses_service_first": rng.choice(["downstream_remote_poor", "buffered_by_lifeline_fund"]),
            "simulation_only_not_causal_fact": True,
        }
        for i in range(1, TARGET_COUNTS["maintenance_finance_scenarios"] + 1)
    ]

    # 20. grievance_redress_scenarios (150)
    tables["grievance_redress_scenarios"] = [
        {
            **_meta(rng, "grievance_redress_scenarios", i, rng.choice(SERVICE_CATS), "grievance_redress"),
            "grievance_id": f"GRV-SYN-{i:04d}",
            "complaint_category": rng.choice([
                "service_outage", "wage_delay_or_underpayment", "unsafe_work_refusal",
                "illegal_sludge_dumping", "harassment_or_discrimination", "tariff_cutoff_dispute",
            ]),
            "channel_type": rng.choice(REMEDY_TYPES),
            "target_ack_hours": rng.choice([24, 48, 72]),
            "target_resolution_days": rng.choice([7, 14, 30]),
            "non_retaliatory_protection": True,
            "anonymous_option_available": True,
            "complainant_pii_stored": False,
        }
        for i in range(1, TARGET_COUNTS["grievance_redress_scenarios"] + 1)
    ]

    # 21. regulatory_instruments (150 synthetic observatory entries; verified official laws live separately in data/reference/)
    tables["regulatory_instruments"] = [
        {
            **_meta(rng, "regulatory_instruments", i, rng.choice(SERVICE_CATS), "regulatory_observatory"),
            "instrument_id": f"REG-SYN-{i:04d}",
            "official_title": f"Synthetic Regulatory Mapping Slot {i} (verify on JDIH before external citation)",
            "issuing_institution": rng.choice(["DPR/President", "PUPR", "Kemenkes", "KLHK", "Kemnaker", "Kemendes", "Pemda"]),
            "instrument_number": None,
            "promulgation_date": None,
            "current_legal_status": "synthetic_placeholder_requires_jdih_verification",
            "right_holders": "rural_communities_and_young_workers",
            "duty_bearers": "central_district_village_governments_and_utilities",
        }
        for i in range(1, TARGET_COUNTS["regulatory_instruments"] + 1)
    ]

    # 22. regulatory_provisions (300)
    tables["regulatory_provisions"] = [
        {
            **_meta(rng, "regulatory_provisions", i, rng.choice(SERVICE_CATS), "regulatory_provision"),
            "provision_id": f"PRV-SYN-{i:04d}",
            "instrument_id": f"REG-SYN-{rng.randint(1, 150):04d}",
            "provision_topic": rng.choice([
                "right_to_water", "drinking_water_quality", "domestic_wastewater",
                "sludge_anti_dumping", "living_wage_protection", "ohs_confined_space",
                "village_procurement", "grievance_remedy",
            ]),
            "compliance_requirement": "synthetic_policy_benchmark_requires_legal_review",
            "remedy_or_enforcement": rng.choice(["administrative_sanction", "labour_inspection", "ombudsman_review", "environmental_dispute_resolution"]),
        }
        for i in range(1, TARGET_COUNTS["regulatory_provisions"] + 1)
    ]

    # 23. policy_interventions (200)
    tables["policy_interventions"] = [
        {
            **_meta(rng, "policy_interventions", i, rng.choice(SERVICE_CATS), "policy_intervention"),
            "intervention_id": f"POL-SYN-{i:04d}",
            "intervention_name": f"Justice-Innovation Intervention {i}",
            "primary_lever": rng.choice([
                "lifeline_tariff_subsidy", "paid_apprenticeship_covenant",
                "anti_dumping_coc_registry", "coop_small_lot_tendering",
                "right_to_refuse_safeguard", "community_water_transparency_board",
            ]),
            "estimated_cost_band": rng.choice(["zero_cost_procedural", "low_cost_local", "reallocated_maintenance_budget"]),
            "human_approval_required": True,
        }
        for i in range(1, TARGET_COUNTS["policy_interventions"] + 1)
    ]

    # 24. evidence_records (300)
    tables["evidence_records"] = [
        {
            **_meta(rng, "evidence_records", i, rng.choice(SERVICE_CATS), "evidence_tracking"),
            "evidence_id": f"EVD-SYN-{i:04d}",
            "evidence_tier": rng.choice([
                "tier_6_synthetic_experimental",
                "tier_5_transparent_assumption",
                "tier_7_unverified_hypothesis",
            ]),
            "claim_scope": "internal_synthetic_simulation_only",
            "external_causal_claim_allowed": False,
        }
        for i in range(1, TARGET_COUNTS["evidence_records"] + 1)
    ]

    # 25. evaluation_indicators (120)
    tables["evaluation_indicators"] = [
        {
            **_meta(rng, "evaluation_indicators", i, rng.choice(SERVICE_CATS), "kpi_justice_indicator"),
            "indicator_id": f"KPI-SYN-{i:03d}",
            "kpi_domain": rng.choice([
                "decent_employment_wage_justice", "infrastructure_environmental_justice",
                "enterprise_fair_contracting", "safety_dignity_inclusion",
                "accountability_governance",
            ]),
            "indicator_name": f"Synthetic WASH Justice Indicator {i}",
            "measurement_unit": rng.choice(["percent", "hours", "idr_per_month", "count", "ratio"]),
            "baseline_value_synth": round(rng.uniform(0.0, 100.0), 2),
            "target_value_synth": round(rng.uniform(50.0, 100.0), 2),
            "is_real_world_impact_claim": False,
        }
        for i in range(1, TARGET_COUNTS["evaluation_indicators"] + 1)
    ]

    return tables


def write_outputs(tables: dict[str, list[dict[str, Any]]]) -> None:
    SYNTH_DIR.mkdir(parents=True, exist_ok=True)
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)

    db_path = SYNTH_DIR / "carye_wsj_wasbiea_synthetic.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)

    manifest: dict[str, Any] = {
        "agent_code": "CARYE-WSJ-WASBIEA",
        "version": "1.0.0",
        "synthetic_flag": True,
        "seed": SEED,
        "created_at": CREATION_DATE,
        "currency": CURRENCY,
        "reference_period": REFERENCE_PERIOD,
        "total_tables": len(tables),
        "total_rows": 0,
        "tables": {},
    }

    schema_ddl_parts: list[str] = []

    for table_name, rows in tables.items():
        if not rows:
            continue
        fieldnames = list(rows[0].keys())
        csv_path = SYNTH_DIR / f"{table_name}.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        cols_sql = ", ".join(f'"{c}" TEXT' for c in fieldnames)
        ddl = f'CREATE TABLE IF NOT EXISTS "{table_name}" ({cols_sql});'
        schema_ddl_parts.append(ddl)
        conn.execute(ddl)
        placeholders = ", ".join("?" for _ in fieldnames)
        conn.executemany(
            f'INSERT INTO "{table_name}" VALUES ({placeholders})',
            [[None if r[c] is None else str(r[c]) for c in fieldnames] for r in rows],
        )

        manifest["tables"][table_name] = {
            "row_count": len(rows),
            "column_count": len(fieldnames),
            "csv_file": csv_path.name,
            "synthetic_flag": True,
        }
        manifest["total_rows"] += len(rows)

    conn.commit()
    conn.close()

    (SYNTH_DIR / "dataset_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    (SCHEMA_DIR / "sqlite_schema.sql").write_text(
        "\n\n".join(schema_ddl_parts) + "\n", encoding="utf-8"
    )
    (SCHEMA_DIR / "common_metadata_schema.json").write_text(
        json.dumps(
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "title": "CARYE-WSJ-WASBIEA Common Metadata Schema",
                "type": "object",
                "required": ["record_id", "synthetic_flag", "justice_dimension", "privacy_classification"],
                "properties": {k: {"type": ["string", "boolean", "null"]} for k in COMMON_METADATA_FIELDS},
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (SCHEMA_DIR / "employment_scenario_schema.json").write_text(
        json.dumps(
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "title": "CARYE-WSJ-WASBIEA Employment Scenario Schema",
                "type": "object",
                "required": ["occupation_id", "occupation_title", "wage_assumption", "right_to_refuse_trigger"],
                "properties": {k: {"type": ["string", "null"]} for k in EMPLOYMENT_SCENARIO_FIELDS},
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Generated {manifest['total_tables']} tables, {manifest['total_rows']} synthetic rows.")


if __name__ == "__main__":
    all_tables = build_all_tables()
    write_outputs(all_tables)
