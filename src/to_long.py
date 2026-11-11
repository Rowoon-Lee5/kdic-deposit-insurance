"""raw JSON → 표별 긴 형식 CSV (회사코드, 회사명, 분기, 항목코드, 항목명, 열, 값)."""
import json, pathlib, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]; RAW = ROOT / "data" / "raw"; OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
for d in sorted(p for p in RAW.iterdir() if p.is_dir()):
    rows = []
    for f in d.glob("*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        cols = {c["column_id"]: c["column_nm"] for c in r.get("description", [])}
        for x in r.get("list") or []:
            for cid, cnm in cols.items():
                v = (x.get(cid) or "").strip().replace(",", "")
                if v in ("", "-"): continue
                rows.append((x["finance_cd"], x["finance_nm"], x["base_month"], x["account_cd"], x["account_nm"], cnm, float(v)))
    df = pd.DataFrame(rows, columns=["finance_cd", "finance_nm", "base_month", "account_cd", "account_nm", "column", "value"])
    df.to_csv(OUT / f"long_{d.name}.csv", index=False, encoding="utf-8-sig")
    print(d.name, len(df), df.finance_cd.nunique(), "firms", df.base_month.min() if len(df) else "", df.base_month.max() if len(df) else "")
