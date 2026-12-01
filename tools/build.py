"""把 src/ 的四個片段和 data/ 的 JSON 組成一個 index.html

用法：python3 tools/build.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DATA = ROOT / "src", ROOT / "data"

def embed(name):
    # JSON 直接放進 <script>，每個 < 都要寫成 < 才不會提早結束標籤
    return json.dumps(json.loads((DATA / name).read_text("utf-8")), ensure_ascii=False).replace("<", "\\u003c")

head = (SRC / "head.part").read_text("utf-8")
body = (SRC / "body.part").read_text("utf-8").replace("__HERO__", (SRC / "hero.part").read_text("utf-8"))
script = (SRC / "script.part").read_text("utf-8").replace("__NEWS__", embed("news.json")).replace("__SEED__", embed("seed.json"))
(ROOT / "index.html").write_text(head + body + script, "utf-8")
print("index.html built,", (ROOT / "index.html").stat().st_size // 1024, "KB")
