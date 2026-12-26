"""So sánh Mô hình A (kNN) với 6 thuật toán khác và đo độ tin cậy thống kê của điểm số.

Chạy (từ thư mục ml-service):  python -m app.analysis_a.compare_algorithms
Chỉ đọc dữ liệu và in kết quả, không ghi gì vào artifacts. Chạy mất vài phút.
"""
from __future__ import annotations

import time
import warnings

import joblib
import numpy as np
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, make_scorer, recall_score
from sklearn.model_selection import (
    GridSearchCV, RepeatedStratifiedKFold, StratifiedKFold, cross_val_score, cross_validate, train_test_split,
)
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from app.data.features import MODEL_A_FEATURES, build_model_a_preprocessor
from app.lifecycle.train import ARTIFACTS_DIR, load_dataset
from app.models.classifier import PARAM_GRID, RANDOM_STATE, build_pipeline

N_JOBS = 2
N_SPLITS, N_REPEATS = 5, 10  # 5 phần x 10 lần chia = 50 lần chấm
N_BOOT = 10_000
SCORING = {
    "f1": "f1_macro",
    "rec": make_scorer(recall_score, labels=["CREATOR"], average="macro", zero_division=0),
}


def knn(k: int = 7, weights: str = "uniform", metric: str = "euclidean") -> Pipeline:
    """kNN với tham số cho trước; mặc định là bộ đang dùng."""
    return build_pipeline().set_params(knn__n_neighbors=k, knn__weights=weights, knn__metric=metric)


def other_models() -> dict[str, Pipeline]:
    """6 thuật toán đối chứng, tham số MẶC ĐỊNH của scikit-learn, cùng bước tiền xử lý với kNN."""
    rs = RANDOM_STATE
    models = {
        "LogisticRegression": LogisticRegression(max_iter=2000),  # chỉ tăng số vòng lặp để hội tụ
        "SVM-RBF": SVC(),
        "RandomForest": RandomForestClassifier(random_state=rs),
        "HistGradientBoosting": HistGradientBoostingClassifier(random_state=rs),
        "DecisionTree": DecisionTreeClassifier(random_state=rs),
        "GaussianNB": GaussianNB(),
    }
    return {n: Pipeline([("prep", build_model_a_preprocessor()), ("clf", m)]) for n, m in models.items()}


def corrected_ci(diff: np.ndarray) -> tuple[float, float, float, float]:
    """Chênh lệch ghép cặp, khoảng tin cậy 95% và p-value theo hiệu chỉnh Nadeau-Bengio (2003).

    50 lần chấm dùng chung dữ liệu học nên không độc lập; thêm n_test/n_train vào phương sai để không quá tự tin."""
    n = len(diff)
    se = np.sqrt(diff.var(ddof=1) * (1 / n + 1 / (N_SPLITS - 1)))
    half = stats.t.ppf(0.975, n - 1) * se
    p = 2 * stats.t.sf(abs(diff.mean()) / se, n - 1)
    return float(diff.mean()), float(diff.mean() - half), float(diff.mean() + half), float(p)


def compare(X, y) -> None:
    print("\n(a) So sánh thuật toán: 5 phần x 10 lần trên 1.000 máy")
    cv = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    base = None
    print(f"{'mô hình':<22}{'macro-F1':>9}{'độ lệch':>9}{'recall CR':>11}{'hiệu với kNN':>14}{'KTC 95%':>20}{'p':>8}")
    for name, pipe in {"kNN (đang dùng)": knn(), **other_models()}.items():
        r = cross_validate(pipe, X, y, cv=cv, scoring=SCORING, n_jobs=N_JOBS)  # cv có seed: mọi mô hình cùng các phần
        f1, rec = r["test_f1"], r["test_rec"]
        line = f"{name:<22}{f1.mean():>9.4f}{f1.std(ddof=1):>9.4f}{rec.mean():>11.3f}"
        if base is None:
            base = f1
        else:
            d, lo, hi, p = corrected_ci(f1 - base)
            line += f"{d:>+14.4f}{f'[{lo:+.4f}; {hi:+.4f}]':>20}{p:>8.3f}"
        print(line, flush=True)


def nested_cv(X, y) -> None:
    print("\n(b) Nested CV cho kNN: vòng trong dò 64 tổ hợp, vòng ngoài 5 phần chỉ để chấm")
    inner = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    outer = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    search = GridSearchCV(build_pipeline(), PARAM_GRID, cv=inner, scoring="f1_macro", n_jobs=N_JOBS)
    r = cross_validate(search, X, y, cv=outer, scoring=SCORING, return_estimator=True)
    for i, (est, f1) in enumerate(zip(r["estimator"], r["test_f1"]), 1):
        p = est.best_params_
        print(f"  phần {i}: k={p['knn__n_neighbors']:<3}{p['knn__weights']:<9}{p['knn__metric']:<10}"
              f" điểm vòng trong={est.best_score_:.4f}  điểm vòng ngoài={f1:.4f}")
    inner_mean = np.mean([e.best_score_ for e in r["estimator"]])
    print(f"  vòng trong TB={inner_mean:.4f}  vòng ngoài TB={r['test_f1'].mean():.4f} (độ lệch {r['test_f1'].std(ddof=1):.4f})"
          f"  recall CREATOR={r['test_rec'].mean():.3f}")


def bootstrap(X, y) -> None:
    version = (ARTIFACTS_DIR / "LATEST").read_text(encoding="utf-8").strip()
    model = joblib.load(ARTIFACTS_DIR / version / "model.joblib")
    _, X_te, _, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)  # như train.py
    yt, yp = y_te.to_numpy(), model.predict(X_te)
    rng = np.random.default_rng(RANDOM_STATE)
    labels = list(model.classes_)

    def score(t, p):
        return (f1_score(t, p, average="macro", labels=labels, zero_division=0), float((p[t == "CREATOR"] == "CREATOR").mean()))

    groups = [np.flatnonzero(yt == c) for c in labels]
    boot = []
    for _ in range(N_BOOT):  # rút lại có hoàn lại trong từng lớp, giữ số máy mỗi phân khúc
        i = np.concatenate([rng.choice(g, len(g)) for g in groups])
        boot.append(score(yt[i], yp[i]))
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    f1, rec = score(yt, yp)
    n_cr = int((yt == "CREATOR").sum())
    wilson = stats.binomtest(int(((yt == "CREATOR") & (yp == "CREATOR")).sum()), n_cr).proportion_ci(method="wilson")
    print(f"\n(c) Bootstrap phân tầng {N_BOOT} lần trên {len(yt)} máy thi, mô hình {version}")
    print(f"  macro-F1={f1:.4f}  KTC 95% [{lo[0]:.3f}; {hi[0]:.3f}]")
    print(f"  recall CREATOR={rec:.3f} ({n_cr} máy)  KTC 95% [{lo[1]:.3f}; {hi[1]:.3f}]  Wilson [{wilson.low:.3f}; {wilson.high:.3f}]")


def two_configs(X, y) -> None:
    print("\n(d) Hai cấu hình kNN, macro-F1 5 phần trên 1.000 máy")
    one = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)  # cách chia của evaluate.py, ablation.py
    rep = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    many = {}
    for name, pipe in {"k=7 uniform euclidean": knn(), "k=15 distance euclidean": knn(15, "distance")}.items():
        s = cross_val_score(pipe, X, y, cv=one, scoring="f1_macro", n_jobs=N_JOBS)
        many[name] = cross_val_score(pipe, X, y, cv=rep, scoring="f1_macro", n_jobs=N_JOBS)
        print(f"  {name:<26} 5 phần: {s.mean():.4f} (độ lệch {s.std():.4f})   5 x 10: {many[name].mean():.4f}")
    a, b = many.values()
    d, lo, hi, p = corrected_ci(b - a)
    print(f"  k=15 trừ k=7 (5 x 10): {d:+.4f}  KTC 95% [{lo:+.4f}; {hi:+.4f}]  p={p:.3f}")


def main() -> None:
    warnings.filterwarnings("ignore", category=FutureWarning)
    start = time.time()
    df, _ = load_dataset()  # train.py đã ép in UTF-8
    X, y = df[MODEL_A_FEATURES], df["segment"]
    for step in (compare, nested_cv, bootstrap, two_configs):
        t = time.time()
        step(X, y)
        print(f"  [{step.__name__}: {time.time() - t:.0f} giây]", flush=True)
    print(f"\nTổng thời gian: {time.time() - start:.0f} giây")


if __name__ == "__main__":
    main()
