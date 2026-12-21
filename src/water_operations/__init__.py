"""Module 3: Community Water-System O&M Employment & Duty-of-Care."""
def is_safe_entry_role(row: dict) -> bool:
    return (
        str(row.get("electrical_work_permitted_untrained", "")).lower() == "false"
        and str(row.get("chemical_dosing_permitted_untrained", "")).lower() == "false"
        and str(row.get("unpaid_labour_excluded", "")).lower() == "true"
    )
