# FIRE 은퇴 계산기 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** FIRE 은퇴 계산기 웹앱을 구현하고 Streamlit Community Cloud에 배포한다.

**Architecture:** 3개 모듈 분리 — `calculator.py` (순수 계산 로직), `charts.py` (Plotly 시각화), `app.py` (Streamlit UI). 계산 로직은 UI 의존성 없이 독립 테스트 가능. Streamlit의 자동 rerun으로 입력 변경 시 즉시 반영.

**Tech Stack:** Python 3.11+, Streamlit, Plotly, pandas

**Spec:** `docs/superpowers/specs/2026-04-03-fire-calculator-design.md`
**기획서:** `docs/fire-calculator-plan.md`

---

### Task 1: 프로젝트 셋업

**Files:**
- Create: `requirements.txt`
- Create: `tests/__init__.py`

- [ ] **Step 1: requirements.txt 생성**

```
streamlit>=1.30
plotly>=5.18
pandas>=2.0
pytest>=8.0
```

- [ ] **Step 2: 테스트 디렉토리 생성**

```bash
mkdir -p tests
touch tests/__init__.py
```

- [ ] **Step 3: 의존성 설치**

```bash
pip install -r requirements.txt
```

- [ ] **Step 4: pytest 동작 확인**

Run: `pytest --co -q`
Expected: `no tests ran` (에러 없이 종료)

- [ ] **Step 5: 커밋**

```bash
git add requirements.txt tests/__init__.py
git commit -m "chore: 프로젝트 초기 셋업 (의존성, 테스트 디렉토리)"
```

---

### Task 2: calculate_fire_target 구현

**Files:**
- Create: `tests/test_calculator.py`
- Create: `calculator.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_calculator.py`:

```python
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
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `pytest tests/test_calculator.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'calculator'`

- [ ] **Step 3: 최소 구현**

`calculator.py`:

```python
def calculate_fire_target(monthly_expense: float, swr: float) -> float:
    """FIRE 필요 자산을 계산한다.

    Args:
        monthly_expense: 은퇴 후 월 생활비 (만원)
        swr: 안전 인출률 (예: 0.04 = 4%)

    Returns:
        필요 자산 (만원)
    """
    return (monthly_expense * 12) / swr
```

- [ ] **Step 4: 테스트 통과 확인**

Run: `pytest tests/test_calculator.py -v`
Expected: 3 passed

- [ ] **Step 5: 커밋**

```bash
git add calculator.py tests/test_calculator.py
git commit -m "feat: calculate_fire_target 함수 구현"
```

---

### Task 3: simulate_assets 구현

**Files:**
- Modify: `tests/test_calculator.py`
- Modify: `calculator.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_calculator.py`에 추가:

```python
from calculator import calculate_fire_target, simulate_assets


def test_simulate_assets_length():
    """35세~85세 → 시뮬레이션 결과 51개 (35세 포함)"""
    result = simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=20_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
    )
    assert len(result) == 51  # 35세 ~ 85세


def test_simulate_assets_first_year():
    """첫 해 데이터 = 입력값 그대로"""
    result = simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=20_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
    )
    first = result[0]
    assert first["age"] == 35
    assert first["assets"] == 20_000
    assert first["fire_target"] == 90_000  # 300 * 12 / 0.04


def test_simulate_assets_second_year():
    """2년차: 자산 = 20,000 * 1.07 + 200*12 = 23,800"""
    result = simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=20_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
    )
    second = result[1]
    assert second["age"] == 36
    assert abs(second["assets"] - 23_800) < 1
    # fire_target 인플레이션 보정: 90,000 * 1.03
    assert abs(second["fire_target"] - 92_700) < 1


def test_simulate_assets_keys():
    """각 행에 필수 키가 모두 존재"""
    result = simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=20_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
    )
    required_keys = {"age", "assets", "fire_target", "annual_saving"}
    for row in result:
        assert required_keys.issubset(row.keys())
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `pytest tests/test_calculator.py::test_simulate_assets_length -v`
Expected: FAIL — `ImportError: cannot import name 'simulate_assets'`

- [ ] **Step 3: 구현**

`calculator.py`에 추가:

```python
def simulate_assets(
    current_age: int,
    life_expectancy: int,
    current_assets: float,
    monthly_saving: float,
    return_rate: float,
    inflation_rate: float,
    swr: float,
    monthly_expense: float,
) -> list[dict]:
    """연도별 자산 추이를 시뮬레이션한다.

    Args:
        current_age: 현재 나이
        life_expectancy: 기대 수명
        current_assets: 현재 투자 자산 (만원)
        monthly_saving: 월 저축 금액 (만원)
        return_rate: 연간 투자 수익률 (예: 0.07 = 7%)
        inflation_rate: 연간 인플레이션율 (예: 0.03 = 3%)
        swr: 안전 인출률 (예: 0.04 = 4%)
        monthly_expense: 은퇴 후 월 생활비 (만원)

    Returns:
        연도별 시뮬레이션 데이터 리스트
    """
    base_fire_target = calculate_fire_target(monthly_expense, swr)
    annual_saving = monthly_saving * 12
    simulation = []
    assets = current_assets

    for year in range(life_expectancy - current_age + 1):
        age = current_age + year
        fire_target = base_fire_target * ((1 + inflation_rate) ** year)

        simulation.append(
            {
                "age": age,
                "assets": round(assets, 2),
                "fire_target": round(fire_target, 2),
                "annual_saving": annual_saving,
            }
        )

        assets = assets * (1 + return_rate) + annual_saving

    return simulation
```

- [ ] **Step 4: 테스트 통과 확인**

Run: `pytest tests/test_calculator.py -v`
Expected: 7 passed

- [ ] **Step 5: 커밋**

```bash
git add calculator.py tests/test_calculator.py
git commit -m "feat: simulate_assets 함수 구현 (연도별 자산 시뮬레이션)"
```

---

### Task 4: find_fire_year 구현

**Files:**
- Modify: `tests/test_calculator.py`
- Modify: `calculator.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_calculator.py`에 추가:

```python
from calculator import calculate_fire_target, simulate_assets, find_fire_year


def test_find_fire_year_reachable():
    """기본값으로 FIRE 도달 가능한 해를 찾는다"""
    simulation = simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=20_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
    )
    result = find_fire_year(simulation)
    assert result is not None
    assert result["age"] > 35
    assert result["assets"] >= result["fire_target"]


def test_find_fire_year_already_fire():
    """현재 자산이 이미 목표 이상이면 첫 해 반환"""
    simulation = simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=100_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
    )
    result = find_fire_year(simulation)
    assert result is not None
    assert result["age"] == 35


def test_find_fire_year_unreachable():
    """저축 0, 수익률 낮으면 도달 불가 → None"""
    simulation = simulate_assets(
        current_age=55,
        life_expectancy=85,
        current_assets=1_000,
        monthly_saving=0,
        return_rate=0.01,
        inflation_rate=0.05,
        swr=0.04,
        monthly_expense=500,
    )
    result = find_fire_year(simulation)
    assert result is None
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `pytest tests/test_calculator.py::test_find_fire_year_reachable -v`
Expected: FAIL — `ImportError: cannot import name 'find_fire_year'`

- [ ] **Step 3: 구현**

`calculator.py`에 추가:

```python
def find_fire_year(simulation: list[dict]) -> dict | None:
    """자산이 FIRE 목표에 도달하는 첫 해를 찾는다.

    Args:
        simulation: simulate_assets()의 반환값

    Returns:
        도달한 해의 데이터 dict, 도달 불가 시 None
    """
    for row in simulation:
        if row["assets"] >= row["fire_target"]:
            return row
    return None
```

- [ ] **Step 4: 테스트 통과 확인**

Run: `pytest tests/test_calculator.py -v`
Expected: 10 passed

- [ ] **Step 5: 커밋**

```bash
git add calculator.py tests/test_calculator.py
git commit -m "feat: find_fire_year 함수 구현 (FIRE 도달 시점 탐색)"
```

---

### Task 5: charts.py — 자산 추이 그래프 구현

**Files:**
- Create: `charts.py`
- Create: `tests/test_charts.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_charts.py`:

```python
import plotly.graph_objects as go

from calculator import simulate_assets, find_fire_year
from charts import create_asset_chart


def _make_simulation():
    return simulate_assets(
        current_age=35,
        life_expectancy=85,
        current_assets=20_000,
        monthly_saving=200,
        return_rate=0.07,
        inflation_rate=0.03,
        swr=0.04,
        monthly_expense=300,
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
        current_age=55,
        life_expectancy=85,
        current_assets=1_000,
        monthly_saving=0,
        return_rate=0.01,
        inflation_rate=0.05,
        swr=0.04,
        monthly_expense=500,
    )
    fig = create_asset_chart(sim, None)
    assert isinstance(fig, go.Figure)
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `pytest tests/test_charts.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'charts'`

- [ ] **Step 3: 구현**

`charts.py`:

```python
import plotly.graph_objects as go


def _format_억원(value: float) -> str:
    """만원 단위를 억원 문자열로 변환"""
    억 = value / 10_000
    if 억 >= 1:
        return f"{억:,.1f}억"
    return f"{value:,.0f}만원"


def create_asset_chart(
    simulation: list[dict], fire_year: dict | None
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
            x=ages,
            y=assets,
            name="내 자산",
            line=dict(color="#2563EB", width=3),
            hovertemplate="%{x}세: %{customdata}<extra></extra>",
            customdata=[_format_억원(a) for a in assets],
        )
    )

    fig.add_trace(
        go.Scatter(
            x=ages,
            y=targets,
            name="FIRE 목표",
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
```

- [ ] **Step 4: 테스트 통과 확인**

Run: `pytest tests/test_charts.py -v`
Expected: 3 passed

- [ ] **Step 5: 커밋**

```bash
git add charts.py tests/test_charts.py
git commit -m "feat: 자산 추이 Plotly 그래프 구현"
```

---

### Task 6: app.py — Streamlit UI 구현

**Files:**
- Create: `app.py`

- [ ] **Step 1: Streamlit 앱 구현**

`app.py`:

```python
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
```

- [ ] **Step 2: 로컬 실행 확인**

Run: `streamlit run app.py`

확인 사항:
- 사이드바에 입력 필드 8개 표시
- 결과 카드 3개 (은퇴 시점, 필요 자산, 달성률) 표시
- 그래프에 자산 추이 + 목표선 + 도달 수직선 표시
- 하단 테이블 접기/펼치기 동작
- 입력값 변경 시 실시간 업데이트

- [ ] **Step 3: 커밋**

```bash
git add app.py
git commit -m "feat: Streamlit UI 구현 (사이드바 입력 + 결과 + 그래프 + 테이블)"
```

---

### Task 7: 전체 테스트 + 최종 점검

**Files:**
- None (기존 파일 점검)

- [ ] **Step 1: 전체 테스트 실행**

Run: `pytest -v`
Expected: 13 passed (calculator 10 + charts 3)

- [ ] **Step 2: Streamlit 앱 최종 확인**

Run: `streamlit run app.py`

엣지 케이스 확인:
1. 현재 자산 100,000만원 (10억) 입력 → "지금 바로!" + 축하 메시지
2. 나이 55, 자산 1,000, 저축 0, 수익률 1%, 인플레이션 5%, 생활비 500 → "도달 어려움" + 경고 메시지
3. 슬라이더 극단값 조정 시 에러 없음

- [ ] **Step 3: 커밋 (변경 있을 경우만)**

```bash
git add -A
git commit -m "fix: 최종 점검 수정사항"
```

---

### Task 8: Streamlit Community Cloud 배포

**Files:**
- None (GitHub 푸시 + 외부 설정)

- [ ] **Step 1: GitHub에 푸시**

```bash
git remote add origin <GITHUB_REPO_URL>
git push -u origin main
```

(사용자에게 GitHub 레포 URL 확인 필요)

- [ ] **Step 2: Streamlit Community Cloud 배포**

1. https://share.streamlit.io 접속
2. "New app" 클릭
3. GitHub 레포 선택
4. Main file: `app.py`
5. Deploy 클릭

- [ ] **Step 3: 배포 URL 확인 및 동작 검증**

배포된 URL에서 전체 기능 동작 확인.
