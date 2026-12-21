"""Module 4: Transparent Drinking-Water Quality Monitoring Support."""
def verify_monitoring_integrity(row: dict) -> bool:
    return (
        str(row.get("chain_of_custody_complete", "")).lower() == "true"
        and str(row.get("fabricated_results_prohibited", "")).lower() == "true"
        and str(row.get("public_summary_plain_language", "")).lower() == "true"
    )
