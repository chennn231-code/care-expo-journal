"""每個展覽各自一頁（/e/<id>/），加上英文版首頁（/en/）

讓 Google 能把單一展覽當成一個網址收錄，分享到 LINE 或社群時也有自己的標題與說明
單展頁只放資料裡已附來源的內容，完整互動功能請回主站
"""
import datetime, html, json, shutil

BASE = "https://chennn231-code.github.io/care-expo-journal/"
KEEP_DAYS = 30
CAT = {"assistive": ("輔具", "Assistive tech"), "ltc": ("長照", "Long-term care"),
       "tele": ("遠距醫療", "Telehealth"), "smart": ("智慧醫療", "Smart healthcare")}
AUD = {"public": ("一般民眾可參觀", "Open to the public"), "pro": ("以專業人士為主", "Mainly for professionals")}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def visible(e, today):
    cut = (datetime.date.fromisoformat(today) - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    return e.get("end", "") >= cut


def dates(e):
    s, t = e["start"], e["end"]
    if e.get("tba"):
        return "展期待公布", "Dates to be announced"
    zh = f"{s[:4]}.{s[5:7]}.{s[8:]} – {t[5:7]}.{t[8:]}" if s[:4] == t[:4] else f"{s} – {t}"
    m = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    en = f"{m[int(s[5:7])-1]} {int(s[8:])} – {m[int(t[5:7])-1]} {int(t[8:])}, {t[:4]}"
    return zh, en


def items(lst):
    out = []
    for x in lst or []:
        if str(x.get("src", "")).startswith("https://"):
            out.append(x)
    return out


def event_ld(e):
    en = (e.get("i18n") or {}).get("en") or {}
    x = {"@context": "https://schema.org", "@type": "Event", "name": e["name"], "alternateName": en.get("name") or e.get("en"),
         "startDate": e["start"], "endDate": e["end"],
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
         "location": {"@type": "Place", "name": e.get("venue") or e.get("city"),
                      "address": {"@type": "PostalAddress", "addressLocality": en.get("city") or e.get("city"),
                                  "addressCountry": en.get("country") or e.get("country")}},
         "description": e.get("desc"), "url": BASE + f"e/{e['id']}/",
         "image": [BASE + g["src"] for g in (e.get("gallery") or [])][:1] or [BASE + "img/og.jpg"]}
    if not e.get("tba"):
        x["eventStatus"] = "https://schema.org/EventScheduled"
    if e.get("org"):
        x["organizer"] = {"@type": "Organization", "name": e["org"], **({"url": e["url"]} if e.get("url") else {})}
    return json.dumps({k: v for k, v in x.items() if v}, ensure_ascii=False).replace("<", "\\u003c")


CSS = """
:root{--wine:#4a0f16;--deep:#3b121b;--paper:#f9f8f6;--ink:#2d2526;--mute:#6e6264;--gold:#b89768;--line:rgba(74,15,22,.12)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 17px/1.85 "Noto Sans TC",system-ui,sans-serif}
a{color:var(--wine)}
header{background:var(--wine);color:#f5efea;padding:18px 24px;display:flex;align-items:center;gap:12px}
header a{color:#f5efea;text-decoration:none;display:flex;align-items:center;gap:12px;font:500 13px/1 Jost,sans-serif;letter-spacing:.22em}
header img{width:34px;height:34px}
main{max-width:760px;margin:0 auto;padding:40px 22px 72px}
.kick{font:500 12px/1 Jost,sans-serif;letter-spacing:.2em;color:#8a6a3c;text-transform:uppercase}
h1{font:500 clamp(28px,5vw,40px)/1.3 "Noto Serif TC",serif;color:var(--wine);margin:14px 0 6px}
.en{font:italic 400 20px/1.4 "Cormorant Garamond",serif;color:var(--mute);margin:0 0 22px}
.meta{display:grid;grid-template-columns:auto 1fr;gap:6px 18px;margin:0 0 26px;padding:18px 20px;border:1px solid var(--line);border-radius:14px;background:#fff}
.meta dt{color:var(--mute);font-size:14px}.meta dd{margin:0}
.tag{display:inline-block;font-size:13px;padding:3px 12px;border-radius:999px;border:1px solid var(--line);margin:0 6px 6px 0;color:var(--wine)}
.ended{background:var(--wine);color:#f5efea;border-color:var(--wine)}
figure{margin:0 0 26px;position:relative;border-radius:16px;overflow:hidden;aspect-ratio:16/9;background:#eee}
figure img{width:100%;height:100%;object-fit:cover;display:block}
figure.contain img{object-fit:contain;background:#fff}
figcaption{position:absolute;inset:auto 0 0 0;padding:40px 16px 12px;color:#f5efea;font-size:12px;background:linear-gradient(to top,rgba(73,16,21,.85),transparent 65%)}
h2{font:500 20px/1.4 "Noto Serif TC",serif;color:var(--wine);margin:34px 0 10px;padding-top:18px;border-top:1px solid var(--line)}
ul{padding-left:1.2em;margin:0}li{margin:0 0 8px}
.src{font-size:12px;color:var(--mute);margin-left:6px}
.sub{color:var(--mute);font-size:15px}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin:30px 0 0}
.btn{display:inline-flex;align-items:center;min-height:46px;padding:0 22px;border-radius:999px;background:var(--wine);color:#f5efea;text-decoration:none;font-size:15px}
.btn.o{background:transparent;color:var(--wine);border:1px solid var(--wine)}
footer{text-align:center;font-size:13px;color:var(--mute);padding:28px 20px 40px;border-top:1px solid var(--line)}
@media (prefers-color-scheme:dark){body{background:#24141a;color:#eadfdb}.meta{background:#2a171c}h1,h2,.tag,a{color:#d6bc94}.btn{background:#d6bc94;color:#24141a}.btn.o{background:transparent;color:#d6bc94;border-color:#d6bc94}}
"""


def show_page(e, today):
    en = (e.get("i18n") or {}).get("en") or {}
    reg, enreg = e.get("reg") or {}, en.get("reg") or {}
    dz, de = dates(e)
    ended = e.get("end", "") < today
    title = f"{e['name']}｜{dz}・{e.get('city','')}｜照護科技展覽誌"
    desc = (e.get("desc") or "")[:150]
    url = BASE + f"e/{e['id']}/"
    tags = "".join(f'<span class="tag">{esc(CAT[c][0])}</span>' for c in e.get("cats", []) if c in CAT)
    if reg.get("aud") in AUD:
        tags += f'<span class="tag">{esc(AUD[reg["aud"]][0])}</span>'
    if ended:
        tags = '<span class="tag ended">已結束</span>' + tags
    fig = ""
    g = (e.get("gallery") or [None])[0]
    if g and g.get("src"):
        cap = "・".join(x for x in [g.get("credit"), g.get("photoYear")] if x)
        fig = (f'<figure class="{"contain" if g.get("fit")=="contain" else ""}"><img src="../../{esc(g["src"])}" alt="{esc(g.get("alt"))}" loading="lazy">'
               f'<figcaption>{"來源：" + esc(cap) if cap else ""}</figcaption></figure>')
    rows = [("日期", dz + ("（展期以主辦單位公告為準）" if e.get("tba") else "")),
            ("地點", "・".join(x for x in [e.get("city"), e.get("country")] if x)),
            ("場館", e.get("venue")), ("主辦", e.get("org")),
            ("入場", reg.get("fee")), ("時間", reg.get("hours")), ("年齡", reg.get("age"))]
    meta = "".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in rows if v)
    sec = ""
    if reg.get("how"):
        bring = "、".join(reg.get("bring") or [])
        sec += f'<h2>怎麼入場</h2><p>{esc(reg["how"])}</p>' + (f'<p class="sub">記得帶：{esc(bring)}</p>' if bring else "")
        if reg.get("tips"):
            sec += f'<p class="sub">{esc(reg["tips"])}</p>'
    tr = e.get("tracks") or {}
    hi = items((tr.get("family") or {}).get("hi")) + items((tr.get("family") or {}).get("tips"))
    pro = items((tr.get("pro") or {}).get("hi")) + items((tr.get("pro") or {}).get("info"))

    def li(lst):
        return "<ul>" + "".join(f'<li>{esc(x["t"])}<a class="src" href="{esc(x["src"])}" rel="noopener" target="_blank">來源</a></li>' for x in lst) + "</ul>"
    if hi:
        sec += "<h2>一般民眾與家屬</h2>" + li(hi)
    if pro:
        sec += "<h2>專業人士</h2>" + li(pro)
    focus = items((e.get("intel") or {}).get("focus"))
    if focus:
        sec += "<h2>展區焦點</h2><p>" + "".join(f'<span class="tag">{esc(x["t"])}</span>' for x in focus) + "</p>"
    booths = [b for b in (e.get("booths") or []) if str(b.get("src", "")).startswith("https://")]
    if booths:
        sec += "<h2>已公布攤位</h2><ul>" + "".join(
            f'<li>{esc(b.get("name"))}　{esc(b.get("booth"))}　<span class="sub">{esc(b.get("note"))}</span><a class="src" href="{esc(b["src"])}" rel="noopener" target="_blank">來源</a></li>'
            for b in booths) + "</ul>"
    if en.get("desc"):
        sec += f'<h2 lang="en">In English</h2><p lang="en">{esc(en.get("name") or e.get("en"))}, {esc(de)}, {esc(en.get("city"))}, {esc(en.get("country"))}</p><p lang="en" class="sub">{esc(en["desc"])}</p>'
    srcs = []
    for u in [e.get("url"), reg.get("url"), e.get("exhibitorsUrl")]:
        if u and u.startswith("https://") and u not in srcs:
            srcs.append(u)
    sec += "<h2>官方來源</h2><ul>" + ("".join(f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(u)}</a></li>' for u in srcs) or "<li>主辦單位尚未提供官方網站</li>") + "</ul>"
    cta = f'<a class="btn" href="../../#e-{esc(e["id"])}">在展覽誌查看完整資訊</a>'
    if e.get("url"):
        cta += f'<a class="btn o" href="{esc(e["url"])}" rel="noopener" target="_blank">前往官方網站 ↗</a>'
    if not e.get("tba") and not ended:
        import urllib.parse as up
        nd_ = (datetime.date.fromisoformat(e["end"]) + datetime.timedelta(days=1)).strftime("%Y%m%d")
        q = up.urlencode({"action": "TEMPLATE", "text": e["name"], "dates": e["start"].replace("-", "") + "/" + nd_,
                          "location": "，".join(x for x in [e.get("venue"), e.get("city"), e.get("country")] if x),
                          "details": (e.get("desc") or "") + "\n" + url})
        cta += f'<a class="btn o" href="https://calendar.google.com/calendar/render?{esc(q)}" rel="noopener" target="_blank">加到 Google 日曆</a>'
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#4a0f16">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="../../img/favicon.png">
<link rel="apple-touch-icon" href="../../img/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="照護科技展覽誌 Care Expo Journal">
<meta property="og:title" content="{esc(e['name'])}｜{esc(dz)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE + g['src'] if g and g.get('src') else BASE + 'img/og.jpg'}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{event_ld(e)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital@1&family=Noto+Serif+TC:wght@500&family=Noto+Sans+TC:wght@400&family=Jost:wght@500&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header><a href="../../"><img src="../../img/mark-cream.png" alt="">CARE EXPO JOURNAL</a></header>
<main>
<div class="kick">{"國內展覽" if e.get("region")=="domestic" else "國際展覽"}</div>
<h1>{esc(e['name'])}</h1>
<p class="en">{esc(en.get('name') or e.get('en'))}</p>
<p>{tags}</p>
{fig}
<p>{esc(e.get('desc'))}</p>
<dl class="meta">{meta}</dl>
{sec}
<div class="cta">{cta}</div>
</main>
<footer>照護科技展覽誌 Care Expo Journal・資料最後整理於 {today}・所有內容以主辦單位公告為準<br><a href="https://forms.gle/vrWqJERHeCMWeVi58" target="_blank" rel="noopener">資料有誤或想推薦展覽？填寫回報表單 ↗</a></footer>
</body>
</html>
"""


def build_pages(root, seed, today, index_html):
    """寫出 /e/<id>/ 與 /en/，回傳要放進 sitemap 的網址"""
    edir = root / "e"
    if edir.exists():
        shutil.rmtree(edir)
    urls = []
    for e in seed:
        if not visible(e, today):
            continue
        d = edir / e["id"]
        d.mkdir(parents=True)
        (d / "index.html").write_text(show_page(e, today), "utf-8")
        urls.append(BASE + f"e/{e['id']}/")
    # 英文版首頁：同一份頁面，預設英文，資源路徑透過 <base> 指回上一層
    en = index_html
    en = en.replace('<html lang="zh-Hant">', '<html lang="en">', 1)
    en = en.replace("<head>\n", '<head>\n<base href="../">\n<script>window.__LANG="en"</script>\n', 1)
    rep = {
        "<title>照護科技展覽誌｜輔具・長照・遠距醫療・智慧醫療展覽資訊 Care Expo Journal</title>":
            "<title>Care Expo Journal｜Assistive Tech, Long-term Care, Telehealth and Smart Healthcare Expos</title>",
        f'<link rel="canonical" href="{BASE}">': f'<link rel="canonical" href="{BASE}en/">',
        f'<meta property="og:url" content="{BASE}">': f'<meta property="og:url" content="{BASE}en/">',
        '<meta property="og:locale" content="zh_TW">': '<meta property="og:locale" content="en_US">',
        '<meta property="og:title" content="照護科技展覽誌｜輔具・長照・遠距醫療・智慧醫療展覽資訊">':
            '<meta property="og:title" content="Care Expo Journal｜Care technology expos in Taiwan and worldwide">',
        '<meta property="og:description" content="國內外照護科技展覽一次看，每筆資料都附官方來源，每週自動更新">':
            '<meta property="og:description" content="Care technology expos in Taiwan and abroad in one place, every listing sourced and updated weekly">',
    }
    import re
    for a, b in rep.items():
        en = en.replace(a, b, 1)
    en = re.sub(r'<meta name="description" content="[^"]*">',
                '<meta name="description" content="Assistive technology, long-term care, telehealth and smart healthcare expos in Taiwan and worldwide, with dates, venues, registration, entry rules and booths checked weekly against official sources">', en, count=1)
    (root / "en").mkdir(exist_ok=True)
    (root / "en" / "index.html").write_text(en, "utf-8")
    return [BASE + "en/"] + urls


def _ics_text(s):
    s = str(s or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    out, line = [], ""
    for ch in s:  # 每行最多 75 bytes，超過要折行
        if len((line + ch).encode("utf-8")) > 73:
            out.append(line); line = " " + ch
        else:
            line += ch
    out.append(line)
    return "\r\n".join(out)


def build_ics(root, seed, today):
    """calendar.ics：可訂閱的展覽行事曆，展期未公布的不放進去"""
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    rows = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Care Expo Journal//ZH-TW", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
            "X-WR-CALNAME:" + _ics_text("照護科技展覽誌"), "X-WR-TIMEZONE:Asia/Taipei",
            "X-WR-CALDESC:" + _ics_text("台灣與國際的輔具、長照、遠距醫療、智慧醫療展覽，每週依官方來源更新"),
            "REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"]
    for e in seed:
        if e.get("tba") or not visible(e, today):
            continue
        end = (datetime.date.fromisoformat(e["end"]) + datetime.timedelta(days=1)).strftime("%Y%m%d")
        en = (e.get("i18n") or {}).get("en") or {}
        page = BASE + f"e/{e['id']}/"
        desc = "\n".join(x for x in [e.get("desc"), en.get("desc"), (e.get("reg") or {}).get("fee"),
                                      "官方網站 " + e["url"] if e.get("url") else "", "詳細資訊 " + page,
                                      "日期以主辦單位公告為準"] if x)
        loc = "，".join(x for x in [e.get("venue"), e.get("city"), e.get("country")] if x)
        rows += ["BEGIN:VEVENT", f"UID:{e['id']}@care-expo-journal", f"DTSTAMP:{stamp}",
                 f"DTSTART;VALUE=DATE:{e['start'].replace('-', '')}", f"DTEND;VALUE=DATE:{end}",
                 "SUMMARY:" + _ics_text(e["name"]), "LOCATION:" + _ics_text(loc),
                 "DESCRIPTION:" + _ics_text(desc), "URL:" + page, "TRANSP:TRANSPARENT", "END:VEVENT"]
    rows.append("END:VCALENDAR")
    (root / "calendar.ics").write_text("\r\n".join(rows) + "\r\n", "utf-8", newline="")


def build_404(root, seed, today):
    """404.html：網址打錯或展覽頁已移除時的引導頁，GitHub Pages 會自動使用"""
    up = [e for e in seed if visible(e, today) and e.get("end", "") >= today][:4]
    items_ = "".join(f'<li><a href="{BASE}e/{esc(e["id"])}/">{esc(e["name"])}</a><span class="sub">　{esc(dates(e)[0])}・{esc(e.get("city"))}</span></li>' for e in up)
    css = CSS.replace("../../", BASE)
    html_ = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>找不到這個頁面｜照護科技展覽誌</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#4a0f16">
<link rel="icon" type="image/png" href="{BASE}img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital@1&family=Noto+Serif+TC:wght@500&family=Noto+Sans+TC:wght@400&family=Jost:wght@500&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<header><a href="{BASE}"><img src="{BASE}img/mark-cream.png" alt="">CARE EXPO JOURNAL</a></header>
<main>
<div class="kick">404</div>
<h1>找不到這個頁面</h1>
<p class="en">This page doesn't exist</p>
<p>可能是網址打錯了，或是這場展覽已經結束超過 30 天，展覽頁已經移除，展覽資訊都還在主站可以查到</p>
<p class="en" lang="en" style="font-size:17px">The link may be mistyped, or the exhibition ended more than 30 days ago and its page was removed</p>
<div class="cta"><a class="btn" href="{BASE}#list">看所有展覽</a><a class="btn o" href="{BASE}">回到首頁</a><a class="btn o" href="{BASE}en/" lang="en">English</a></div>
{"<h2>即將舉行</h2><ul>" + items_ + "</ul>" if items_ else ""}
</main>
<footer>照護科技展覽誌 Care Expo Journal<br><a href="https://forms.gle/vrWqJERHeCMWeVi58" target="_blank" rel="noopener">連結壞掉了？告訴我們 ↗</a></footer>
</body>
</html>
"""
    (root / "404.html").write_text(html_, "utf-8")
