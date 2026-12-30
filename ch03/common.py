"""03장 실험 공통 코드. OpenAI 또는 OpenAI 호환 API를 사용한다."""
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv(usecwd=True))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).parent
MODEL = os.getenv("OPENAI_MODEL", "")
EMBED_MODEL = os.getenv("EMBED_SERVER_MODEL", "text-embedding-3-small")


# 실제로 호출할 때 연결을 만든다. 저장된 결과만 읽는 실습은 API 키 없이 실행된다.
@lru_cache(maxsize=None)
def llm_client():
    return OpenAI(timeout=60, max_retries=2)


@lru_cache(maxsize=None)
def embed_client():
    """임베딩 서버를 따로 쓰는 경우에만 EMBED_BASE_URL을 지정한다."""
    url = os.getenv("EMBED_BASE_URL")
    if not url:
        return llm_client()
    return OpenAI(base_url=url.rstrip("/").removesuffix("/v1") + "/v1", api_key=os.getenv("EMBED_API_KEY", "not-needed"))


def load(name):
    return json.loads((HERE / "data" / name).read_text(encoding="utf-8"))


def save(name, data):
    path = HERE / "results" / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def chat(messages, model=None, tools=None):
    """한 번 호출하고 메시지, 토큰, 걸린 시간을 돌려준다."""
    start = time.perf_counter()
    kwargs = {"tools": tools} if tools else {}
    res = llm_client().chat.completions.create(model=model or MODEL, messages=messages, **kwargs)
    usage = {"in": res.usage.prompt_tokens, "out": res.usage.completion_tokens,
             "sec": time.perf_counter() - start, "calls": 1}
    return res.choices[0].message, usage


def add_usage(a, b):
    return {k: a[k] + b[k] for k in a}


def parse_json(text):
    found = re.search(r"\{.*\}", text or "", re.S)
    try:
        return json.loads(found.group(0)) if found else {}
    except json.JSONDecodeError:
        return {}


def parallel(fn, items, workers=int(os.getenv("WORKERS", "4"))):
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(fn, items))


def embed(texts):
    res = embed_client().embeddings.create(model=EMBED_MODEL, input=texts, encoding_format="float")
    return [d.embedding for d in sorted(res.data, key=lambda d: d.index)]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)


class PolicySearch:
    def __init__(self):
        self.docs = load("policies.json")
        self.vectors = embed([f"{d['title']}\n{d['text']}" for d in self.docs])

    def top(self, query, k=3):
        q = embed([query])[0]
        order = sorted(range(len(self.docs)), key=lambda i: -cosine(q, self.vectors[i]))
        return [self.docs[i] for i in order[:k]]


def as_text(docs):
    return "\n".join(f"[{d['id']}] {d['title']}: {d['text']}" for d in docs)
