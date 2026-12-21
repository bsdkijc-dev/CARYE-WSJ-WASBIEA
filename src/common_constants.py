"""Shared metadata, justice gates, safety triggers, and privacy rules for CARYE-WSJ-WASBIEA v1.0."""

from __future__ import annotations

AGENT_ID = "MICRO-AGENT-55"
AGENT_CODE = "CARYE-WSJ-WASBIEA"
VERSION = "1.0.0"
CREATION_DATE = "2026-12-21"
CURRENCY = "IDR"
REFERENCE_PERIOD = "2026-Q4 (synthetic assumption)"

COMMON_METADATA_FIELDS = [
    "record_id", "source_id", "source_type", "source_url", "source_title",
    "source_date", "verification_date", "legal_status", "synthetic_flag",
    "confidence_level", "geographic_scope", "service_category",
    "occupation_category", "employment_type", "justice_dimension",
    "human_rights_nexus", "vulnerable_group_focus", "remedy_pathway_type",
    "data_quality_status", "privacy_classification", "approval_status",
    "created_at", "updated_at",
]

EMPLOYMENT_SCENARIO_FIELDS = [
    "occupation_id", "occupation_title", "service_demand_basis",
    "task_description", "skill_requirements", "qualification_requirements",
    "supervision_requirements", "estimated_workload", "employment_duration",
    "payment_model", "wage_assumption", "payment_protection_terms",
    "operating_cost_assumption", "worker_safety_requirements",
    "right_to_refuse_trigger", "equipment_requirements",
    "grievance_channel_ref", "employer_or_customer_category",
    "demand_verification_status",
]

TARGET_COUNTS: dict[str, int] = {
    "rural_communities": 12,
    "aggregate_youth_segments": 500,
    "wash_infrastructure_categories": 100,
    "water_system_scenarios": 150,
    "water_om_employment_scenarios": 200,
    "water_quality_monitoring_scenarios": 150,
    "sanitation_service_chain_scenarios": 200,
    "desludging_scenarios": 150,
    "wastewater_treatment_scenarios": 150,
    "sludge_management_scenarios": 150,
    "drainage_blue_green_infrastructure_scenarios": 200,
    "wash_enterprise_scenarios": 200,
    "wash_skills_profiles": 250,
    "apprenticeship_first_job_scenarios": 200,
    "worker_safety_scenarios": 250,
    "youth_inclusion_scenarios": 200,
    "climate_resilience_scenarios": 150,
    "procurement_demand_scenarios": 150,
    "maintenance_finance_scenarios": 150,
    "grievance_redress_scenarios": 150,
    "regulatory_instruments": 150,
    "regulatory_provisions": 300,
    "policy_interventions": 200,
    "evidence_records": 300,
    "evaluation_indicators": 120,
}

PROHIBITED_YOUTH_TASKS = {
    "confined_space_entry",
    "toxic_gas_exposure",
    "unprotected_manual_sludge_emptying",
    "high_voltage_electrical_repair",
    "hazardous_chemical_mixing_unsupervised",
    "unprotected_septage_dumping",
    "child_labour",
}

FORBIDDEN_PII_FIELDS = {
    "nik", "ktp", "full_name", "home_address", "gps_lat", "gps_lon",
    "bank_account", "payroll_id", "medical_record", "phone_number",
    "household_vulnerability_id", "complainant_identity",
}

TWELVE_JUSTICE_GATES = [
    "credible_service_demand",
    "genuinely_necessary_work",
    "identifiable_duty_bearer",
    "safe_free_of_prohibited_hazards",
    "explicit_qualification_and_supervision",
    "fair_transparent_lawful_compensation",
    "unpaid_labour_excluded_from_job_counts",
    "sustainable_and_affordable_financing",
    "anti_discrimination_and_accommodation",
    "protected_right_to_refuse_and_report",
    "prevents_environmental_harm",
    "accessible_non_retaliatory_remedy",
]
