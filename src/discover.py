import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import fisis
out = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
co = fisis.call("companySearch", partDiv="E")
(out / "companies.json").write_text(json.dumps(co, ensure_ascii=False, indent=1), encoding="utf-8")
lst = fisis.call("statisticsListSearch", lrgDiv="E")
(out / "stat_list.json").write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding="utf-8")
print("done", co.get("err_cd"), lst.get("err_cd"), lst.get("err_msg"))
