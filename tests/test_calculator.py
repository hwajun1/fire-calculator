from calculator import calculate_fire_target


def test_calculate_fire_target_default():
    """월 300만원, SWR 4% → 필요 자산 90,000만원 (9억)"""
    result = calculate_fire_target(monthly_expense=300, swr=0.04)
    assert result == 90_000


def test_calculate_fire_target_conservative_swr():
    """월 300만원, SWR 3.5% → 필요 자산 약 102,857만원"""
    result = calculate_fire_target(monthly_expense=300, swr=0.035)
    assert abs(result - 102_857.14) < 1


def test_calculate_fire_target_low_expense():
    """월 150만원, SWR 4% → 필요 자산 45,000만원"""
    result = calculate_fire_target(monthly_expense=150, swr=0.04)
    assert result == 45_000
