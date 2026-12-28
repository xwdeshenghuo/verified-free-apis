#!/usr/bin/env python3
"""Generate free-quota table in README between markers.
Honest boundary: only labels expired (>expires_at) / stale (>14d since verified_at).
Never edits quota numbers; those change only by human editing data/free-quotas.json
after checking the official source."""
import json, os, sys
from datetime import date, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "free-quotas.json")
README = os.path.join(ROOT, "README.md")
BEGIN, END = "<!-- BEGIN FREE-QUOTAS -->", "<!-- END FREE-QUOTAS -->"
STALE_DAYS = 14

def parse(d):
    try: return datetime.strptime(str(d)[:10], "%Y-%m-%d").date()
    except Exception: return None

def label(e, today):
    exp, ver = parse(e.get("expires_at")), parse(e.get("verified_at"))
    if e.get("status") in ("retired", "dead") or "退役" in str(e.get("conditions","")): return "已失效"
    if e.get("status") in ("http_error", "unreachable"): return "待复核"
    if exp and exp < today: return "已失效"
    if ver and (today - ver).days > STALE_DAYS: return "待复核"
    if not ver: return "待复核"
    return "有效"

def esc(s): return str(s if s is not None else "unknown").replace("|", "\\|").replace("\n", " ")

def main():
    today = parse(sys.argv[1]) if len(sys.argv) > 1 else date.today()
    entries = json.load(open(DATA, encoding="utf-8"))["entries"]
    rows, counts = [], {}
    for e in entries:
        lab = label(e, today); counts[lab] = counts.get(lab, 0) + 1
        rows.append(f"| {esc(e['name'])} | {esc(e['quota'])} | {esc(e['conditions'])} | "
                    f"{esc(e['verified_at'])} | {esc(e.get('expires_at') or '—')} | {lab} | [来源]({esc(e['source_url'])}) |")
    block = "\n".join([
        BEGIN,
        f"## 免费额度清单（自动生成，{today.isoformat()}）",
        "",
        f"共 {len(entries)} 条：有效 {counts.get('有效',0)}、待复核 {counts.get('待复核',0)}、已失效 {counts.get('已失效',0)}。"
        "自动化只标失效/待复核，不改额度数字；额度以官方来源为准。",
        "",
        "| 名称 | 免费额度 | 条件 | 核验日 | 到期日 | 状态 | 来源 |",
        "|---|---|---|---|---|---|---|",
        *rows, "", END])
    text = open(README, encoding="utf-8").read()
    if BEGIN in text and END in text:
        text = text[:text.index(BEGIN)] + block + text[text.index(END)+len(END):]
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    open(README, "w", encoding="utf-8").write(text)
    print(f"entries={len(entries)} counts={counts} date={today}")

if __name__ == "__main__":
    main()
