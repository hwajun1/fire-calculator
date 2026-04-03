import plotly.graph_objects as go


def _format_억원(value: float) -> str:
    """만원 단위를 억원 문자열로 변환"""
    억 = value / 10_000
    if 억 >= 1:
        return f"{억:,.1f}억"
    return f"{value:,.0f}만원"


def create_asset_chart(
    simulation: list, fire_year: "dict | None"
) -> go.Figure:
    """자산 추이 그래프를 생성한다.

    Args:
        simulation: simulate_assets()의 반환값
        fire_year: find_fire_year()의 반환값 (None이면 도달 불가)

    Returns:
        Plotly Figure 객체
    """
    ages = [row["age"] for row in simulation]
    assets = [row["assets"] for row in simulation]
    targets = [row["fire_target"] for row in simulation]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=ages, y=assets, name="내 자산",
            line=dict(color="#2563EB", width=3),
            hovertemplate="%{x}세: %{customdata}<extra></extra>",
            customdata=[_format_억원(a) for a in assets],
        )
    )

    fig.add_trace(
        go.Scatter(
            x=ages, y=targets, name="FIRE 목표",
            line=dict(color="#EF4444", width=2, dash="dash"),
            hovertemplate="%{x}세: %{customdata}<extra></extra>",
            customdata=[_format_억원(t) for t in targets],
        )
    )

    if fire_year is not None:
        fire_age = fire_year["age"]
        fig.add_vline(
            x=fire_age,
            line=dict(color="#10B981", width=2, dash="dot"),
            annotation_text=f"FIRE 달성 ({fire_age}세)",
            annotation_position="top left",
        )

    fig.update_layout(
        title="자산 추이",
        xaxis_title="나이 (세)",
        yaxis_title="금액 (만원)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=60, b=20),
    )

    return fig
