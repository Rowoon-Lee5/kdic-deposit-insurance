import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import ecos
ROOT = pathlib.Path(__file__).resolve().parents[1]
out = {}
for code in ["105Y001", "111Y007"]:
    r = ecos.call("StatisticItemList", 1, 2000, code)
    out[code] = [(x.get("GRP_NAME"), x.get("ITEM_CODE"), x.get("ITEM_NAME"), x.get("START_TIME"), x.get("END_TIME")) for x in r.get("StatisticItemList", {}).get("row", [])]
(ROOT / "data/raw/ecos_items.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
