"""把 src/ 的四個片段和 data/ 的 JSON 組成一個 index.html

用法：python3 tools/build.py
"""
import datetime, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jsonld import jsonld
from pages import build_pages, build_ics, build_404, BASE

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DATA = ROOT / "src", ROOT / "data"

def embed(name):
    # JSON 直接放進 <script>，每個 < 都要寫成 < 才不會提早結束標籤
    return json.dumps(json.loads((DATA / name).read_text("utf-8")), ensure_ascii=False).replace("<", "\\u003c")

today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")
seed = json.loads((DATA / "seed.json").read_text("utf-8"))
# 給 Google 的結構化資料：網站資訊加上即將舉行的展覽（schema.org Event）
ALT = (f'<link rel="alternate" hreflang="zh-Hant" href="{BASE}">\n'
       f'<link rel="alternate" hreflang="en" href="{BASE}en/">\n'
       f'<link rel="alternate" hreflang="x-default" href="{BASE}">')
# 建置日期就是公開網站上顯示的「最近一次自動更新」
head = (SRC / "head.part").read_text("utf-8").replace("__JSONLD__", jsonld(seed, today)).replace("__BUILT__", today).replace("__ALT__", ALT)
body = (SRC / "body.part").read_text("utf-8").replace("__HERO__", (SRC / "hero.part").read_text("utf-8"))
script = (SRC / "script.part").read_text("utf-8").replace("__NEWS__", embed("news.json")).replace("__SEED__", embed("seed.json"))
page = head + body + script
(ROOT / "index.html").write_text(page, "utf-8")
# 英文版首頁與每個展覽的獨立頁
extra = build_pages(ROOT, seed, today, page)
# 可訂閱的展覽行事曆
build_ics(ROOT, seed, today)
# 找不到頁面時的引導頁
build_404(ROOT, seed, today)
# sitemap 的最後更新日跟著資料走
rows = [f"  <url><loc>{BASE}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>"]
rows += [f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>{'0.9' if u.endswith('/en/') else '0.7'}</priority></url>" for u in extra]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n", "utf-8")
print("pages:", len(extra))
print("index.html built,", (ROOT / "index.html").stat().st_size // 1024, "KB")
