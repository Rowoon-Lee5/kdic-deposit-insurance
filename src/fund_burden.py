"""8장: 위험 무리별 예금 × 보호 비율 × 부실 확률 × 손실률. 부실 확률·보호 비율은 시나리오 가정이다."""
import pandas as pd, numpy as np, pathlib, itertools
ROOT = pathlib.Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/processed/panel.csv", dtype={"finance_cd": str})
z = lambda s: (s - s.mean()) / s.std()
b = df[df.q == "2025Q1"].set_index("finance_cd")
risk = (z(-b.bis) + z(b.npl) + z(b.delinq)) / 3
grp = pd.qcut(risk, 3, labels=["튼튼", "중간", "위험"])
df["grp"] = df.finance_cd.map(grp)
LAST = df.q.max()
dep = df[df.q.isin(["2025Q1", LAST])].pivot_table(index="grp", columns="q", values="dep", aggfunc="sum", observed=True) / 1e12
dep.loc["합계"] = dep.sum()
share = 100 * dep.div(dep.loc["합계"], axis=1)
LGD = 0.456   # 2011~2015 저축은행 31곳 정리: 지원 27.17조 중 미회수 12.39조 (이투데이 2026-10)
PD = {"평시": [0.001, 0.003, 0.01], "스트레스": [0.005, 0.015, 0.05], "2011년형 위기": [0.02, 0.08, 0.30]}
C_PRE = 0.893  # 보호 한도 이내 예금 비율, 상향 전 (예보 발표 2017년 말 초과분 10.7%)
out = ["위험 무리별 예금(조 원)", dep.round(2).to_string(), "", "예금 점유율(%)", share.round(1).to_string(), ""]
rows = []
for name, pd_ in PD.items():
    pdv = pd.Series(pd_, index=["튼튼", "중간", "위험"])
    el_pre = (dep.loc[pdv.index, "2025Q1"] * C_PRE * pdv * LGD).sum()
    for c_post in [0.95, 0.98]:
        el_post = (dep.loc[pdv.index, LAST] * c_post * pdv * LGD).sum()
        el_mix = (dep.loc["합계", LAST] * share.loc[pdv.index, "2025Q1"] / 100 * c_post * pdv * LGD).sum()  # 무리별 비중을 상향 전으로 고정
        rows.append([name, c_post, el_pre * 1e4, el_post * 1e4, 100 * (el_post / el_pre - 1), (el_post - el_mix) * 1e4])
t = pd.DataFrame(rows, columns=["시나리오", "상향 뒤 보호 비율", "상향 전 예상 손실(억/년)", "상향 뒤 예상 손실(억/년)", "변화(%)", "그중 무리 간 예금 이동 몫(억)"])
out += [f"손실률 {LGD:.1%}, 상향 전 보호 비율 {C_PRE:.1%}", t.round(1).to_string(index=False), "",
        f"참고: 2025년 저축은행 예금보험료 합계(손익계산서) {df[df.q=='2025Q4'].dip_cum.sum()/1e8:,.0f}억 원"]
(ROOT / "results/fund_burden.txt").write_text("\n".join(out), encoding="utf-8"); print("\n".join(out))
