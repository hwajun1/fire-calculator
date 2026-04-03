# [FIRE 계산기 만들기 2편] Python 코드로 은퇴 시뮬레이션 구현하기

> **시리즈 안내**
> - 1편: FIRE란 무엇인가? — 기획 배경과 앱 소개
> - **2편: Python 코드 구현 — calculator.py, charts.py, app.py (현재 글)**
> - 3편: Streamlit Community Cloud에 무료 배포하기

---

1편에서는 FIRE(Financial Independence, Retire Early)가 무엇인지, 그리고 왜 이 계산기를 만들게 됐는지 이야기했습니다. 이번 편에서는 실제 코드를 들여다봅니다. 총 3개의 파일로 구성된 프로젝트 구조를 설명하고, 각 파일이 어떤 역할을 하는지 코드와 함께 살펴보겠습니다.

코드를 처음 보시는 분도 "아, 이런 식으로 만들면 되는구나" 정도는 느끼실 수 있도록 최대한 친절하게 설명해 볼게요.

---

## 프로젝트 구조: 왜 파일을 3개로 나눴나요?

```
fire-calculator/
├── calculator.py   # 핵심 계산 로직
├── charts.py       # 그래프 생성
├── app.py          # Streamlit UI (진입점)
└── requirements.txt
```

처음엔 `app.py` 하나에 다 때려 넣으려다가, 금방 포기했습니다. 계산 로직, 그래프 코드, UI 코드가 뒤섞이면 나중에 수정할 때 어디를 건드려야 할지 모르게 되거든요.

그래서 역할별로 파일을 분리했습니다.

- **calculator.py**: 숫자만 다룹니다. 입력값을 받아서 계산 결과를 돌려줍니다. Streamlit도, 그래프도 전혀 모릅니다.
- **charts.py**: Plotly로 그래프를 만듭니다. 계산 결과를 받아서 시각화만 담당합니다.
- **app.py**: 사용자가 보는 화면입니다. 사이드바로 입력을 받고, calculator와 charts를 호출해서 결과를 보여줍니다.

이렇게 나누면 나중에 "그래프 색깔 바꾸고 싶다"면 `charts.py`만 열면 되고, "계산 공식을 수정하고 싶다"면 `calculator.py`만 보면 됩니다.

---

## calculator.py: 은퇴 시뮬레이션의 핵심

세 개의 함수로 구성돼 있습니다.

### 1. FIRE 목표 자산 계산

```python
def calculate_fire_target(monthly_expense: float, swr: float) -> float:
    return (monthly_expense * 12) / swr
```

가장 간단하지만 핵심적인 함수입니다. FIRE의 가장 유명한 공식인 **25배 법칙**을 구현했습니다.

SWR(Safe Withdrawal Rate, 안전 인출률)이 4%라면:
- 월 생활비 300만원 → 연간 3,600만원
- 3,600만원 / 0.04 = **9억원**이 목표 자산

4% SWR은 역사적으로 30년 이상 자산이 유지될 확률이 높다는 연구(트리니티 스터디)에서 나온 수치입니다.

### 2. 연도별 자산 시뮬레이션

```python
def simulate_assets(
    current_age: int, life_expectancy: int, current_assets: float,
    monthly_saving: float, return_rate: float, inflation_rate: float,
    swr: float, monthly_expense: float,
) -> list:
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
```

현재 나이부터 기대 수명까지 매년 자산이 어떻게 변하는지를 계산합니다.

눈여겨볼 부분이 두 가지 있습니다.

첫째, **FIRE 목표도 해마다 올라갑니다.** `fire_target = base_fire_target * ((1 + inflation_rate) ** year)` 이 줄이 그 역할을 합니다. 인플레이션을 반영하지 않으면 30년 뒤에 300만원의 가치가 지금과 같다고 가정하는 셈인데, 그건 현실과 너무 다르죠.

둘째, **자산 증가는 복리로 계산합니다.** `assets = assets * (1 + return_rate) + annual_saving` — 기존 자산에 수익률을 곱한 뒤 연간 저축액을 더합니다. 복리의 마법이 여기서 작동합니다.

### 3. FIRE 달성 시점 찾기

```python
def find_fire_year(simulation: list) -> "dict | None":
    for row in simulation:
        if row["assets"] >= row["fire_target"]:
            return row
    return None
```

시뮬레이션 결과를 순서대로 확인하면서, 자산이 FIRE 목표를 처음 넘어서는 해를 찾아 돌려줍니다. 기대 수명 내에 목표를 달성하지 못하면 `None`을 반환합니다.

---

## charts.py: Plotly로 그래프 그리기

```python
import plotly.graph_objects as go

def _format_억원(value: float) -> str:
    억 = value / 10_000
    if 억 >= 1:
        return f"{억:,.1f}억"
    return f"{value:,.0f}만원"

def create_asset_chart(simulation: list, fire_year: "dict | None") -> go.Figure:
    ages = [row["age"] for row in simulation]
    assets = [row["assets"] for row in simulation]
    targets = [row["fire_target"] for row in simulation]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ages, y=assets, name="내 자산",
        line=dict(color="#2563EB", width=3),
        hovertemplate="%{x}세: %{customdata}<extra></extra>",
        customdata=[_format_억원(a) for a in assets],
    ))
    fig.add_trace(go.Scatter(
        x=ages, y=targets, name="FIRE 목표",
        line=dict(color="#EF4444", width=2, dash="dash"),
        hovertemplate="%{x}세: %{customdata}<extra></extra>",
        customdata=[_format_억원(t) for t in targets],
    ))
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

`create_asset_chart` 함수는 시뮬레이션 데이터를 받아서 Plotly 그래프 객체(`go.Figure`)를 돌려줍니다.

그래프에는 두 개의 선이 그려집니다.
- **파란 실선**: 내 자산이 시간이 지남에 따라 어떻게 증가하는지
- **빨간 점선**: FIRE 목표 자산 (인플레이션 반영으로 매년 올라감)

두 선이 만나는 지점이 FIRE 달성 시점입니다. FIRE 달성이 가능하면 초록색 점선(`add_vline`)으로 해당 나이를 표시해 줍니다.

`_format_억원` 함수는 호버 툴팁에 쓰이는 포매터입니다. 10,000만원이 넘으면 "1.0억"처럼 억 단위로, 그 미만이면 "5,000만원"처럼 만원 단위로 표시합니다. 숫자가 너무 크면 읽기 불편하니까요.

---

## app.py: Streamlit으로 웹앱 조립하기

`app.py`는 calculator와 charts를 가져다가 사용자가 실제로 쓸 수 있는 웹 화면을 만드는 파일입니다.

### 사이드바: 입력 받기

```python
with st.sidebar:
    st.header("기본 정보")
    current_age = st.number_input("현재 나이", min_value=20, max_value=60, value=35, step=1)
    life_expectancy = st.number_input("기대 수명", min_value=70, max_value=100, value=85, step=1)
    st.header("자산 & 저축")
    current_assets = st.number_input("현재 투자 자산 (만원)", ...)
    monthly_saving = st.number_input("월 저축 금액 (만원)", ..., help="...")
    st.header("은퇴 후")
    monthly_expense = st.number_input("월 생활비 (만원)", ...)
    st.header("가정")
    return_rate = st.slider("연 투자 수익률 (%)", ...) / 100
    inflation_rate = st.slider("인플레이션율 (%)", ...) / 100
    swr = st.slider("인출률 / SWR (%)", ...) / 100
```

Streamlit의 `st.sidebar` 블록 안에서 위젯을 선언하면 자동으로 왼쪽 사이드바에 배치됩니다. `st.number_input`은 숫자 입력 필드, `st.slider`는 슬라이더입니다. 슬라이더 값에 `/100`을 붙이는 이유는 사용자는 "7"을 입력하지만 계산에는 0.07을 써야 하기 때문입니다.

### 결과 카드: 3개 컬럼으로 핵심 지표 표시

```python
col1, col2, col3 = st.columns(3)
if fire_year is not None:
    fire_age = fire_year["age"]
    years_left = fire_age - current_age
    if years_left == 0:
        col1.metric("은퇴 가능 시점", "지금 바로!")
        st.success("축하합니다! 이미 FIRE를 달성했습니다.")
    else:
        col1.metric("은퇴 가능 시점", f"{fire_age}세 ({years_left}년 뒤)")
else:
    col1.metric("은퇴 가능 시점", "도달 어려움")
    st.warning("현재 조건으로는 기대수명 내 FIRE 달성이 어렵습니다. ...")

col2.metric("필요 자산", format_억원(fire_target))
achievement = min(current_assets / fire_target * 100, 100) if fire_target > 0 else 0
col3.metric("현재 달성률", f"{achievement:.1f}%")
```

`st.columns(3)`으로 화면을 3등분합니다. 왼쪽부터 은퇴 가능 시점, 필요 자산, 현재 달성률을 보여줍니다. `st.metric`은 Streamlit이 제공하는 지표 카드 위젯으로, 큼직하게 숫자를 표시해 줍니다.

FIRE를 이미 달성한 경우와 기대 수명 내 달성이 어려운 경우도 별도로 처리했습니다.

### 그래프와 상세 테이블

```python
st.plotly_chart(create_asset_chart(simulation, fire_year), use_container_width=True)

with st.expander("연도별 상세 보기"):
    df = pd.DataFrame(simulation)
    df.columns = ["나이", "자산 (만원)", "FIRE 목표 (만원)", "연간 저축 (만원)"]
    # 숫자 포매팅 후 st.dataframe으로 표시
    st.dataframe(df, use_container_width=True, hide_index=True)
```

`st.plotly_chart`로 charts.py에서 만든 그래프를 화면에 올립니다. `use_container_width=True`를 주면 화면 너비에 맞게 자동으로 늘어납니다.

연도별 숫자가 궁금한 분들을 위해 `st.expander` 안에 테이블을 넣었습니다. 기본적으로 접혀 있어서 화면이 복잡해 보이지 않습니다.

---

## 로컬에서 직접 실행해보기

GitHub에서 코드를 받아 바로 실행할 수 있습니다.

```bash
# 저장소 클론
git clone https://github.com/hwajun1/fire-calculator.git
cd fire-calculator

# 패키지 설치
pip install streamlit plotly pandas

# 앱 실행
streamlit run app.py
```

실행하면 브라우저가 자동으로 열리면서 `http://localhost:8501`에 앱이 뜹니다. 사이드바에서 값을 바꾸면 그래프와 결과가 즉시 업데이트됩니다.

---

## 다음 편 예고: 무료로 인터넷에 배포하기

코드를 로컬에서 돌리는 건 나 혼자만 쓸 수 있습니다. 3편에서는 **Streamlit Community Cloud**를 이용해서 GitHub 저장소를 연결하는 것만으로 인터넷에 무료로 배포하는 방법을 다룹니다. 클릭 몇 번이면 끝납니다.

---

**완성된 계산기 바로 써보기:** https://fire-calculator-1.streamlit.app/

**GitHub 저장소:** https://github.com/hwajun1/fire-calculator
