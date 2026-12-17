# 暖窩 WarmNest：專案規則

全家一起養的 AI 小寵物「暖暖」。純軟體的 awareness system，讓遠距家人不用打電話也知道彼此還好。
作者：Nelida（AI 課程期末專案）

## 檔案結構
- `index.html`：整個前端（HTML＋CSS＋JS 都在這一個檔案），部署在 GitHub Pages
- `demo.html`：展覽模式外框，並排兩個 `index.html?demo&who=…` 畫面。`?demo` 時資料存在 `warmnest:demo`（不碰雲端、不碰真正的紀錄），由左邊畫面帶 `&seed` 放入示範資料，閒置 3 分鐘自動重來
- `fonts/`：源柔ゴシック P（`GenJyuuGothic-P-Regular.ttf`、`GenJyuuGothic-P-Bold.ttf`，SIL OFL），要一起上傳
- `docs/開發紀錄.md`：每次改動的設計決定、遇到的問題與解法（期末「專案反思」的素材）
- `gradio/`：暖暖聊天後端（Gradio＋Groq），部署到 Hugging Face Spaces；人設在 `gradio/persona.txt`。API 金鑰只放在 Space 的 Secrets（`GROQ_API_KEY`），絕對不能寫進 repo 或 `index.html`
- `docs/暖暖人設.md`：人設的設計決定與三個模型的比較表
- `gradio/memories.json`：家庭回憶庫（RAG 的資料）。每則要有 `id`、`by`（誰說的）、`tag`（家常菜／小時候／過年／旅行）、`text`
- `gradio/rag.py`：回憶檢索；Colab 上用多語言向量模型，沒有時退回中文二字組檢索

## 風格
- 色票只能用這些（已寫成 CSS 變數，不要另外寫死色碼）：
  - 底色 `--bg #FFFBEA`、輔底 `--bg2 #FFF3C4`、邊線 `--line #FBE7A6`、卡片 `--card #FFFEF8`
  - 文字 `--text #5B4636`、主強調 `--accent #E8913F`、次強調 `--accent2 #F5C36B`
  - 點綴粉 `--pink #F4B6AE`、點綴綠 `--green #A8C98F`、暖暖身體 `--chick #FFE07A`
  - 手繪房間風格（v2 介面）：描邊 `--ink #7A5A43`、圓按鈕與膠囊 `--cream #FFF8EA`、牆 `--wall`、地板 `--floor`、精神條 `--blue #A9CBEE`
  - 例外：SVG 插圖（房間背景、暖暖、圖示）可以直接寫色碼，但要是同一組柔和色
- 風格參考「手繪粉彩寵物遊戲」：全螢幕房間場景＋棕色手繪描邊（2.5–3px）、圓角膠囊與大圓按鈕；只用很淡的下方實色陰影（`0 3px 0`），不要用模糊陰影，也不要用深色背景
- 文案：繁體中文，暖暖用呆萌第一人稱（「啾～」），不說教、不責備、不比較家人

## 設計原則（每個功能都要對得回去）
1. **被動優先**：打開 App 就是一個訊號（`open` 事件，30 分鐘內只記一次）
2. **只分享抽象狀態**：不做定位、不傳影像；「暫停分享」時不留腳印
3. **對稱**：每個人看到的畫面一樣，腳印列表也包含自己
4. **低門檻**：長輩（`elder: true`）預設大字模式，主要操作只需按大按鈕

## 怎麼改常見的東西
- **家庭成員**：改 `<script>` 最上面的 `FAMILY`（`id` 不可重複；`elder: true` 預設大字）。畫面上自己一律顯示「你」（`nm(id)`），別人顯示稱謂；子女的稱謂是「孩子」。送給 AI 的「說話的人」用稱謂
- **新增狀態按鈕**：在 `ACTIONS` 加一筆（`label` 用在腳印、`news` 用在通知家人、`say` 是暖暖對按的人說的話），再在 `.actions` 加一顆 `.act` 按鈕（見下方「畫面結構」）
- **回憶題庫**：AI 出題讀 `gradio/memories.json`；`index.html` 裡的 `MEMORIES`＋`QUIZ` 只是沒接上 AI 時的備用題庫。題目必須能在回憶原文找到答案
- **AI 產生的文字**放進畫面時一律經過 `esc()`，不可以直接塞進 innerHTML
- **成長階段**：`STAGES`。「全家到齊才長大」是遊戲機制，不是文獻結論，報告裡不要寫成研究發現

## 畫面結構（v2 介面）
- 主畫面就是小屋 `#room`：左上等級膠囊（成長階段＋到齊進度）、右上全家計數（到齊天數、今天的捏捏）、暖暖頭上的想法泡泡（飽足／心情／精神三條，是**全家一起照顧的結果**，不顯示是誰沒做）、地毯上的家人腳印、下方 5 顆圓按鈕
- 右側圖示打開「抽屜」（`.sheet`）：回憶問答、餐桌、聊天；🎁 只在「你不在的時候家人來過」時出現
- 新增狀態按鈕：在 `.actions` 加 `<button class="act" data-act="新id"><svg…/>名稱</button>`（最多 5 顆，長輩手機才按得到）

## 新增場景（抽屜）的格式
1. 在 `.app` 內加 `<div class="sheet" id="sheet-xxx"><div class="panel">`，裡面放 `.head`（含 `<button class="close" data-close>`）和 `.body`
2. 在 `.side` 加 `<button class="icon-btn" data-open="xxx"><svg…/><i class="dot"></i><span>名稱</span></button>`（右側最多 4 個）
3. 寫 `renderXxx()`，並加進 `renderAll()`
4. 共享資料只能透過 `Store.load()`／`Store.save()` 存取，不可以直接讀寫 localStorage

## 資料層
- `Store` 有兩種模式，介面相同（`init` / `load` / `save` / `subscribe`）：
  - `LocalStore`：localStorage，同一瀏覽器的分頁之間同步（`?who=me`、`?who=mom` 模擬兩個家）。展覽和老師試玩用這個
  - `CloudStore`：Firebase Firestore，`FIREBASE_CONFIG` 有設定且網址帶 `?home=家的代碼` 時啟用；連不上就自動退回本機模式
- 雲端寫入只送有變動的欄位（新事件用 `arrayUnion`，其他用 `dining.mom` 這種欄位路徑），避免兩支手機同時操作互相覆蓋
- 事件格式：`{ id, who, type, at }`，`type` 是 `ACTIONS` 的 key 或 `pinch`、`dining`
- 共享欄位：`events`、`dining`、`paused`、`quiz`、`aiQuiz`（本週 AI 題目）、`ai`（AI 大腦網址 `{ url, by, at }`，一人設定全家共用；畫面上不顯示網址）
- 共享資料只能透過 `Store.load()`／`Store.save()` 存取。新增共享欄位時，要同時改 `CloudStore.save` 的差異比對和 `docs/Firebase設定.md` 的安全規則

## 暖暖人設（改 `gradio/persona.txt` 時）
- 每條規則都要能在 `docs/暖暖人設.md` 第 1 節找到理由；新增規則就同步補上
- 改完要用 `docs/暖暖人設.md` 第 3 節的 10 題重新測試
- 前端送給 `/chat` 的格式固定為 `[說話的人：名字；家人狀態：…]` 加換行再接訊息，前後端要一起改

## 研究引用規則
- 只引用 LLM Wiki 裡 6 篇文獻已有的內容與數字，不要補沒有依據的數字
- FamilyAware（Khan et al., 2010）的對象是**同住夫妻**，不可以寫成遠距家庭研究
- WhisperCup 的杯面是「凸起」（bulges）；DIS '24 的設計維度是 4 個（Activity、Solitude、Synchronicity、Spontaneity）

## 每次修改後
- 用 `?who=me` 和 `?who=mom` 兩個分頁測試：按按鈕 → 另一個分頁的暖暖會蹦一下；捏一下 → 冒愛心
- 在 `docs/開發紀錄.md` 新增一筆：做了什麼、對應哪篇研究或原則、遇到的問題與解法
