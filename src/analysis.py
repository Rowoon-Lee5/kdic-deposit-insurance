"""ANALYSIS_PLAN.md 그대로 실행. 결과: results/main.txt, figures/*.png"""
import numpy as np, pandas as pd, pathlib, statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Malgun Gothic"; plt.rcParams["axes.unicode_minus"] = False
ROOT = pathlib.Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/processed/panel.csv", dtype={"finance_cd": str})
df["q"] = pd.PeriodIndex(df["q"], freq="Q"); df = df.sort_values(["finance_cd", "q"])
BASE, ANN, TRN = pd.Period("2025Q1"), pd.Period("2025Q2"), pd.Period("2025Q3")
z = lambda s: (s - s.mean()) / s.std()
b = df[df.q == BASE].set_index("finance_cd")
risk = pd.DataFrame({"risk": (z(-b.bis) + z(b.npl) + z(b.delinq)) / 3, "r_bis": z(-b.bis), "r_npl": z(b.npl), "r_del": z(b.delinq),
                     "cr0": b.cr_share, "assets0": b.assets})
risk["r_top"] = (risk.risk >= risk.risk.quantile(2/3)).astype(float)
df = df.join(risk, on="finance_cd")
df["ann"] = (df.q == ANN).astype(float); df["trn"] = (df.q == TRN).astype(float); df["post"] = (df.q > TRN).astype(float)
df["lnA_l"] = np.log(df.groupby("finance_cd").assets.shift())
df["qs"] = df.q.astype(str)
df = df[df.q >= pd.Period("2019Q2")]
out = []
def W(*a): out.append(" ".join(str(x) for x in a))

def wild_p(data, y, rv, extra, param, reps=999, seed=0):
    """wild cluster bootstrap-t (Rademacher, 귀무가설 부과) p값"""
    rhs = f"{rv}:ann + {rv}:trn + {rv}:post" + extra + " + C(finance_cd) + C(qs)"
    full = smf.ols(f"{y} ~ {rhs}", data).fit(cov_type="cluster", cov_kwds={"groups": data.finance_cd})
    t0 = full.tvalues[param]
    rest = smf.ols(f"{y} ~ {rhs.replace(f'{rv}:post + ', '').replace(f' + {rv}:post', '')}", data).fit()
    X = full.model.exog; names = full.model.exog_names; j = names.index(param)
    cl = data.loc[full.model.data.row_labels, "finance_cd"].values; ucl, idx = np.unique(cl, return_inverse=True)
    yhat, e = rest.fittedvalues.values, rest.resid.values
    XtXi = np.linalg.pinv(X.T @ X); rng = np.random.default_rng(seed); ts = []
    for _ in range(reps):
        w = rng.choice([-1.0, 1.0], len(ucl))[idx]; yb = yhat + e * w
        bb = XtXi @ X.T @ yb; ub = yb - X @ bb
        S = np.zeros((X.shape[1], X.shape[1]))
        for g in range(len(ucl)):
            m = idx == g; s = X[m].T @ ub[m]; S += np.outer(s, s)
        G = len(ucl); n, k = X.shape; c = G / (G - 1) * (n - 1) / (n - k)
        V = c * XtXi @ S @ XtXi; ts.append(bb[j] / np.sqrt(V[j, j]))
    return full, float(np.mean(np.abs(ts) >= abs(t0)))

def did(data, y, rv="risk", label="", boot=False):
    extra = " + lnA_l + cr0:ann + cr0:trn + cr0:post"
    d = data.dropna(subset=[y, rv, "lnA_l", "cr0"])
    if boot: m, p = wild_p(d, y, rv, extra, f"{rv}:post")
    else:
        m = smf.ols(f"{y} ~ {rv}:ann + {rv}:trn + {rv}:post{extra} + C(finance_cd) + C(qs)", d).fit(cov_type="cluster", cov_kwds={"groups": d.finance_cd}); p = None
    k = f"{rv}:post"
    W(f"{label:<34} β(Post)={m.params[k]:7.3f}  SE={m.bse[k]:6.3f}  p={m.pvalues[k]:.3f}" + (f"  wild p={p:.3f}" if p is not None else "") + f"  n={int(m.nobs)}")
    return m

W("=== 0. 출발점: 상향 전 예금자 규율 (2019Q2~2025Q1, 분기 효과, 회사 군집) ===")
for c in ["bis", "npl", "delinq"]: df[f"z_{c}_l"] = df.groupby("qs")[c].transform(z); df[f"z_{c}_l"] = df.groupby("finance_cd")[f"z_{c}_l"].shift()
df["risk_l"] = (-df.z_bis_l + df.z_npl_l + df.z_delinq_l) / 3
pre = df[df.q <= BASE].dropna(subset=["dep_growth", "risk_l", "rate_paid"])
for y in ["dep_growth", "rate_paid"]:
    m = smf.ols(f"{y} ~ risk_l + C(qs)", pre).fit(cov_type="cluster", cov_kwds={"groups": pre.finance_cd})
    W(f"{y:<12} 전 분기 위험 점수 계수 = {m.params['risk_l']:.3f} (SE {m.bse['risk_l']:.3f}, p={m.pvalues['risk_l']:.3f})")

W("\n=== 1. 본 분석: 이중차분 (회사·분기 효과, 통제 포함) ===")
main = {}
for y, lab in [("dep_growth", "가설1 예금 증가율(분기 %)"), ("rate_paid", "가설2 실제 지급 금리(연 %)")]:
    main[y] = did(df, y, label=lab, boot=True)
    W(f"    최소 검출 효과(±) ≈ {2.8 * main[y].bse['risk:post']:.3f}")
for y, lab in [("re_share", "가설3 부동산 담보 대출 비중(%)"), ("cr_share", "가설3 건설·부동산업 대출 비중(%)")]:
    did(df, y, label=lab)

W("\n=== 2. 위험 기준 바꾸기 ===")
for rv in ["r_bis", "r_npl", "r_del", "r_top"]:
    for y in ["dep_growth", "rate_paid"]: did(df, y, rv=rv, label=f"{rv} / {y}")

W("\n=== 3. 기간·표본 바꾸기 ===")
top5 = risk.assets0.nlargest(5).index; topcr = risk.cr0.nlargest(10).index
for name, d in [("2022Q1부터", df[df.q >= pd.Period("2022Q1")]), ("2023Q1부터", df[df.q >= pd.Period("2023Q1")]),
                ("자산 상위 5곳 제외", df[~df.finance_cd.isin(top5)]), ("건설·부동산 대출 상위 10곳 제외", df[~df.finance_cd.isin(topcr)])]:
    for y in ["dep_growth", "rate_paid"]: did(d, y, label=f"{name} / {y}")

W("\n=== 4. 가짜 시점 (그 앞 자료만, Post=가짜 시점 이후 3분기, 예고·전환기 없음) ===")
for fake in ["2023Q3", "2024Q3"]:
    f = pd.Period(fake); d = df[(df.q <= f + 2)].copy()
    rb = d[d.q == f - 3].set_index("finance_cd"); rr = (z(-rb.bis) + z(rb.npl) + z(rb.delinq)) / 3
    d["fr"] = d.finance_cd.map(rr); d["fp"] = (d.q >= f).astype(float)
    d = d.dropna(subset=["fr", "lnA_l"])
    for y in ["dep_growth", "rate_paid"]:
        m = smf.ols(f"{y} ~ fr:fp + lnA_l + C(finance_cd) + C(qs)", d.dropna(subset=[y])).fit(cov_type="cluster", cov_kwds={"groups": d.dropna(subset=[y]).finance_cd})
        W(f"가짜 {fake} / {y:<11} β={m.params['fr:fp']:7.3f} SE={m.bse['fr:fp']:.3f} p={m.pvalues['fr:fp']:.3f}")

W("\n=== 5. 가설4: 자산 상위 5곳(2025Q1 기준) 예금 점유율 ===")
sh = df.groupby("qs").apply(lambda g: 100 * g[g.finance_cd.isin(top5)].dep.sum() / g.dep.sum(), include_groups=False)
W(sh.loc[["2024Q1","2024Q3","2025Q1","2025Q2","2025Q3","2025Q4","2026Q1","2026Q2"]].round(2).to_string())

# 분기별 그림
qs = sorted(df.qs.unique()); keep = [q for q in qs if q >= "2022Q1" and q != "2025Q1"]
for y, ttl, unit in [("dep_growth", "위험 점수 1 높은 저축은행의 분기 예금 증가율 차이", "%p"), ("rate_paid", "위험 점수 1 높은 저축은행의 실제 지급 금리 차이", "%p")]:
    d = df[df.q >= pd.Period("2022Q1")].dropna(subset=[y, "lnA_l", "risk"]).copy()
    for q in keep: d[f"E{q}"] = d.risk * (d.qs == q)
    f = f"{y} ~ " + " + ".join(f"E{q}" for q in keep) + " + lnA_l + C(finance_cd) + C(qs)"
    m = smf.ols(f, d).fit(cov_type="cluster", cov_kwds={"groups": d.finance_cd})
    xs = keep[:keep.index("2024Q4")+1] + ["2025Q1"] + keep[keep.index("2024Q4")+1:]
    co = [0 if q == "2025Q1" else m.params[f"E{q}"] for q in xs]; se = [0 if q == "2025Q1" else m.bse[f"E{q}"] for q in xs]
    pd.DataFrame({"q": xs, "coef": co, "se": se}).to_csv(ROOT / f"results/event_{y}.csv", index=False)
    fig, ax = plt.subplots(figsize=(9, 4.2)); x = np.arange(len(xs))
    ax.axhline(0, color="#888", lw=0.8); ax.axvspan(xs.index("2025Q2") - .5, xs.index("2025Q3") + .5, color="#f3e9c6", lw=0, label="예고·전환기")
    ax.axvspan(xs.index("2025Q4") - .5, len(xs) - .5, color="#dbe8f5", lw=0, label="상향 뒤")
    ax.errorbar(x, co, yerr=1.96 * np.array(se), fmt="o", color="#1f4e79", ecolor="#7a9cc0", capsize=3, ms=5)
    ax.set_xticks(x); ax.set_xticklabels(xs, rotation=45, fontsize=8); ax.set_ylabel(unit); ax.set_title(ttl + " (기준 2025Q1, 95% 신뢰구간)", fontsize=10)
    ax.legend(fontsize=8, loc="best", frameon=False); fig.tight_layout(); fig.savefig(ROOT / f"figures/event_{y}.png", dpi=160); plt.close(fig)
(ROOT / "results/main.txt").write_text("\n".join(out), encoding="utf-8"); print("done")
