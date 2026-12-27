#!/usr/bin/env python3
"""探活：对每条资源的官网做一次公开 HTTP GET。
纪律：间隔≥2秒、遵守 robots.txt（* 组 Disallow）、不绕登录、不打 API 接口、
只读公开页面。输出 status.json，并回写 data.json 的 probe_status/last_verified。"""
import json, re, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
UA = "free-resource-db-probe/0.1 (+https://github.com/; public page check, 1 req/2s)"
KEYWORDS = ["free", "免费", "pricing", "额度", "quota", "trial", "试用"]

def robots_allows(url):
    p = urlparse(url)
    try:
        req = urllib.request.Request(f"{p.scheme}://{p.netloc}/robots.txt",
                                     headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=8) as r:
            txt = r.read(20000).decode("utf-8", "ignore")
    except Exception:
        return True  # 无 robots 或取不到，按允许处理（仍限速）
    agent = None
    for line in txt.splitlines():
        line = line.split("#")[0].strip()
        if line.lower().startswith("user-agent:"):
            agent = line.split(":", 1)[1].strip()
        elif agent == "*" and line.lower().startswith("disallow:"):
            path = line.split(":", 1)[1].strip()
            if path and (p.path or "/").startswith(path):
                return False
    return True

def probe(url):
    if not robots_allows(url):
        return {"status": "blocked_by_robots", "http_code": None,
                "response_ms": None, "free_keyword_found": None}
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            body = r.read(300000).decode("utf-8", "ignore").lower()
            return {"status": "alive", "http_code": r.status,
                    "response_ms": int((time.time() - t0) * 1000),
                    "free_keyword_found": any(k in body for k in KEYWORDS)}
    except urllib.error.HTTPError as e:
        return {"status": "http_error", "http_code": e.code,
                "response_ms": int((time.time() - t0) * 1000),
                "free_keyword_found": None}
    except Exception as e:
        return {"status": "unreachable", "http_code": None,
                "response_ms": int((time.time() - t0) * 1000),
                "free_keyword_found": None, "error": type(e).__name__}

def main():
    data = json.loads((ROOT / "data.json").read_text())
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    results = {}
    for e in data["entries"]:
        r = probe(e["site_url"])
        r["checked_at"] = now
        results[e["id"]] = r
        e["probe_status"] = r["status"]
        e["last_verified"] = now[:10]
        print(e["name"], r["status"], r["http_code"], r["response_ms"], "ms")
        time.sleep(2.1)
    (ROOT / "status.json").write_text(json.dumps(
        {"checked_at": now, "results": results}, ensure_ascii=False, indent=1))
    (ROOT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    alive = sum(1 for r in results.values() if r["status"] == "alive")
    print(f"alive {alive}/{len(results)}")

if __name__ == "__main__":
    main()
