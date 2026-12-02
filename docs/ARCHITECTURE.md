# 架構

## 一個檔案的網站

整個網站是一個自給自足的 `index.html`，沒有框架、沒有建置相依套件
`tools/build.py` 把四個片段組起來，並把 `data/seed.json`、`data/news.json` 直接嵌進 `<script>`，所以就算資料庫連不上，網站也有完整的內建資料可以顯示

```
src/head.part ─┐
src/body.part ─┤  (__HERO__ ← src/hero.part)
src/script.part┘  (__NEWS__ ← data/news.json，__SEED__ ← data/seed.json)
        │
        ▼
   index.html
```

外部資源只有兩個：
- Google Fonts：Cormorant Garamond、Noto Serif TC、Noto Sans TC、Jost、Pinyon Script
- cdnjs 的 d3 7.9.0：地球儀投影與地圖繪製（載入失敗時地球儀區塊會顯示提示，其他功能照常）

## 資料流

```
每週排程任務 ──寫入──▶ artifact 資料庫 expos/*、meta/sync
每日排程任務 ──寫入──▶ artifact 資料庫 news/*
                              │ onSnapshot 即時同步
                              ▼
內建 seed.json / news.json ─▶ 網頁（資料庫有資料時以資料庫為準）
```

- 網頁讀到資料庫的每一筆展覽都會經過 `clean()` 檢查：欄位型別、日期格式、網址必須是 https、圖片只接受網站自己的檔案或 `/_blob/`
- `tracks` 與 `intel` 的每一項沒有 https 來源就直接丟掉，不會顯示
- `prep()` 在顯示前處理兩件事：
  - 結束超過 30 天的展覽自動隱藏
  - 同系列（id 去掉年份相同，例如 `atlife-2026` 與 `atlife-2027`）的下一屆沒有照片時，沿用上一屆照片並標成歷屆照片

## 狀態計算

- 今天日期一律用台北時區
- `status()`：日期待公告 tba、即將開始 upcoming、進行中 ongoing、已結束 ended
- 卡片標籤：兩週內開展是實心酒紅；進行中顯示剩幾天；已結束顯示幾天前，照片轉黑白並壓上「已結束」

## 執行環境能力（Claude artifact）

在 artifact 宣告的能力：

| 能力 | 用途 |
| --- | --- |
| db | 展覽、消息、同步時間、回饋；規則：全站可讀、只有擁有者能寫；`feedback/{自己}` 讓參與者寫自己的回饋，只有擁有者能讀全部 |
| user | 取得使用者 id，用來存回饋 |
| assets | 擁有者在詳情頁直接上傳展覽照片 |
| tts | 詳情頁的語音朗讀（不支援的瀏覽器會自動隱藏按鈕） |

網頁拿不到某個能力時（例如在 GitHub Pages 或一般瀏覽器開），會退回內建資料，相關按鈕自動隱藏

## 主要模組（src/script.part）

| 區段 | 內容 |
| --- | --- |
| TX | 中英文字串字典，`T(key)` 取用 |
| data & state | `ALL`、`DATA`、篩選狀態 `S`、收藏 |
| cards / filtered | 篩選、排序、卡片渲染（入場徽章、適合誰、一句話重點） |
| openD / enhanceD | 詳情抽屜；enhanceD 加上分頁標籤、速讀、交通、情報、回饋、照片放大 |
| reminders | 各平台提醒連結與 Apple 捷徑 |
| globe | d3 正射投影、香檳金點陣陸地、城市脈動光點、展期弧線、離我最近 |
| v7 | 深淺色、搜尋自動完成、燈箱、語音朗讀、回饋、常見問題 |
| controls / render | 事件綁定與整頁重繪 |
| live data | 資料庫訂閱、`clean()` |

## 無障礙與效能

- 所有互動元件可用鍵盤操作，對話框可用 Esc 關閉
- 支援 `prefers-reduced-motion`，動畫會關掉或變成瞬間切換
- 觸控裝置不顯示自訂游標
- 地球儀只在看得到時繪製，捲動時暫停，畫布解析度上限 1.5 倍

## 產出的頁面

| 路徑 | 來源 | 說明 |
|---|---|---|
| `index.html` | `tools/build.py` | 主站，繁中預設 |
| `en/index.html` | `tools/pages.py` | 同一份主站，用 `<base href="../">` 指回資源，`window.__LANG="en"` 預設英文 |
| `e/<id>/index.html` | `tools/pages.py` | 單一展覽的靜態頁，連回主站 `#e-<id>` 打開完整資訊 |

`window.__BUILT` 是建置日期，公開網站沒有資料庫時，「最近一次自動更新」就顯示這個日期
