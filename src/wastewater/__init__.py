"""Module 6: Wastewater Treatment Operations & Environmental Compliance."""
def check_domestic_scope_only(row: dict) -> bool:
    return (
        row.get("wastewater_type") == "domestic_municipal_only"
        and str(row.get("industrial_wastewater_excluded", "")).lower() == "true"
        and str(row.get("statutory_discharge_standard_override", "")).lower() == "false"
    )
