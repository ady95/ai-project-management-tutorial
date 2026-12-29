"""06-7: 저장된 평가 결과로 HTML 대시보드 한 장을 만든다. (API 불필요) 사용: python exp7_dashboard.py"""
import re
from html import escape

from util import HERE, load, load_result

C, items = load("criteria.json"), {i["id"]: i for i in load("golden.json")}
MUST_HANDOFF = {k for k, i in items.items() if i.get("handoff")}
models = {}
for p in sorted((HERE / "results").glob("exp6_*.json")):
    name, run = re.fullmatch(r"exp6_(.+)_(\d+)", p.stem).groups()
    models.setdefault(name, []).append(load_result(p.name))


def rate(rows):
    return sum(r["ok"] for r in rows) / len(rows)


def p95(rows):
    secs = sorted(r["usage"]["sec"] for r in rows)
    return secs[int(len(secs) * 0.95) - 1]


def summary(runs):
    rows, a = [r for run in runs for r in run], C["가정"]
    need = [r for r in rows if r["id"] in MUST_HANDOFF]
    tokens = lambda k: sum(r["usage"][k] for r in rows) / len(rows)
    cost = (tokens("in") * a["입력 100만 토큰(원)"] + tokens("out") * a["출력 100만 토큰(원)"]) / 1e6 * a["문의 한 건당 답변 횟수"]
    split = {s: [r for r in rows if r["split"] == s] for s in ("개선용", "확인용")}
    return {"values": [min(rate([r for r in rows if r["type"] == t]) for t in ("배송", "교환·환불")),
                       sum(r["r"].get("handoff") is True for r in need) / len(need),
                       sum(r["outcome"] == "잘못된 안내" for r in rows) / len(rows),
                       max(p95(run) for run in runs), cost],
            "split": {s: (sum(r["ok"] for r in v), len(v)) for s, v in split.items()},
            "p95": [p95(run) for run in runs], "runs": len(runs),
            "wrong": sorted({(r["id"], r["outcome"], r["r"].get("answer", "")) for r in rows if not r["ok"]})}


S = {m: summary(r) for m, r in models.items()}
GATES = [k for k in C if k != "가정"]
SHOW = ["{:.1%}", "{:.1%}", "{:.1%}", "{:.1f}초", "{:.0f}원"]
passed = {m: [v >= C[g] if n < 2 else v <= C[g] for n, (g, v) in enumerate(zip(GATES, s["values"]))] for m, s in S.items()}

if __name__ == "__main__":
    for m, s in S.items():
        print(m, f"({s['runs']}회)")
        for g, f, v, ok in zip(GATES, SHOW, s["values"], passed[m]):
            print("  ", "충족" if ok else "미달", g, f.format(v))
        print("   ", s["split"], "95% 지점:", [round(x, 1) for x in s["p95"]])

    def cell(v, f, ok):
        return f'<td><span class="{"ok" if ok else "no"}">{"●" if ok else "▲"}</span> {f.format(v)} <small>{"충족" if ok else "미달"}</small></td>'

    goal = lambda n, g: f"{SHOW[n].format(C[g])} {'이상' if n < 2 else '이하'}"
    head = "".join(f"<th>{escape(m)}<br><small>80문항 × {s['runs']}회</small></th>" for m, s in S.items())
    gates = "".join(f"<tr><th>{escape(g)}</th><td>{goal(n, g)}</td>" + "".join(
        cell(s["values"][n], SHOW[n], passed[m][n]) for m, s in S.items()) + "</tr>" for n, g in enumerate(GATES))
    bars = "".join(f'<div class="row"><b>{escape(m)}</b><div>' + "".join(
        f'<div class="track" data-tip="{escape(m)} · {k} {a}/{b}"><i class="s{n}" style="width:{a / b * 85:.2f}%"></i><span>{a / b:.1%}</span></div>'
        for n, (k, (a, b)) in enumerate(s["split"].items())) + "</div></div>" for m, s in S.items())
    top = 12
    dots = "".join(f'<div class="row"><b>{escape(m)}</b><div class="lane"><u style="left:{C[GATES[3]] / top:.2%}"></u>' + "".join(
        f'<em style="left:{x / top:.2%}" data-tip="{escape(m)} · {n}회차 {x:.1f}초"></em>' for n, x in enumerate(s["p95"], 1))
        + "</div></div>" for m, s in S.items())
    wrong = "".join(f"<tr><td>{escape(m)}</td><td>{i}</td><td>{o}</td><td>{escape(items[i]['q'])}</td><td>{escape(a)}</td></tr>"
                    for m, s in S.items() for i, o, a in s["wrong"])
    verdict = " ".join(f"<li><b>{escape(m)}</b> 기준 {len(GATES)}개 중 {sum(passed[m])}개 충족"
                       + "".join(f" · 미달: {escape(g)}" for g, ok in zip(GATES, passed[m]) if not ok) + "</li>" for m in S)
    html = (HERE / "dashboard_template.html").read_text(encoding="utf-8")
    for key, value in {"VERDICT": verdict, "HEAD": head, "GATES": gates, "BARS": bars, "DOTS": dots, "WRONG": wrong}.items():
        html = html.replace("{{" + key + "}}", value)
    (HERE / "dashboard.html").write_text(html, encoding="utf-8")
    print("dashboard.html 저장")
