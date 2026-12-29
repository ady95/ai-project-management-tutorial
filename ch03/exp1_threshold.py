"""03-1: 불량 검출에서 정확도의 함정과 임계값의 효과 (합성 데이터)"""
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = make_classification(n_samples=20000, n_features=12, n_informative=5, weights=[0.97],
                           class_sep=1.8, flip_y=0.005, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, stratify=y, random_state=42)
prob = LogisticRegression(max_iter=1000).fit(X_train, y_train).predict_proba(X_test)[:, 1]

print(f"검사 {len(y_test)}개, 실제 불량 {y_test.sum()}개")
print(f"모두 정상으로 판정: 정확도 {(y_test == 0).mean():.1%}, 놓친 불량 {y_test.sum()}개")
for t in (0.5, 0.2, 0.1, 0.05):
    pred = prob >= t
    missed = int(((pred == 0) & (y_test == 1)).sum())
    false_alarm = int(((pred == 1) & (y_test == 0)).sum())
    print(f"임계값 {t}: 정확도 {(pred == y_test).mean():.1%}, 놓친 불량 {missed}개, 잘못된 경보 {false_alarm}개")
