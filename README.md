# 暖窩 WarmNest

全家一起養的 AI 小寵物「暖暖」——讓遠距家人不用打電話，也知道彼此還好。

純軟體的 awareness system 網頁遊戲（AI 課程期末專案）。

## 試玩
- **兩個家並排（展覽用）**：打開 [demo.html](https://nelidatsai.github.io/WarmNest/demo.html)，或在首頁點「兩個家並排試玩」。左邊按「到家了」或按住「捏一下」，右邊的暖暖會蹦一下、冒出愛心。
- **自己開兩個分頁**：`index.html?who=me` 和 `index.html?who=mom`。
- **全家真的一起用**：⚙️ →「☁️ 家庭同步」→ 建立我們家，把邀請連結傳給家人（Firebase）。

## 目前進度
- 寵物小屋（手繪粉彩風格、7 種表情）：狀態按鈕、腳印、捏一下、成長階段、暫停分享、🎁 你不在時的彙整
- 虛擬餐桌、每週回憶問答（RAG 出題＋自我檢查）、暖暖聊天（Gradio＋Groq 人設機器人）
- Firebase 雲端同步；AI 網址全家共用；展覽模式

開發規則見 `CLAUDE.md`，開發紀錄見 `docs/開發紀錄.md`。

## 授權
字型：源柔ゴシック P（SIL Open Font License）。
