"""Module 14: Climate Resilience & Equitable WASH Continuity."""
def check_climate_equity_coordination(row: dict) -> bool:
    return str(row.get("agent_24_54_coordinated", "")).lower() == "true"
