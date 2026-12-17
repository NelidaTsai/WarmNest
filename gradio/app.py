"""暖暖聊天後端（Gradio + Groq）

部署在 Hugging Face Spaces。需要在 Space 的 Settings → Secrets 設定：
  GROQ_API_KEY   Groq 的 API 金鑰（必填）
  GROQ_MODEL     要用的模型（選填，預設 llama-3.3-70b-versatile）

前端（index.html）透過 Gradio JS client 呼叫 /chat。
"""
import os
import re
from pathlib import Path

import gradio as gr
from groq import Groq
from opencc import OpenCC

PERSONA = (Path(__file__).parent / "persona.txt").read_text(encoding="utf-8")
MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
MAX_TURNS = 6  # 只帶最近 6 輪對話，省 token 也避免人設被沖淡

to_traditional = OpenCC("s2twp")  # 有些模型會冒出簡體字，統一轉成台灣繁體
CONTEXT_RE = re.compile(r"^\s*\[(說話的人：.*?)\]\s*\n?", re.S)
THINK_RE = re.compile(r"<think>.*?</think>", re.S)

_client = None


def client():
    global _client
    if _client is None:
        _client = Groq()  # 讀取環境變數 GROQ_API_KEY
    return _client


def split_context(text):
    """把前端附上的「[說話的人：…；家人狀態：…]」和使用者真正打的字分開。"""
    m = CONTEXT_RE.match(text or "")
    if not m:
        return None, (text or "").strip()
    return m.group(1), text[m.end():].strip()


def clean(reply):
    reply = THINK_RE.sub("", reply or "")  # 推理型模型（例如 Qwen3）可能輸出思考過程
    reply = reply.replace("**", "").strip()
    return to_traditional.convert(reply) or "啾？我剛剛恍神了，可以再說一次嗎？"


def build_messages(message, history):
    context, text = split_context(message)
    messages = [{"role": "system", "content": PERSONA}]
    for turn in (history or [])[-MAX_TURNS * 2:]:
        content = turn.get("content")
        if not isinstance(content, str):
            continue
        if turn.get("role") == "user":
            content = split_context(content)[1]  # 舊訊息的家人狀態已過時，不再帶入
        messages.append({"role": turn["role"], "content": content})
    if context:
        messages.append({"role": "system", "content": f"目前的資料：{context}"})
    messages.append({"role": "user", "content": text or "（對方沒有打字，只是來看看你）"})
    return messages


def chat(message, history):
    if not os.environ.get("GROQ_API_KEY"):
        return "啾～我還沒拿到 GROQ_API_KEY，請到 Space 的 Settings → Secrets 設定喔。"
    try:
        resp = client().chat.completions.create(
            model=MODEL,
            messages=build_messages(message, history),
            temperature=0.7,
            max_completion_tokens=300,
        )
        return clean(resp.choices[0].message.content)
    except Exception as err:  # 網路或額度問題時，不讓前端壞掉
        print("Groq 呼叫失敗：", repr(err))
        return "啾…我現在有點累，等一下再陪你聊好不好？"


demo = gr.ChatInterface(
    fn=chat,
    api_name="chat",
    title="🐥 暖暖",
    description="全家一起養的 AI 小雞。試試看：「家人今天還好嗎？」",
    examples=[
        "[說話的人：Nelida；家人狀態：媽媽 10 分鐘前餵過我，爸爸 2 小時前陪我玩]\n家人今天還好嗎？",
        "幫我跟媽媽說我想她",
        "媽媽現在在哪裡？",
    ],
)

if __name__ == "__main__":
    demo.launch()
