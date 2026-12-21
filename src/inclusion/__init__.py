"""Module 12: Inclusive & Anti-Discrimination Rural Youth Employment."""
def check_inclusion_safeguards(row: dict) -> bool:
    return (
        str(row.get("equal_pay_for_equal_work", "")).lower() == "true"
        and str(row.get("anti_harassment_policy_active", "")).lower() == "true"
        and str(row.get("sensitive_personal_data_collected", "")).lower() == "false"
    )
