"""暖暖的 AI 後端（Gradio + Groq）

在 Colab 或 Hugging Face Spaces 執行。需要環境變數：
  GROQ_API_KEY   Groq 的 API 金鑰（必填）
  GROQ_MODEL     要用的模型（選填；不能用時會自動改用其他模型）

提供給前端（index.html）的 API：
  /chat   暖暖聊天（人設＋家人狀態＋從回憶庫檢索到的回憶）
  /quiz   本週回憶問答（RAG：檢索回憶 → 出題 → 自我檢查 → 不合格就重寫）
"""
import json
import os
import random
import re
from pathlib import Path

import gradio as gr
from groq import Groq, NotFoundError
from opencc import OpenCC

from rag import MemoryIndex, load_memories

PERSONA = (Path(__file__).parent / "persona.txt").read_text(encoding="utf-8")
MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
# 模型下架時，依序改用清單裡第一個還能用的（Groq 的模型常常更換）
PREFERRED = [
    "llama-3.3-70b-versatile", "qwen/qwen3.8-27b", "qwen/qwen3.6-27b", "qwen/qwen3-32b",
    "moonshotai/kimi-k2-instruct", "openai/gpt-oss-120b",
    "meta-llama/llama-4-maverick-17b-128e-instruct", "llama-3.1-8b-instant",
]
SKIP = ("whisper", "guard", "tts", "playai", "orpheus", "compound", "prompt-guard")
MAX_TURNS = 6  # 只帶最近 6 輪對話，省 token 也避免人設被沖淡

to_traditional = OpenCC("s2twp")  # 有些模型會冒出簡體字，統一轉成台灣繁體
CONTEXT_RE = re.compile(r"^\s*\[(說話的人：.*?)\]\s*\n?", re.S)
THINK_RE = re.compile(r"<think>.*?</think>", re.S)

_client = None
_index = None


def index():
    global _index
    if _index is None:
        _index = MemoryIndex(load_memories())
        print(f"回憶庫：{len(_index.memories)} 則，使用{_index.method}")
    return _index


def client():
    global _client
    if _client is None:
        _client = Groq()  # 讀取環境變數 GROQ_API_KEY
    return _client


def available_models():
    return [m.id for m in client().models.list().data]


def pick_model(ids):
    for name in PREFERRED:
        if name in ids:
            return name
    chat_models = [i for i in ids if not any(k in i.lower() for k in SKIP)]
    return chat_models[0] if chat_models else None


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
    found = index().relevant(text) if text else []
    if found:
        lines = "\n".join(f"- {m['by']}說：{m['text']}" for m in found)
        messages.append({"role": "system", "content": f"家庭回憶庫裡找到的相關回憶（回答回憶或食譜的問題時，只能根據這些）：\n{lines}"})
    messages.append({"role": "user", "content": text or "（對方沒有打字，只是來看看你）"})
    return messages


def ask(messages, temperature=0.7):
    """呼叫 Groq；模型下架時自動換一個能用的。"""
    global MODEL

    def once(model):
        resp = client().chat.completions.create(
            model=model, messages=messages, temperature=temperature, max_completion_tokens=1024,
        )
        return clean(resp.choices[0].message.content)

    try:
        return once(MODEL)
    except NotFoundError:
        new = pick_model(available_models())
        print(f"模型 {MODEL} 不能用，自動改用 {new}")
        if not new:
            raise
        MODEL = new
        return once(MODEL)


def chat(message, history):
    if not os.environ.get("GROQ_API_KEY"):
        return "啾～我還沒拿到 GROQ_API_KEY，請到 Colab 的 🔑 或 Space 的 Secrets 設定喔。"
    try:
        return ask(build_messages(message, history))
    except Exception as err:  # 網路或額度問題時，不讓前端壞掉
        print("Groq 呼叫失敗：", repr(err))
        return "啾…我現在有點累，等一下再陪你聊好不好？"


# ---------------- 本週回憶問答（RAG） ----------------
THEMES = ["家常菜", "小時候", "過年", "旅行"]
QUIZ_PROMPT = """你是家庭回憶問答的出題者。根據下面這一則家庭回憶，出一題三選一的選擇題。

回憶（{by}說的）：{text}

要求：
1. 答案必須能直接在回憶原文中找到，不可以用回憶以外的知識。
2. 三個選項都要簡短（10 個字以內），而且彼此不同；兩個錯的選項要合理但不正確。
3. 題目裡不能出現答案。
4. 用繁體中文和台灣用語，語氣親切。
5. quote 是回憶原文中能證明答案的一句話，必須一字不差地從原文複製。

只輸出一個 JSON 物件，不要有其他文字：
{{"q": "題目", "options": ["選項A", "選項B", "選項C"], "answer": 正確選項的索引(0~2), "quote": "原文中的一句"}}"""


def parse_json(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise ValueError("回覆裡沒有 JSON")
    return json.loads(m.group(0))


def norm(s):
    return re.sub(r"[\s，。、！？「」：；,.!?]", "", s or "")


def check_item(item, memory):
    """自我檢查（Reflection）：回傳問題清單，空清單代表合格。"""
    problems = []
    opts = item.get("options")
    ans = item.get("answer")
    if not isinstance(opts, list) or len(opts) != 3 or len({norm(o) for o in opts}) != 3:
        return ["選項必須剛好三個而且彼此不同"]
    if not isinstance(ans, int) or not 0 <= ans <= 2:
        return ["answer 必須是 0、1 或 2"]
    right = norm(opts[ans])
    if right not in norm(memory["text"]):
        problems.append(f"正確答案「{opts[ans]}」在回憶原文裡找不到，答案要直接取自原文")
    if right and right in norm(item.get("q", "")):
        problems.append("題目裡出現了答案")
    for i, o in enumerate(opts):
        if i != ans and norm(o) and norm(o) in norm(memory["text"]) and norm(o) not in right:
            problems.append(f"錯的選項「{o}」也出現在原文裡，容易讓人以為它也是對的")
    return problems


def make_question(memory, tries=3):
    messages = [{"role": "user", "content": QUIZ_PROMPT.format(by=memory["by"], text=memory["text"])}]
    for attempt in range(tries):
        reply = ask(messages, temperature=0.5)
        try:
            item = parse_json(reply)
            problems = check_item(item, memory)
        except Exception as err:
            problems = [f"格式錯誤：{err}"]
        if not problems:
            quote = item.get("quote", "")
            if norm(quote) not in norm(memory["text"]) or not quote:
                quote = memory["text"]
            return {
                "q": item["q"], "opts": item["options"], "ans": item["answer"],
                "by": memory["by"], "src": memory["text"],
                "unlock": f"🎙️ {memory['by']}說：「{quote}」", "tries": attempt + 1,
            }
        print(f"[{memory['id']}] 第 {attempt + 1} 次出題不合格：", "；".join(problems))
        messages += [{"role": "assistant", "content": reply},
                     {"role": "user", "content": "這一題有問題：" + "；".join(problems) + "。請修正後重新輸出 JSON。"}]
    return None


def pick_memories(week, n=3):
    """依本週主題挑回憶：同主題優先（標籤篩選），不夠再用檢索分數補；盡量讓每位家人都有一題（對稱）。"""
    theme = THEMES[week % len(THEMES)]
    ranked = [m for _, m in index().search(f"{theme}的回憶", k=len(index().memories))]
    themed = [m for m in ranked if m.get("tag") == theme]
    random.Random(week).shuffle(themed)      # 同一週大家拿到同樣的題目
    others = [m for m in ranked if m.get("tag") != theme]
    picked = []
    for m in themed:                         # 1. 同主題、每位家人先各一則
        if m["by"] not in {p["by"] for p in picked}:
            picked.append(m)
    picked += [m for m in themed if m not in picked]   # 2. 同主題的其他回憶
    picked += others                         # 3. 不夠再用檢索分數最高的補
    return theme, picked[:n]


def quiz(week: float) -> str:
    """產生本週 3 題回憶問答，回傳 JSON 字串。"""
    week = int(week or 0)
    if not os.environ.get("GROQ_API_KEY"):
        return json.dumps({"error": "沒有 GROQ_API_KEY"}, ensure_ascii=False)
    try:
        theme, memories = pick_memories(week)
        items = [q for q in (make_question(m) for m in memories) if q]
        if not items:
            raise ValueError("三題都沒有通過檢查")
        return json.dumps({"week": week, "theme": theme, "method": index().method,
                           "model": MODEL, "items": items}, ensure_ascii=False)
    except Exception as err:
        print("出題失敗：", repr(err))
        return json.dumps({"error": str(err)}, ensure_ascii=False)


with gr.Blocks(title="暖暖") as demo:
    gr.Markdown("# 🐥 暖暖\n全家一起養的 AI 小雞。這是後端的測試頁，家人使用的是暖窩網頁。")
    with gr.Tab("💬 聊天"):
        gr.ChatInterface(
            fn=chat,
            api_name="chat",
            examples=[
                "[說話的人：Nelida；家人狀態：媽媽 10 分鐘前餵過我，爸爸 2 小時前陪我玩]\n家人今天還好嗎？",
                "幫我跟媽媽說我想她",
                "媽媽的滷肉怎麼做？",
            ],
        )
    with gr.Tab("🎲 回憶問答"):
        week_in = gr.Number(label="第幾週（不同週會換主題）", value=0, precision=0)
        btn = gr.Button("請暖暖出題")
        out = gr.JSON(label="題目")
        btn.click(lambda w: json.loads(quiz(w)), week_in, out, api_name=False)
        gr.api(quiz, api_name="quiz")

if __name__ == "__main__":
    demo.launch()
