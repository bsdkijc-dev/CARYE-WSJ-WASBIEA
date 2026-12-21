"""Module 8: Drainage & Blue-Green Infrastructure Employment (vs. Unpaid Labour)."""
def exclude_unpaid_gotong_royong(row: dict) -> bool:
    return (
        str(row.get("gotong_royong_voluntary_excluded", "")).lower() == "true"
        and str(row.get("paid_contract_verified_synth", "")).lower() == "true"
        and str(row.get("agent_54_boundary_respected", "")).lower() == "true"
    )
