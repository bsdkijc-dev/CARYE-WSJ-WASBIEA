"""Module 5: Dignified Sanitation Service-Chain Employment."""
REQUIRED_CHAIN_LINKS = {
    "containment", "collection", "scheduled_desludging",
    "transport", "treatment", "safe_residual_management", "authorized_reuse_or_disposal",
}

def check_dignity_safeguards(row: dict) -> bool:
    return (
        str(row.get("anti_stigma_commitment", "")).lower() == "true"
        and str(row.get("ppe_and_hygiene_kit_guaranteed", "")).lower() == "true"
        and str(row.get("social_protection_enrolled_target", "")).lower() == "true"
    )
