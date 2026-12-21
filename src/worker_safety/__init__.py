"""Module 11: Occupational Safety, Dignity & Right-to-Refuse Framework."""
from common_constants import PROHIBITED_YOUTH_TASKS

def is_task_permitted_for_untrained_youth(task_code: str) -> bool:
    return task_code not in PROHIBITED_YOUTH_TASKS

def verify_right_to_refuse(row: dict) -> bool:
    return (
        str(row.get("barred_for_untrained_youth", "")).lower() == "true"
        and str(row.get("ppe_provided_by_employer", "")).lower() == "true"
        and str(row.get("right_to_refuse_protected", "")).lower() == "true"
        and str(row.get("retaliation_prohibited", "")).lower() == "true"
    )
