"""분석용 패널: 회사 × 분기 한 행. 금액은 원, 비율은 % (금감원 표 그대로)."""
import pandas as pd, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; P = ROOT / "data" / "processed"
def pick(t, acc, col):
    df = pd.read_csv(P / f"long_{t}.csv", dtype={"finance_cd": str, "base_month": str, "account_cd": str})
    s = df[(df.account_cd == acc) & (df.column == col)]
    return s.set_index(["finance_cd", "base_month"])["value"]
SPEC = {  # 변수: (표, 항목코드, 열)
    "dep":        ("SE028", "A1", "금액"),     # 예수금
    "dep_term":   ("SE028", "A14", "금액"),    # 정기예금
    "int_dep_q":  ("SE014", "A21", "당분기"),  # 예수금 이자(분기)
    "int_term_q": ("SE014", "A215", "당분기"), # 정기예금 이자(분기)
    "dep_indiv":  ("SE031", "A", "구좌,금액"),  # 개인 예수금(이 표는 금액 열 하나뿐)
    "dep_total31":("SE031", "D", "구좌,금액"),
    "bis":        ("SE018", "A", "금액"),      # BIS 자기자본비율(%)
    "npl":        ("SE008", "A4", "값"),       # 고정이하여신비율(%)
    "delinq":     ("SE019", "C", "금액"),      # 연체율(%)
    "loan_total": ("SE021", "E", "금액"),
    "loan_re":    ("SE021", "A2", "금액"),     # 부동산 담보 대출
    "loan_constr":("SE036", "A2", "금액"),     # 건설업 대출
    "loan_realty":("SE036", "A6", "금액"),     # 부동산업 대출
    "assets":     ("SE003", "A", "금액"),
    "equity":     ("SE004", "A2", "금액"),
    "dip_q":      ("SE006", "B35", "당분기"),  # 예금보험료(분기)
    "dip_cum":    ("SE006", "B35", "누계"),
    "ni_q":       ("SE006", "K", "당분기"),    # 당기순이익(분기)
}
panel = pd.concat({k: pick(*v) for k, v in SPEC.items()}, axis=1).reset_index()
names = pd.read_csv(P / "long_SE028.csv", dtype={"finance_cd": str}).groupby("finance_cd").finance_nm.last()
panel.insert(1, "finance_nm", panel.finance_cd.map(names))
panel["q"] = pd.PeriodIndex(pd.to_datetime(panel.base_month, format="%Y%m"), freq="Q")
panel = panel.sort_values(["finance_cd", "q"]).reset_index(drop=True)
g = panel.groupby("finance_cd")
panel["dep_avg"] = (panel.dep + g.dep.shift()) / 2
panel["term_avg"] = (panel.dep_term + g.dep_term.shift()) / 2
panel["rate_paid"] = 400 * panel.int_dep_q / panel.dep_avg          # 실제 지급 금리(연 %)
panel["rate_term"] = 400 * panel.int_term_q / panel.term_avg
panel["dep_growth"] = 100 * np.log(panel.dep / g.dep.shift())        # 분기 예금 증가율(로그 %)
panel["indiv_share"] = 100 * panel.dep_indiv / panel.dep_total31
panel["re_share"] = 100 * panel.loan_re / panel.loan_total
panel["cr_share"] = 100 * (panel.loan_constr.fillna(0) + panel.loan_realty.fillna(0)) / panel.loan_total
panel.to_csv(P / "panel.csv", index=False, encoding="utf-8-sig")
# 확인용 요약
agg = panel.groupby("q").agg(n=("dep", "count"), dep_조원=("dep", lambda s: s.sum() / 1e12),
    rate_paid_med=("rate_paid", "median"), bis_med=("bis", "median"), npl_med=("npl", "median"),
    delinq_med=("delinq", "median"), dip_q_억=("dip_q", lambda s: s.sum() / 1e8), dip_cum_억=("dip_cum", lambda s: s.sum() / 1e8))
lines = [agg.round(2).to_string(), "",
         "결측 비율(%):", (100 * panel[list(SPEC) + ["rate_paid"]].isna().mean()).round(1).to_string(), "",
         "rate_paid 분포:", panel.rate_paid.describe().round(2).to_string()]
(P / "panel_check.txt").write_text("\n".join(lines), encoding="utf-8")
print("rows", len(panel))
