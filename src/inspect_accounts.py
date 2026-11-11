import pandas as pd, pathlib
P = pathlib.Path(__file__).resolve().parents[1] / "data" / "processed"
out = []
for t in ["SE028","SE014","SE031","SE018","SE008","SE019","SE021","SE020","SE036","SE003","SE004"]:
    df = pd.read_csv(P / f"long_{t}.csv", dtype={"finance_cd": str, "base_month": str})
    g = df.groupby(["account_cd","account_nm","column"]).size().reset_index()
    out.append(f"## {t}")
    out += [f"{r.account_cd}\t{r.account_nm}\t{r.column}" for r in g.itertuples()]
s = pd.read_csv(P / "long_SE006.csv", dtype={"finance_cd": str})
g = s[s.account_nm.str.contains("예 금 보 험 료|예금보험료|당기순이익|영업수익")].groupby(["account_cd","account_nm","column"]).size().reset_index()
out.append("## SE006 (일부)"); out += [f"{r.account_cd}\t{r.account_nm}\t{r.column}" for r in g.itertuples()]
(P / "accounts_summary.txt").write_text("\n".join(out), encoding="utf-8")
