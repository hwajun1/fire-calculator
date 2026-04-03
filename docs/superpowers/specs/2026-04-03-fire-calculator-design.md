# FIRE 은퇴 계산기 — 설계 문서

## 개요

"내가 현재 상태로 몇 년 뒤에 은퇴할 수 있는가"를 시각적으로 보여주는 웹앱.
Python + Streamlit으로 구현하고 Streamlit Community Cloud에 배포한다.

기획서: `docs/fire-calculator-plan.md`

## 프로젝트 구조

```
fire-calculator/
├── app.py              # Streamlit UI (사이드바 입력 + 메인 결과 표시)
├── calculator.py       # FIRE 계산 로직
├── charts.py           # Plotly 그래프 생성
├── requirements.txt    # streamlit, plotly, pandas
└── docs/
    └── fire-calculator-plan.md
```

## 모듈 설계

### calculator.py — 계산 로직

순수 계산 함수. UI 의존성 없음.

**함수:**

- `calculate_fire_target(monthly_expense: float, swr: float) -> float`
  - 필요 자산 = (월 생활비 × 12) / SWR
  - 반환: 필요 자산 (만원)

- `simulate_assets(current_age: int, life_expectancy: int, current_assets: float, monthly_saving: float, return_rate: float, inflation_rate: float, swr: float, monthly_expense: float) -> list[dict]`
  - 매년 시뮬레이션: `자산 = 전년 자산 × (1 + 수익률) + 연간 저축액`
  - 인플레이션 보정된 필요 자산도 함께 계산
  - 반환: `[{age, assets, fire_target, saving, ...}, ...]`

- `find_fire_year(simulation: list[dict]) -> dict | None`
  - 자산 >= 인플레이션 보정 필요 자산이 되는 첫 해 반환
  - 도달 불가 시 None

### charts.py — 시각화

Plotly 차트 생성 함수. Streamlit에 표시할 Figure 객체를 반환.

**함수:**

- `create_asset_chart(simulation: list[dict], fire_year: dict | None) -> plotly.graph_objects.Figure`
  - 자산 추이 곡선 (파란색)
  - FIRE 목표선 (빨간 점선, 인플레이션 보정)
  - 은퇴 도달 시점 수직선 (초록, 도달 시에만)
  - 한글 레이블, 만원→억원 포맷팅

### app.py — Streamlit UI

**사이드바 입력:**

| 항목 | 위젯 | 기본값 | 범위 |
|------|------|--------|------|
| 현재 나이 | number_input | 35 | 20~60 |
| 기대 수명 | number_input | 85 | 70~100 |
| 현재 투자 자산 | number_input | 20,000 | 0~200,000 (만원) |
| 월 저축 금액 | number_input | 200 | 0~1,000 (만원) |
| 은퇴 후 월 생활비 | number_input | 300 | 100~1,000 (만원) |
| 연 투자 수익률 | slider | 7% | 1~15% |
| 인플레이션율 | slider | 3% | 0~10% |
| 인출률 (SWR) | slider | 4% | 2~6% |

**메인 영역:**

1. **헤더**: "FIRE 은퇴 계산기" + 서브타이틀
2. **결과 카드** (`st.metric` × 3, 가로 배치):
   - 은퇴 가능 시점: "49세 (14년 뒤)" 형식
   - 필요 자산: 억원 단위 포맷
   - 현재 달성률: 퍼센트
3. **자산 추이 그래프**: Plotly 인터랙티브 차트
4. **연도별 상세 테이블**: `st.dataframe`, expander로 접기 가능

**엣지 케이스:**

- 이미 FIRE 달성 (현재 자산 >= 필요 자산): 축하 메시지
- 기대수명 내 도달 불가: 경고 메시지 + 조정 안내

## 데이터 흐름

```
사이드바 입력값
    → calculator.simulate_assets()  → 연도별 시뮬레이션 데이터
    → calculator.find_fire_year()   → 은퇴 가능 시점
    → charts.create_asset_chart()   → Plotly Figure
    → app.py에서 metric + chart + dataframe 렌더링
```

Streamlit의 자동 rerun으로 입력 변경 시 즉시 반영.

## 의존성

```
streamlit>=1.30
plotly>=5.18
pandas>=2.0
```

## 배포

- GitHub 레포에 푸시
- Streamlit Community Cloud에서 레포 연결
- `app.py`를 메인 파일로 지정
- 무료 호스팅, 자동 배포
