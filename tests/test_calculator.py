from calculator import calculate_fire_target, simulate_assets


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


def test_simulate_assets_length():
    """35세~85세 → 시뮬레이션 결과 51개 (35세 포함)"""
    result = simulate_assets(
        current_age=35, life_expectancy=85, current_assets=20_000,
        monthly_saving=200, return_rate=0.07, inflation_rate=0.03,
        swr=0.04, monthly_expense=300,
    )
    assert len(result) == 51


def test_simulate_assets_first_year():
    """첫 해 데이터 = 입력값 그대로"""
    result = simulate_assets(
        current_age=35, life_expectancy=85, current_assets=20_000,
        monthly_saving=200, return_rate=0.07, inflation_rate=0.03,
        swr=0.04, monthly_expense=300,
    )
    first = result[0]
    assert first["age"] == 35
    assert first["assets"] == 20_000
    assert first["fire_target"] == 90_000


def test_simulate_assets_second_year():
    """2년차: 자산 = 20,000 * 1.07 + 200*12 = 23,800"""
    result = simulate_assets(
        current_age=35, life_expectancy=85, current_assets=20_000,
        monthly_saving=200, return_rate=0.07, inflation_rate=0.03,
        swr=0.04, monthly_expense=300,
    )
    second = result[1]
    assert second["age"] == 36
    assert abs(second["assets"] - 23_800) < 1
    assert abs(second["fire_target"] - 92_700) < 1


def test_simulate_assets_keys():
    """각 행에 필수 키가 모두 존재"""
    result = simulate_assets(
        current_age=35, life_expectancy=85, current_assets=20_000,
        monthly_saving=200, return_rate=0.07, inflation_rate=0.03,
        swr=0.04, monthly_expense=300,
    )
    required_keys = {"age", "assets", "fire_target", "annual_saving"}
    for row in result:
        assert required_keys.issubset(row.keys())
