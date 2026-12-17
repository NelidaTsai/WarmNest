"""家庭回憶庫的檢索（RAG 的 R）

有安裝 sentence-transformers 時用多語言向量模型（Colab 會安裝）；
沒有時改用「中文字二字組」的簡易向量，讓程式在任何地方都能跑。
"""
import json
import math
from collections import Counter
from pathlib import Path

EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def load_memories(path=Path(__file__).parent / "memories.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))["memories"]


def _bigrams(text):
    chars = [c for c in text if not c.isspace()]
    return Counter(a + b for a, b in zip(chars, chars[1:]))


def _cosine(a, b):
    dot = sum(v * b.get(k, 0) for k, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


class MemoryIndex:
    def __init__(self, memories, use_embeddings=True):
        self.memories = memories
        self.texts = [f"{m['tag']}：{m['by']}說，{m['text']}" for m in memories]
        self.model = None
        if use_embeddings:
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(EMBED_MODEL)
                self.vectors = self.model.encode(self.texts, normalize_embeddings=True)
            except Exception as err:  # 沒裝套件或下載失敗
                print("向量模型無法使用，改用簡易檢索：", repr(err))
                self.model = None
        if self.model is None:
            self.vectors = [_bigrams(t) for t in self.texts]
        # 兩種方法的分數範圍不同，門檻分開設定
        self.threshold = 0.45 if self.model is not None else 0.12
        self.method = "向量檢索" if self.model is not None else "二字組檢索"

    def search(self, query, k=3):
        """回傳 [(分數, 回憶)]，分數高到低。"""
        if self.model is not None:
            q = self.model.encode([query], normalize_embeddings=True)[0]
            scores = [float(q @ v) for v in self.vectors]
        else:
            q = _bigrams(query)
            scores = [_cosine(q, v) for v in self.vectors]
        ranked = sorted(zip(scores, self.memories), key=lambda x: -x[0])
        return ranked[:k]

    def relevant(self, query, k=2):
        """只回傳夠相關的回憶，給聊天用。"""
        return [m for s, m in self.search(query, k) if s >= self.threshold]
