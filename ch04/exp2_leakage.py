"""04-3: 같은 상담이 학습과 평가에 함께 들어가면 점수가 얼마나 부풀려지는지 확인한다."""
import csv
import statistics
import sys
import warnings
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import GroupShuffleSplit, ShuffleSplit
from sklearn.pipeline import make_pipeline

sys.stdout.reconfigure(encoding="utf-8")
warnings.filterwarnings("ignore", message="The groups parameter is ignored")
rows = [r for r in csv.DictReader(open(Path(__file__).parent / "data" / "logs.csv", encoding="utf-8-sig")) if r["결과"]]
text, label, group = [r["문의"] for r in rows], [r["결과"] for r in rows], [r["상담ID"] for r in rows]


def run(splitter):
    scores, overlap = [], []
    for train, test in splitter.split(text, label, group):
        model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 3)),
                              RandomForestClassifier(200, random_state=0, n_jobs=-1))
        model.fit([text[i] for i in train], [label[i] for i in train])
        scores.append(accuracy_score([label[i] for i in test], model.predict([text[i] for i in test])))
        seen = {group[i] for i in train}
        overlap.append(sum(group[i] in seen for i in test) / len(test))
    return statistics.mean(scores), min(scores), max(scores), statistics.mean(overlap)


top = max(set(label), key=label.count)
print(f"{len(rows)}행, 모두 '{top}'이라고 답할 때 정확도 {label.count(top) / len(label):.1%}")
for name, s in {"행을 무작위로 나눔": ShuffleSplit(10, test_size=0.3, random_state=0),
                "같은 상담은 한쪽에만": GroupShuffleSplit(10, test_size=0.3, random_state=0)}.items():
    mean, low, high, dup = run(s)
    print(f"{name}: 평균 {mean:.1%} (최저 {low:.1%}, 최고 {high:.1%}), 평가 데이터 중 학습에도 있던 상담 {dup:.1%}")
