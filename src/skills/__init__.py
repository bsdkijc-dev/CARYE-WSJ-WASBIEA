"""Module 10: Non-Exploitative Youth Skills, Apprenticeships & First-Job Pathways."""
def verify_apprenticeship_covenant(row: dict) -> bool:
    return (
        str(row.get("unpaid_internship_allowed", "")).lower() == "false"
        and str(row.get("qualified_supervisor_assigned", "")).lower() == "true"
        and str(row.get("safety_training_and_ppe_included", "")).lower() == "true"
        and str(row.get("grievance_access_included", "")).lower() == "true"
        and str(row.get("covenant_complete", "")).lower() == "true"
    )
