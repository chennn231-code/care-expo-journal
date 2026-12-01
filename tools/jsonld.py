"""產生 schema.org 結構化資料，讓 Google 認得網站與展覽活動
"""
import json
BASE="https://chennn231-code.github.io/care-expo-journal/"
def jsonld(seed,today):
    ev=[]
    for e in seed:
        if e.get("end","")<today: continue
        en=(e.get("i18n") or {}).get("en") or {}
        x={"@type":"Event","name":e["name"],"alternateName":e.get("en") or None,"startDate":e["start"],"endDate":e["end"],
           "eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode",
           "location":{"@type":"Place","name":e.get("venue") or e.get("city"),"address":{"@type":"PostalAddress","addressLocality":en.get("city") or e.get("city"),"addressCountry":en.get("country") or e.get("country")}},
           "description":e.get("desc") or None,"url":e.get("url") or BASE+"#e-"+e["id"],
           "image":[BASE+g["src"] for g in (e.get("gallery") or [])][:1] or [BASE+"img/og.png"]}
        if e.get("org") and e["org"]!="—": x["organizer"]={"@type":"Organization","name":e["org"]}
        if e.get("tba"): x.pop("eventStatus")
        ev.append({k:v for k,v in x.items() if v})
    data=[{"@context":"https://schema.org","@type":"WebSite","name":"照護科技展覽誌 Care Expo Journal","url":BASE,"inLanguage":["zh-Hant","en"],
           "description":"台灣與國際的輔具、長期照護、遠距醫療、智慧醫療展覽資訊"},
          {"@context":"https://schema.org","@type":"ItemList","name":"即將舉行的照護科技展覽","itemListElement":[{"@type":"ListItem","position":i+1,"item":x} for i,x in enumerate(ev)]}]
    return json.dumps(data,ensure_ascii=False).replace("<","\\u003c")
