"""변경 기록 2026-11-12: 회사별 선형 추세(상향 전 자료로 추정)를 뺀 뒤 이중차분."""
import numpy as np, pandas as pd, pathlib, statsmodels.formula.api as smf
ROOT = pathlib.Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/processed/panel.csv", dtype={"finance_cd": str}); df["q"] = pd.PeriodIndex(df["q"], freq="Q")
z = lambda s: (s - s.mean()) / s.std()
b = df[df.q == pd.Period("2025Q1")].set_index("finance_cd")
df["risk"] = df.finance_cd.map((z(-b.bis) + z(b.npl) + z(b.delinq)) / 3)
df["t"] = df.q.map(lambda p: p.ordinal); df["qs"] = df.q.astype(str)
df["post"] = (df.q > pd.Period("2025Q3")).astype(float); df["ann"] = (df.q == pd.Period("2025Q2")).astype(float); df["trn"] = (df.q == pd.Period("2025Q3")).astype(float)
df = df[df.q >= pd.Period("2019Q2")]
out = []
for y in ["dep_growth", "rate_paid"]:
    d = df.dropna(subset=[y]).copy()
    pre = d[d.q <= pd.Period("2025Q1")]
    tr = smf.ols(f"{y} ~ C(qs) + C(finance_cd) + C(finance_cd):t - 1", pre).fit()
    # 회사별 추세 기울기만 꺼내 전 기간에 연장해 뺌
    slope = {k.split("[")[1].split("]")[0].replace("T.", ""): v for k, v in tr.params.items() if k.endswith(":t")}
    d["detr"] = d[y] - d.finance_cd.map(slope).fillna(0) * d.t
    m = smf.ols("detr ~ risk:ann + risk:trn + risk:post + C(finance_cd) + C(qs)", d).fit(cov_type="cluster", cov_kwds={"groups": d.finance_cd})
    out.append(f"{y:<11} 추세 제거 후 β(Post)={m.params['risk:post']:.3f} SE={m.bse['risk:post']:.3f} p={m.pvalues['risk:post']:.3f}  최소 검출 효과≈{2.8*m.bse['risk:post']:.3f}")
(ROOT / "results/trend_check.txt").write_text("\n".join(out), encoding="utf-8"); print("\n".join(out))
