def calculate_fire_target(monthly_expense: float, swr: float) -> float:
    """FIRE 필요 자산을 계산한다.

    Args:
        monthly_expense: 은퇴 후 월 생활비 (만원)
        swr: 안전 인출률 (예: 0.04 = 4%)

    Returns:
        필요 자산 (만원)
    """
    return (monthly_expense * 12) / swr
