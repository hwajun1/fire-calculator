def calculate_fire_target(monthly_expense: float, swr: float) -> float:
    """FIRE 필요 자산을 계산한다.

    Args:
        monthly_expense: 은퇴 후 월 생활비 (만원)
        swr: 안전 인출률 (예: 0.04 = 4%)

    Returns:
        필요 자산 (만원)
    """
    return (monthly_expense * 12) / swr


def simulate_assets(
    current_age: int, life_expectancy: int, current_assets: float,
    monthly_saving: float, return_rate: float, inflation_rate: float,
    swr: float, monthly_expense: float,
) -> list:
    """연도별 자산 추이를 시뮬레이션한다."""
    base_fire_target = calculate_fire_target(monthly_expense, swr)
    annual_saving = monthly_saving * 12
    simulation = []
    assets = current_assets

    for year in range(life_expectancy - current_age + 1):
        age = current_age + year
        fire_target = base_fire_target * ((1 + inflation_rate) ** year)
        simulation.append({
            "age": age,
            "assets": round(assets, 2),
            "fire_target": round(fire_target, 2),
            "annual_saving": annual_saving,
        })
        assets = assets * (1 + return_rate) + annual_saving

    return simulation


def find_fire_year(simulation: list) -> "dict | None":
    """자산이 FIRE 목표에 도달하는 첫 해를 찾는다."""
    for row in simulation:
        if row["assets"] >= row["fire_target"]:
            return row
    return None
