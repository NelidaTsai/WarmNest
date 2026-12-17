# 暖窩 WarmNest

全家一起養的 AI 小寵物「暖暖」——讓遠距家人不用打電話，也知道彼此還好。

純軟體的 awareness system 網頁遊戲（AI 課程期末專案）。

## 試玩
用瀏覽器開兩個分頁模擬兩個家：
- `index.html?who=me`
- `index.html?who=mom`

在一個分頁按「到家了」或按住「捏一下」，另一個分頁的暖暖會蹦一下、冒出愛心。右上角 ⚙️ 可以放入示範資料。

## 目前進度（MVP v0.1）
- 寵物小屋：狀態按鈕、腳印痕跡、捏一下、成長階段、暫停分享
- 虛擬餐桌、每週回憶問答（手動題庫）、暖暖聊天（內建回覆，可接 Gradio）
- 資料暫存在瀏覽器 localStorage，之後換成 Firebase

開發規則見 `CLAUDE.md`，開發紀錄見 `docs/開發紀錄.md`。

## 授權
字型：源柔ゴシック P（SIL Open Font License）。
