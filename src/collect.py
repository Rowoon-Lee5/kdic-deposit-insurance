"""저축은행 회사별 분기 자료 수집. 표마다 data/raw/<표번호>/<회사코드>.json 으로 저장, 이미 있으면 건너뜀."""
import sys, json, time, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import fisis
ROOT = pathlib.Path(__file__).resolve().parents[1]; RAW = ROOT / "data" / "raw"
START = "201903"
END = sys.argv[1] if len(sys.argv) > 1 else "202606"   # 예: python src/collect.py 202609
FIRST = "SE028"   # 예수부채: 이 표에 자료가 있는 회사만 나머지를 받는다
OTHERS = ["SE003", "SE004", "SE006", "SE014", "SE031", "SE018", "SE008", "SE019", "SE021", "SE020", "SE036"]
log = open(ROOT / "data" / "collect_log.txt", "a", encoding="utf-8")
def L(msg): s = f"{datetime.datetime.now():%H:%M:%S} {msg}"; print(s, flush=True); log.write(s + "\n"); log.flush()
def get(list_no, cd):
    d = RAW / list_no; d.mkdir(parents=True, exist_ok=True); f = d / f"{cd}.json"
    if f.exists():
        old = json.loads(f.read_text(encoding="utf-8"))
        if max((x["base_month"] for x in old.get("list") or []), default="") >= END or not old.get("list") and list_no != FIRST:
            return old
    r = fisis.call("statisticsInfoSearch", financeCd=cd, listNo=list_no, term="Q", startBaseMm=START, endBaseMm=END)
    if r.get("err_cd") not in ("000",):
        if r.get("err_cd") == "020": L("일일 허용 횟수 초과, 중단"); sys.exit(2)
        L(f"{list_no} {cd} err {r.get('err_cd')} {r.get('err_msg')}")
    f.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8"); time.sleep(0.15)
    return r
cos = json.loads((RAW / "companies.json").read_text(encoding="utf-8"))["list"]
active = []
for i, c in enumerate(cos, 1):
    r = get(FIRST, c["finance_cd"])
    if r.get("list"): active.append(c)
    if i % 25 == 0: L(f"{FIRST} {i}/{len(cos)} 자료 있는 회사 {len(active)}")
(RAW / "active_companies.json").write_text(json.dumps(active, ensure_ascii=False, indent=1), encoding="utf-8")
L(f"{FIRST} 완료: 2019년 이후 자료 있는 회사 {len(active)}곳")
for t in OTHERS:
    for c in active: get(t, c["finance_cd"])
    L(f"{t} 완료")
L("전체 완료")
