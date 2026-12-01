"""發布前檢查：資料格式、來源網址、圖片檔案、全站句點

用法：python3 tools/check.py
有問題會列出來並以非 0 結束
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
errs = []
seed = json.loads((ROOT / "data/seed.json").read_text("utf-8"))
news = json.loads((ROOT / "data/news.json").read_text("utf-8"))
date = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CATS = {"assistive", "ltc", "tele", "smart"}

def texts(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from texts(v)
    elif isinstance(o, list):
        for v in o: yield from texts(v)

for e in seed:
    i = e.get("id", "?")
    for k in ("id", "name", "start", "end", "cats", "region"):
        if not e.get(k): errs.append(f"{i}: 缺少 {k}")
    if not (date.match(e.get("start", "")) and date.match(e.get("end", ""))): errs.append(f"{i}: 日期格式要是 YYYY-MM-DD")
    if set(e.get("cats", [])) - CATS: errs.append(f"{i}: cats 只能是 {sorted(CATS)}")
    if e.get("url") and not e["url"].startswith("https://"): errs.append(f"{i}: url 要是 https")
    for b in e.get("booths") or []:
        if not str(b.get("src", "")).startswith("https://"): errs.append(f"{i}: 攤位 {b.get('name')} 沒有 https 來源")
    for g in e.get("gallery") or []:
        if not (ROOT / g["src"]).exists(): errs.append(f"{i}: 找不到圖片 {g['src']}")
        if not g.get("credit"): errs.append(f"{i}: 圖片 {g['src']} 缺少 credit")
    for t in texts(e):
        if "。" in t: errs.append(f"{i}: 文字裡有句點「。」：{t[:30]}")

for n in news:
    if not str(n.get("src", "")).startswith("https://"): errs.append(f"news {n.get('id')}: 沒有 https 來源")
    if "。" in n.get("zh", ""): errs.append(f"news {n.get('id')}: 標題有句點")

html = (ROOT / "index.html")
if html.exists():
    h = html.read_text("utf-8")
    for p in sorted(set(re.findall(r"""(?:src|href)="(img/[^"?$]+)""", h))):
        if not (ROOT / p).exists(): errs.append(f"index.html 引用了不存在的 {p}")

print("\n".join(errs) if errs else "全部通過")
sys.exit(1 if errs else 0)
