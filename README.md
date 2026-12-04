<p align="center"><img src="brand/cx-logo-preview.png" width="640" alt="Care Expo Journal"></p>

# 照護科技展覽誌 Care Expo Journal

只整理「展覽資訊」的網站，聚焦四個領域：輔具、長期照護、遠距醫療、智慧醫療，涵蓋台灣與國外展覽，有中文與英文兩種模式

- 公開網址：https://chennn231-code.github.io/care-expo-journal/（GitHub Pages，從 main 分支根目錄發布）
- Claude 版本：artifact 版，多了資料庫即時同步、語音朗讀、回饋與擁有者上傳照片
- 資料原則：網站上每一筆日期、地點、報名方式、攤位、亮點都必須有可查證的公開來源，查不到就不寫

## 網站有什麼

| 區塊 | 內容 |
| --- | --- |
| 首頁 | CX 字母組合、跑馬燈最新消息、下一場展覽倒數 |
| 數字概覽 | 即將舉行場數、國內外場數、下一場倒數 |
| 四大領域 | 輔具、長照、遠距醫療、智慧醫療，點了直接篩選 |
| 展覽地球儀 | 3D 地球自動旋轉，城市光點、展期弧線、離你最近的展覽 |
| 找展覽 | 搜尋與自動完成、領域篩選、進階篩選（時間、地區、對象、月份）、清單／時間軸、排序 |
| 展覽卡片 | 統一骨架：封面只放狀態與收藏，下方入場徽章、適合誰、兩行重點、日期地點圖示、領域與比較 |
| 詳情頁 | 速讀（家屬／醫護雙欄）、交通與無障礙、實用情報、參觀與報名、攤位、準備清單、提醒 |
| 提醒 | Google 日曆、Outlook、LINE、Apple 提醒事項、複製文字 |
| 關於本站 | 可收合的完整介紹：緣起、四個原則、資料流程、適用對象、照片與更正 |
| 其他 | 常見問題、小幫手、語音朗讀、深淺色閱讀、字級放大、英文模式、回饋 |

## 資料夾

```
care-expo-journal/
├─ index.html          由 tools/build.py 產生，不要直接改
├─ sitemap.xml         由 tools/build.py 產生，給搜尋引擎
├─ robots.txt          允許搜尋引擎收錄並指向 sitemap
├─ .nojekyll           讓 GitHub Pages 直接提供檔案
├─ src/                網站原始碼，分成四個片段
│  ├─ head.part        <head> 與全部 CSS
│  ├─ body.part        頁面結構（__HERO__ 會換成 hero.part）
│  ├─ hero.part        首頁主視覺的 SVG 外框
│  └─ script.part      全部 JavaScript（__NEWS__、__SEED__ 會換成資料）
├─ data/
│  ├─ seed.json        展覽資料（內建版本，線上會被資料庫的最新資料取代）
│  ├─ news.json        跑馬燈消息（內建版本）
│  └─ world.json       地球儀用的世界地圖（world-atlas 110m）
├─ img/                首頁、領域、提醒圖示、logo
│  └─ ev/              各展覽照片（都要有來源與年度）
├─ brand/              CX 字母組合向量檔與預覽
├─ tools/
│  ├─ build.py         組合出 index.html 與 sitemap.xml
│  ├─ jsonld.py        產生給 Google 的 schema.org 結構化資料
│  └─ check.py         發布前檢查
└─ docs/
   ├─ ARCHITECTURE.md  架構、資料流、執行環境能力
   ├─ DATA.md          展覽與消息的資料欄位
   ├─ DESIGN.md        色彩、字體、元件、互動原則
   └─ AUTOMATION.md    每週展覽更新與每日消息更新的排程任務
```

## 怎麼修改與發布

```bash
# 1 修改 src/ 或 data/ 裡的檔案
# 2 組合
python3 tools/build.py
# 3 檢查
python3 tools/check.py
# 4 本機預覽
python3 -m http.server 8765   # 打開 http://localhost:8765
```

發布到 Claude artifact 時，上傳 `index.html` 和有變動的 `img/`、`data/world.json`

## 搜尋引擎

- 標題、描述、canonical、Open Graph 分享圖（img/og.png）都寫在 src/head.part
- 每次組合時，即將舉行的展覽會寫成 schema.org Event 結構化資料，Google 有機會在搜尋結果顯示活動日期與地點
- 第一次上線後，到 Google Search Console 新增網站並提交 sitemap.xml，可以加快被收錄

## 寫作規則

- 中文不使用句點「。」，句子之間用逗號
- 英文也不要用句號分隔多句
- 中英文內容要一致，英文是翻譯不是另寫

## 圖片規則

- 沒有合法使用依據的圖片不公開上架
- 每張展覽照片都要標示來源（credit、sourceUrl）與年度（photoYear）
- 沒有照片的展覽顯示酒紅色文字封面（日期、年份、城市與國碼），不拿其他照片代替
- 同一系列的下一屆沒有照片時，會自動沿用上一屆照片並標示「歷屆展覽照片」
- 照片上的文字底色使用 `linear-gradient(to top, rgba(73,16,21,.85), transparent 65%)`

## 授權

這個倉庫目前是私人倉庫，程式碼與文件的授權尚未決定；展覽照片的著作權屬於各來源，詳見每張照片的 credit

## 每個展覽的獨立網址與英文版

`python3 tools/build.py` 除了 `index.html`，也會一起產生

- `e/<展覽 id>/index.html`：每個仍在顯示期間的展覽各一頁，有自己的標題、說明、Event 結構化資料與官方來源連結，適合分享與被 Google 收錄
- `en/index.html`：英文版首頁，內容與主站相同，預設英文
- `sitemap.xml`：包含主站、英文版與所有展覽頁

已結束超過 30 天的展覽不再產生獨立頁，產生前會先清空 `e/` 資料夾

## 資料更正

頁尾、展覽詳情與每個展覽頁都有回報連結，連到 Google 表單 https://forms.gle/vrWqJERHeCMWeVi58，不需要帳號就能填寫，回覆會整理在表單連結的試算表

## 展覽行事曆訂閱

建置時會產生 `calendar.ics`，網站上的「把所有展覽放進你的行事曆」可以一鍵加到 Google 日曆，或用 webcal 加到 Apple 與 Outlook 行事曆
只放日期已確認、仍在顯示期間的展覽，每週資料更新後訂閱者的行事曆會自動同步

## 自動更新要提交的檔案

每週同步跑完 `tools/build.py` 後，請用 `git add -A` 一起提交，才會包含 `e/`、`en/`、`calendar.ics` 與 `sitemap.xml`
