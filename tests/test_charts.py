import plotly.graph_objects as go

from calculator import simulate_assets, find_fire_year
from charts import create_asset_chart


def _make_simulation():
    return simulate_assets(
        current_age=35, life_expectancy=85, current_assets=20_000,
        monthly_saving=200, return_rate=0.07, inflation_rate=0.03,
        swr=0.04, monthly_expense=300,
    )


def test_create_asset_chart_returns_figure():
    """Figure 객체를 반환한다"""
    sim = _make_simulation()
    fire = find_fire_year(sim)
    fig = create_asset_chart(sim, fire)
    assert isinstance(fig, go.Figure)


def test_create_asset_chart_has_two_traces_minimum():
    """최소 2개 trace: 자산 추이 + 목표선"""
    sim = _make_simulation()
    fire = find_fire_year(sim)
    fig = create_asset_chart(sim, fire)
    assert len(fig.data) >= 2


def test_create_asset_chart_no_fire_year():
    """FIRE 도달 불가 시에도 에러 없이 Figure 반환"""
    sim = simulate_assets(
        current_age=55, life_expectancy=85, current_assets=1_000,
        monthly_saving=0, return_rate=0.01, inflation_rate=0.05,
        swr=0.04, monthly_expense=500,
    )
    fig = create_asset_chart(sim, None)
    assert isinstance(fig, go.Figure)
