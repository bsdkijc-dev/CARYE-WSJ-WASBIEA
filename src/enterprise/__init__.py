"""Module 9: Fair & Viable Rural WASH Enterprise Development."""
def evaluate_operating_viability(opex: float, revenue: float, reserve_pct: float) -> dict[str, float | bool]:
    reserve = opex * (reserve_pct / 100.0)
    net = revenue - opex - reserve
    return {
        "opex": opex,
        "revenue": revenue,
        "reserve_amount": round(reserve, 2),
        "net_after_reserve": round(net, 2),
        "viable_with_reserve": net >= 0,
    }
