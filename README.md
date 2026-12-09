# 예금보호 한도 상향과 저축은행 예금자 규율

2025년 9월 예금보호 한도 상향(5천만 → 1억 원) 뒤, 약한 저축은행이 예금·금리에서 덕을 봤는지 79곳 × 30분기 자료로 확인한다.

## 한 번에 갱신 (새 분기 자료가 나왔을 때)
PowerShell에서 이 폴더로 이동한 뒤 `powershell -ExecutionPolicy Bypass -File .\run_all.ps1 202609` (숫자는 마지막 분기 말 연월).
이미 받은 파일 중 그 연월까지 들어 있는 것은 건너뛴다. 2026년 9월 말 자료는 2026-12-26~31 공개 예정(금융통계정보시스템 공지).

## 다시 돌리는 순서 (Windows, 이 폴더에서)
1. 바탕화면 `.env`에 `FISIS_API_KEY=...` (금융통계정보시스템 비영리 인증키). 키는 어떤 출력에도 찍히지 않는다.
2. `python src/discover.py` → 회사·통계표 목록
3. `python src/collect.py` → data/raw (이미 받은 파일은 건너뜀, 약 15분)
4. `python src/to_long.py` → data/processed/long_*.csv
5. `python src/build_panel.py` → data/processed/panel.csv
6. `python src/analysis.py` → results/main.txt, figures/event_*.png
7. `python src/trend_check.py`, `python src/exclusion_check.py`, `python src/fund_burden.py`

## 분석 계획
`ANALYSIS_PLAN.md` — 결과를 보기 전에 고정. 지문(SHA-256)은 `data/plan_hash.txt`. 이후 바꾼 내용은 파일 끝 "변경 기록"에 이유와 함께.

## 결과 파일
- results/main.txt: 출발점, 본 분석, 기준·기간·표본 바꾸기, 가짜 시점, 큰 회사 점유율
- results/trend_check.txt: 회사별 추세 제거
- results/exclusion_check.txt: 감독 조치·예금 급변 회사 제외
- results/fund_burden.txt: 예상 손실 시나리오

## 주의
- data/raw, data/processed는 금감원 원자료다. 공개 저장소에 올리기 전에 재배포 조건을 확인한다.

## 자료 이용 조건
금융통계정보시스템 Open API 이용약관 제6조: 비상업적 목적으로만 이용, 결과를 왜곡하거나 오인하게 해서는 안 된다(2026-11-12 확인). 재배포에 대한 명시 조항이 없어 원자료(data/)는 저장소에 올리지 않는다. 위 순서대로 각자 인증키로 다시 받으면 된다.

## 보호 비율 자료
회사별 "보호 한도 초과 예금"은 공개되지 않는다. 한국은행 ECOS의 예금규모별 통계(105Y001)는 예금은행만 다루고 구간도 1억 원 이하부터라 저축은행에 쓸 수 없다(2026-11-12 확인). 손실 계산의 보호 비율은 가정값이다.
