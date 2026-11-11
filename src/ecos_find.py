import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import ecos
ROOT = pathlib.Path(__file__).resolve().parents[1]
r = ecos.call("StatisticTableList", 1, 10000)
rows = r.get("StatisticTableList", {}).get("row", [])
hits = [x for x in rows if any(k in (x.get("STAT_NAME") or "") for k in ["저축은행", "상호저축", "비은행", "예금보호", "규모별"])]
(ROOT / "data/raw/ecos_tables.json").write_text(json.dumps(hits, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(rows), len(hits))
