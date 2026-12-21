"""Module 7: Septage, Sludge Management & Anti-Dumping Accountability."""
def check_anti_dumping_coc(row: dict) -> bool:
    coc = str(row.get("chain_of_custody_id", ""))
    return (
        coc.startswith("COC-SYN-")
        and str(row.get("illegal_dumping_prohibited", "")).lower() == "true"
        and str(row.get("downstream_watershed_protected", "")).lower() == "true"
    )
