"""07-5: 같은 질문을 두 번 했을 때 결론이 갈리면 사람에게 보내는 방법을 확인한다. 저장된 답변을 사용한다. (API 불필요)"""
import json

from util import HERE, golden

must = {i["id"] for i in golden if i.get("handoff")}
for model in ("gpt-6-luna", "gpt-6.1-terra"):
    a, b = ({r["id"]: r for r in json.loads((HERE.parent / f"ch06/results/exp6_{model}_{n}.json").read_text(encoding="utf-8"))} for n in (1, 2))
    key = lambda r: (r["r"].get("verdict"), r["r"].get("handoff"))
    split = {i for i in a if key(a[i]) != key(b[i])}
    wrong = {i for i in a if a[i]["outcome"] == "잘못된 안내"}
    print(f"[{model}] 결론이 갈린 질문 {len(split)}/80, 첫 답변의 잘못된 안내 {len(wrong)}건 중 {len(wrong & split)}건 발견. 놓친 질문 {sorted(wrong - split)}")
