"""한국은행 ECOS 오픈 API. 키는 바탕화면 .env의 ECOS_API_KEY, 출력에 남기지 않는다."""
import re, time, pathlib, requests
ENV = pathlib.Path(__file__).resolve().parents[2] / ".env"
def key():
    for line in ENV.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r'\s*ECOS_API_KEY\s*=\s*"?([^"\s]+)', line)
        if m: return m.group(1)
    raise SystemExit("ECOS_API_KEY not found")
def call(service, *path):
    url = f"https://ecos.bok.or.kr/api/{service}/{key()}/json/kr/" + "/".join(str(p) for p in path)
    last = ""
    for i in range(3):
        try: return requests.get(url, timeout=30).json()
        except Exception as e: last = type(e).__name__; time.sleep(2)
    raise RuntimeError(f"{service} failed: {last}")
