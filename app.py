import streamlit as st
import pandas as pd

from calculator import calculate_fire_target, simulate_assets, find_fire_year
from charts import create_asset_chart

st.set_page_config(page_title="FIRE 은퇴 계산기", page_icon="🔥", layout="wide")

st.title("🔥 FIRE 은퇴 계산기")
st.caption("나는 몇 년 뒤에 은퇴할 수 있을까?")

# ── 사이드바 입력 ──
with st.sidebar:
    st.header("기본 정보")
    current_age = st.number_input("현재 나이", min_value=20, max_value=60, value=35, step=1)
    life_expectancy = st.number_input("기대 수명", min_value=70, max_value=100, value=85, step=1)

    st.header("자산 & 저축")
    current_assets = st.number_input(
        "현재 투자 자산 (만원)",
        min_value=0,
        max_value=200_000,
        value=20_000,
        step=1_000,
    )
    monthly_saving = st.number_input(
        "월 저축 금액 (만원)",
        min_value=0,
        max_value=1_000,
        value=200,
        step=10,
        help="대출 상환, 교육비, 보험료 등 모든 고정 지출을 빼고 입력하세요",
    )

    st.header("은퇴 후")
    monthly_expense = st.number_input(
        "월 생활비 (만원)", min_value=100, max_value=1_000, value=300, step=10
    )

    st.header("가정")
    return_rate = st.slider("연 투자 수익률 (%)", min_value=1, max_value=15, value=7) / 100
    inflation_rate = st.slider("인플레이션율 (%)", min_value=0, max_value=10, value=3) / 100
    swr = st.slider("인출률 / SWR (%)", min_value=2.0, max_value=6.0, value=4.0, step=0.5) / 100

# ── 계산 ──
simulation = simulate_assets(
    current_age=current_age,
    life_expectancy=life_expectancy,
    current_assets=current_assets,
    monthly_saving=monthly_saving,
    return_rate=return_rate,
    inflation_rate=inflation_rate,
    swr=swr,
    monthly_expense=monthly_expense,
)
fire_year = find_fire_year(simulation)
fire_target = calculate_fire_target(monthly_expense, swr)


def format_억원(value: float) -> str:
    억 = value / 10_000
    if 억 >= 1:
        return f"{억:,.1f}억원"
    return f"{value:,.0f}만원"


# ── 결과 카드 ──
col1, col2, col3 = st.columns(3)

if fire_year is not None:
    fire_age = fire_year["age"]
    years_left = fire_age - current_age
    if years_left == 0:
        col1.metric("🎉 은퇴 가능 시점", "지금 바로!")
        st.success("축하합니다! 이미 FIRE를 달성했습니다.")
    else:
        col1.metric("은퇴 가능 시점", f"{fire_age}세 ({years_left}년 뒤)")
else:
    col1.metric("은퇴 가능 시점", "도달 어려움")
    st.warning("현재 조건으로는 기대수명 내 FIRE 달성이 어렵습니다. 저축을 늘리거나 목표 생활비를 조정해 보세요.")

col2.metric("필요 자산", format_억원(fire_target))
achievement = min(current_assets / fire_target * 100, 100) if fire_target > 0 else 0
col3.metric("현재 달성률", f"{achievement:.1f}%")

# ── 자산 추이 그래프 ──
st.plotly_chart(create_asset_chart(simulation, fire_year), use_container_width=True)

# ── 연도별 상세 테이블 ──
with st.expander("📊 연도별 상세 보기"):
    df = pd.DataFrame(simulation)
    df.columns = ["나이", "자산 (만원)", "FIRE 목표 (만원)", "연간 저축 (만원)"]
    df["자산 (만원)"] = df["자산 (만원)"].apply(lambda x: f"{x:,.0f}")
    df["FIRE 목표 (만원)"] = df["FIRE 목표 (만원)"].apply(lambda x: f"{x:,.0f}")
    df["연간 저축 (만원)"] = df["연간 저축 (만원)"].apply(lambda x: f"{x:,.0f}")
    st.dataframe(df, use_container_width=True, hide_index=True)
