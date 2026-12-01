# 資料欄位

所有資料都必須有可查證的公開來源，查不到就留空，網站會顯示「官方尚未公布」

## 展覽 expos/{id}

id 格式：系列名稱加年份，小寫英數與連字號，例如 `atlife-2027`、`medica-2027`
同一個系列每一屆的前綴要一致，網站才能沿用上一屆照片

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| name | 字串 | 繁中名稱 |
| en | 字串 | 英文原名 |
| region | `domestic` / `intl` | 國內或國外 |
| country、city、venue | 字串 | 繁中國家、城市、會場 |
| start、end | YYYY-MM-DD | 展期 |
| tba | 布林 | 日期未公告時為 true，start / end 填預計月份 |
| cats | 陣列 | `assistive` 輔具、`ltc` 長照、`tele` 遠距醫療、`smart` 智慧醫療 |
| org | 字串 | 主辦單位 |
| desc | 字串 | 一到兩句摘要，第一句點出最大特色（卡片上的一句話重點） |
| url | https | 官網 |
| geo | {lat, lng} | 會場城市座標 |
| reg | 物件 | 參觀與報名，見下表 |
| booths | 陣列 | {name, en, booth, note, noteEn, src}，src 必填 |
| exhibitorsUrl | https | 官方參展商名單 |
| tracks | 物件 | 重點速讀，見下表 |
| intel | 物件 | 實用情報，見下表 |
| gallery | 陣列 | 展覽照片，由網站擁有者提供，排程任務不可修改 |
| i18n.en | 物件 | 英文版 {name, city, country, venue, org, desc, reg} |

### reg

| 欄位 | 說明 |
| --- | --- |
| aud | `public` 一般民眾可參觀、`pro` 限業界、空字串未公布 |
| fee | 費用文字，網站依此判斷入場徽章（免費、需購票、需預登） |
| how、hours、age、tips | 入場方式、開放時間、年齡限制、小提醒 |
| bring | 要攜帶的東西（陣列） |
| deadline、deadlineLabel | 報名截止日與名稱 |
| url | 報名頁 |

入場徽章規則：

| 條件 | 徽章 |
| --- | --- |
| aud=public 且 fee 有「免費／free」 | 一般民眾免費 |
| aud=public 且 fee 有「購票／付費／ticket」 | 全館開放・需購票 |
| aud=pro 且 fee 有「購票／付費／ticket」 | 業界限定・需購票 |
| aud=pro 且 fee 有「預登／pre-register」 | 業界限定・需預登 |
| aud=pro 其他 | 專業換證入場 |
| aud 空白 | 不顯示 |

### tracks（重點速讀）

```json
{
  "family": { "hi": [項目], "tips": [項目] },
  "pro":    { "hi": [項目], "info": [項目] }
}
```

### intel（實用情報）

| 欄位 | 國內／國外 | 說明 |
| --- | --- | --- |
| atCenter | 國內 | 縣市輔具中心駐點、現場輔具評估 |
| credits | 國內 | 長照、護理、職能、物理治療等繼續教育積分 |
| lang | 國外 | 現場語言、中文導覽 |
| virtual | 國外 | 線上直播論壇、數位展商目錄 |
| twPav | 國外 | 台灣館、公協會參訪團 |
| buy | 都有 | 項目另外加 k：`trial` 可現場試用、`concept` 概念展示無零售、`deal` 展場限定優惠 |
| focus | 都有 | 3 到 5 個焦點展品或主題關鍵字 |

### 項目格式（tracks 與 intel 共用）

```json
{ "t": "繁中一句", "tEn": "English line", "src": "https://來源網址" }
```

沒有 https 的 src，網站不會顯示

### gallery 照片

```json
{
  "src": "img/ev/xxx.webp",
  "imageType": "official | history | media",
  "photoYear": "2026",
  "credit": "來源名稱",
  "sourceUrl": "https://...",
  "alt": "中文替代文字",
  "altEn": "English alt"
}
```

## 消息 news/{id}

| 欄位 | 說明 |
| --- | --- |
| date | 來源發布日 YYYY-MM-DD |
| cat | assistive / ltc / tele / smart |
| zh、en | 中英文標題 |
| src、srcName | 來源網址與名稱 |

## 其他

- `meta/sync`：{lastUpdated, added, note}，網站顯示「每週自動同步」的時間
- `feedback/{userId}`：{v: {展覽id: {r: up|down, w: [原因]}}, at}
