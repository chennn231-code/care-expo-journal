"""把 src/ 的四個片段和 data/ 的 JSON 組成一個 index.html

用法：python3 tools/build.py
"""
import datetime, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jsonld import jsonld

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DATA = ROOT / "src", ROOT / "data"

def embed(name):
    # JSON 直接放進 <script>，每個 < 都要寫成 < 才不會提早結束標籤
    return json.dumps(json.loads((DATA / name).read_text("utf-8")), ensure_ascii=False).replace("<", "\\u003c")

today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")
seed = json.loads((DATA / "seed.json").read_text("utf-8"))
# 給 Google 的結構化資料：網站資訊加上即將舉行的展覽（schema.org Event）
head = (SRC / "head.part").read_text("utf-8").replace("__JSONLD__", jsonld(seed, today))
body = (SRC / "body.part").read_text("utf-8").replace("__HERO__", (SRC / "hero.part").read_text("utf-8"))
script = (SRC / "script.part").read_text("utf-8").replace("__NEWS__", embed("news.json")).replace("__SEED__", embed("seed.json"))
(ROOT / "index.html").write_text(head + body + script, "utf-8")
# sitemap 的最後更新日跟著資料走
(ROOT / "sitemap.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://chennn231-code.github.io/care-expo-journal/</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>
</urlset>
""", "utf-8")
print("index.html built,", (ROOT / "index.html").stat().st_size // 1024, "KB")
