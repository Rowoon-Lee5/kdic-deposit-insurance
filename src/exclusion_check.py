import numpy as np, pandas as pd, pathlib, statsmodels.formula.api as smf
ROOT = pathlib.Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/processed/panel.csv", dtype={"finance_cd": str}); df["q"] = pd.PeriodIndex(df["q"], freq="Q")
z = lambda s: (s - s.mean()) / s.std()
b = df[df.q == pd.Period("2025Q1")].set_index("finance_cd")
df["risk"] = df.finance_cd.map((z(-b.bis) + z(b.npl) + z(b.delinq)) / 3); df["cr0"] = df.finance_cd.map(b.cr_share)
df["ann"] = (df.q == pd.Period("2025Q2")).astype(float); df["trn"] = (df.q == pd.Period("2025Q3")).astype(float); df["post"] = (df.q > pd.Period("2025Q3")).astype(float)
df["lnA_l"] = np.log(df.groupby("finance_cd").assets.shift()); df["qs"] = df.q.astype(str); df = df[df.q >= pd.Period("2019Q2")]
sup = df[df.finance_nm.str.contains("안국|라온|상상인플러스")].finance_cd.unique()
jump = df[df.dep_growth.abs() > 25].finance_cd.unique()
out = [f"감독 조치 회사: {sorted(df[df.finance_cd.isin(sup)].finance_nm.unique())}", f"급변 회사: {sorted(df[df.finance_cd.isin(jump)].finance_nm.unique())}"]
for name, d in [("감독 조치 3곳 제외", df[~df.finance_cd.isin(sup)]), ("예금 급변 6곳 제외", df[~df.finance_cd.isin(jump)]), ("둘 다 제외", df[~df.finance_cd.isin(np.r_[sup, jump])])]:
    for y in ["dep_growth", "rate_paid"]:
        dd = d.dropna(subset=[y, "lnA_l", "risk", "cr0"])
        m = smf.ols(f"{y} ~ risk:ann + risk:trn + risk:post + lnA_l + cr0:ann + cr0:trn + cr0:post + C(finance_cd) + C(qs)", dd).fit(cov_type="cluster", cov_kwds={"groups": dd.finance_cd})
        out.append(f"{name} / {y:<11} β(Post)={m.params['risk:post']:.3f} SE={m.bse['risk:post']:.3f} p={m.pvalues['risk:post']:.3f} 회사 {dd.finance_cd.nunique()}곳")
(ROOT / "results/exclusion_check.txt").write_text("\n".join(out), encoding="utf-8")
