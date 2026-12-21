"""Module 13 & 18: Public Service Accountability, Grievance Redress & Remedies."""
def check_grievance_accessibility(row: dict) -> bool:
    return (
        str(row.get("non_retaliatory_protection", "")).lower() == "true"
        and str(row.get("anonymous_option_available", "")).lower() == "true"
        and str(row.get("complainant_pii_stored", "")).lower() == "false"
    )
