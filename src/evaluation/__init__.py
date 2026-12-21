"""Modules 15-17 & Justice Gates Evaluator."""
from common_constants import FORBIDDEN_PII_FIELDS, TWELVE_JUSTICE_GATES

def evaluate_justice_gates(pathway: dict[str, bool]) -> dict:
    failed = [g for g in TWELVE_JUSTICE_GATES if not pathway.get(g, False)]
    return {"passed": len(failed) == 0, "score": len(TWELVE_JUSTICE_GATES) - len(failed), "failed_gates": failed}

def check_no_forbidden_pii(columns: list[str]) -> list[str]:
    lowered = {c.lower() for c in columns}
    return sorted(lowered.intersection(FORBIDDEN_PII_FIELDS))

def simulate_preventive_vs_reactive(preventive_annual_idr: float, reactive_annual_idr: float, lifeline_pct: float = 15.0) -> dict:
    savings = reactive_annual_idr - preventive_annual_idr
    subsidy = preventive_annual_idr * (lifeline_pct / 100.0)
    return {
        "preventive_annual_idr_synth": preventive_annual_idr,
        "reactive_annual_idr_synth": reactive_annual_idr,
        "net_savings_idr_synth": savings,
        "lifeline_subsidy_allocation_idr_synth": round(subsidy, 2),
        "simulation_only": True,
    }
