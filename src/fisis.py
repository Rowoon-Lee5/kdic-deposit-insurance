"""금융통계정보시스템 오픈 API 호출. 인증키는 바탕화면 .env에서만 읽고, 어떤 출력에도 남기지 않는다."""
import re, time, pathlib, requests
ENV = pathlib.Path(__file__).resolve().parents[2] / ".env"
_KEY = None
def key():
    global _KEY
    if _KEY is None:
        for line in ENV.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r'\s*FISIS_API_KEY\s*=\s*"?([^"\s]+)', line)
            if m: _KEY = m.group(1); break
        else: raise SystemExit("FISIS_API_KEY not found in .env")
    return _KEY
BASE = "https://fisis.fss.or.kr/openapi/"
class FisisError(Exception): pass
def call(service, **params):
    q = {"auth": key(), "lang": "kr", **params}
    last = ""
    for i in range(4):
        try:
            r = requests.get(BASE + service + ".json", params=q, timeout=30)
            return r.json()["result"]
        except Exception as e:
            last = type(e).__name__ + ": " + str(e).replace(key(), "***")
            time.sleep(2 * (i + 1))
    raise FisisError(f"{service} failed: {last}") from None
