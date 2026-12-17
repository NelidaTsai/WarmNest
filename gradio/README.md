---
title: WarmNest Chat
emoji: 🐥
colorFrom: yellow
colorTo: yellow
sdk: gradio
app_file: app.py
pinned: false
---

# 暖暖聊天後端

暖窩 WarmNest 的 AI 小雞「暖暖」。人設在 `persona.txt`，程式在 `app.py`。

## 方法一（建議）：Google Colab
打開 `warmnest_chat_colab.ipynb`（GitHub 上點檔案 → 用 Colab 開啟，或上傳到 colab.research.google.com），照第一格的說明執行。會得到一個 `https://xxxx.gradio.live` 網址，有效期 72 小時，Demo 前重新執行即可。

## 方法二：Hugging Face Spaces（如果你的帳號可以選 Gradio SDK）
1. 在 Hugging Face 建立新的 Space，SDK 選 **Gradio**。
2. 把這個資料夾的四個檔案（`README.md`、`app.py`、`persona.txt`、`requirements.txt`）上傳到 Space。
3. 到 Space 的 **Settings → Variables and secrets**，新增 Secret `GROQ_API_KEY`（到 console.groq.com 建立）。
4. 想換模型就新增 Variable `GROQ_MODEL`，例如 `qwen/qwen3-32b`。
5. Space 跑起來後，在暖窩網頁右上角 ⚙️ 的「Gradio Space」填入 `帳號/Space名稱`。

## 本機測試
```bash
pip install gradio groq opencc-python-reimplemented
GROQ_API_KEY=你的金鑰 python app.py
```
