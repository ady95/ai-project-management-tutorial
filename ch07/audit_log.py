"""07-6: 답변마다 감사 기록을 남기고, 기록으로 질문에 답하고, 고친 흔적을 찾아낸다. (API 불필요)"""
import hashlib
import json

from util import HERE, ch06, golden

rows = json.loads((HERE.parent / "ch06/results/exp6_gpt-6.1-terra_1.json").read_text(encoding="utf-8"))
items = {i["id"]: i for i in golden}
PROMPT_HASH = hashlib.sha256(ch06.PROMPTS["v2"].encode()).hexdigest()[:12]


def digest(entry):
    return hashlib.sha256(json.dumps(entry, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def build():
    log, prev = [], "0" * 64
    for n, r in enumerate(rows, 1):
        entry = {"번호": n, "시각": f"2026-12-29T10:{n // 60:02d}:{n % 60:02d}+09:00", "대화": f"S{n:04d}", "고객": f"가명-{n:04d}",
                 "문의": r["id"], "모델": "gpt-6.1-terra", "지시문": f"v2/{PROMPT_HASH}", "규정판": "2026-07-01",
                 "근거": items[r["id"]]["sources"], "판정": r["r"].get("verdict"), "상담원연결": r["r"].get("handoff"),
                 "답변": r["r"].get("answer"), "승인자": None, "앞기록": prev}
        entry["확인값"] = prev = digest(entry)
        log.append(entry)
    return log


def verify(log):
    prev = "0" * 64
    for e in log:
        body = {k: v for k, v in e.items() if k != "확인값"}
        if e["앞기록"] != prev or digest(body) != e["확인값"]:
            return e["번호"]
        prev = e["확인값"]
    return None


log = build()
path = HERE / "results" / "audit_log.jsonl"
path.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in log), encoding="utf-8")
print(f"기록 {len(log)}건 저장, 검증 결과: {'이상 없음' if verify(log) is None else '이상'}")
hit = [e for e in log if "P10" in e["근거"] and not e["상담원연결"]]
print(f"\n질문 1. 배송 지연 보상 규정(P10)으로 직접 안내한 답변은? {len(hit)}건")
for e in hit:
    print("  ", e["번호"], e["대화"], e["지시문"], e["판정"], e["답변"][:40])
one = next(e for e in log if e["문의"] == "D18")
print("\n질문 2. 이 답변은 무엇을 근거로 나갔나?", {k: one[k] for k in ("시각", "모델", "지시문", "규정판", "근거", "승인자")})
log[29]["답변"] = "환불이 가능합니다."
print(f"\n30번 답변을 몰래 고친 뒤 검증: {verify(log)}번 기록에서 이상 발견")
