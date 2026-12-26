"""Nghiên cứu đặc trưng và hình học không gian của Mô hình A (chỉ đọc dữ liệu và in, không ghi file).

Chạy (từ thư mục ml-service):  python -m app.analysis_a.feature_study

Tham số kNN giữ cố định như bản đang dùng (k = 7, uniform, euclidean), không chọn lại cho từng biến thể.
Mọi biến thể được chấm trên CÙNG các lần chia (kiểm thử chéo 5 phần, lặp 10 lần) nên so được từng cặp.
"""
from __future__ import annotations

import sys
import time

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import f1_score
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.data.features import BINARY, MODEL_A_FEATURES, NUMERIC, NUMERIC_LOG, build_model_a_preprocessor
from app.lifecycle.train import load_dataset
from app.models.classifier import RANDOM_STATE, build_pipeline

for _stream in (sys.stdout, sys.stderr):  # Windows: in tiếng Việt không lỗi mã hóa
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

N_SPLITS, N_REPEATS = 5, 10
KNN_PARAMS = {"n_neighbors": 7, "weights": "uniform", "metric": "euclidean"}
NOISE_COUNTS = (5, 10, 20, 50)
NOISE_DRAWS = 5  # số bộ cột nhiễu khác nhau cho mỗi mức
PERM_REPEATS = 5  # số lần xáo trộn mỗi cột trên mỗi phần chấm
HIGH_CORR = 0.6


def make_pipe(drop: tuple[str, ...] = (), extra: tuple[str, ...] = (), scale_binary: bool = False) -> Pipeline:
    """Pipeline như bản đang dùng nhưng bớt cột `drop`, thêm cột số `extra` (z-score), tùy chọn z-score cột 0/1."""
    parts = {name: step for name, step, _ in build_model_a_preprocessor().transformers}
    keep = lambda cols: [c for c in cols if c not in drop]  # noqa: E731
    prep = ColumnTransformer([
        ("log", parts["log"], keep(NUMERIC_LOG)),
        ("num", parts["num"], keep(NUMERIC) + list(extra)),
        ("bin", StandardScaler() if scale_binary else "passthrough", keep(BINARY)),
    ])
    return Pipeline([("prep", prep), ("knn", KNeighborsClassifier(**KNN_PARAMS))])


def cv_scores(pipe: Pipeline, df: pd.DataFrame, y: pd.Series) -> np.ndarray:
    """50 điểm macro-F1 trên các lần chia cố định (seed 42)."""
    cv = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    return cross_val_score(pipe, df, y, cv=cv, scoring="f1_macro", n_jobs=2)


def paired(scores: np.ndarray, base: np.ndarray) -> str:
    """Chênh ghép cặp. Khoảng 95% dùng hiệu chỉnh Nadeau-Bengio vì các phần học chồng lên nhau."""
    diff = scores - base
    se = np.sqrt((1 / len(diff) + 1 / (N_SPLITS - 1)) * diff.var(ddof=1))
    half = 2.01 * se  # t(49; 0,975)
    by_repeat = diff.reshape(N_REPEATS, N_SPLITS).mean(axis=1)
    mark = "rõ" if abs(diff.mean()) > half else "chưa rõ"
    return (f"{scores.mean():.4f}  chênh {diff.mean():+.4f}  KTC95 [{diff.mean() - half:+.4f}; {diff.mean() + half:+.4f}]"
            f"  giảm ở {int((by_repeat < 0).sum()):>2}/{N_REPEATS} lần lặp  {mark}")


def study_importance(df: pd.DataFrame, y: pd.Series, base: np.ndarray) -> None:
    print("\n(a1) BỎ TỪNG CỘT (học lại không có cột đó)")
    rows = [(f, cv_scores(make_pipe(drop=(f,)), df, y)) for f in MODEL_A_FEATURES]
    for f, s in sorted(rows, key=lambda r: r[1].mean()):
        print(f"  {f:<14} {paired(s, base)}")

    print(f"\n(a2) XÁO TRỘN TỪNG CỘT TRÊN PHẦN CHẤM ({N_SPLITS * N_REPEATS} phần x {PERM_REPEATS} lần xáo)")
    rng = np.random.default_rng(RANDOM_STATE)
    cv = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    drops = {f: [] for f in MODEL_A_FEATURES}
    for train, test in cv.split(df, y):
        pipe = build_pipeline().set_params(**{f"knn__{k}": v for k, v in KNN_PARAMS.items()})
        pipe.fit(df.iloc[train][MODEL_A_FEATURES], y.iloc[train])
        X_test, y_test = df.iloc[test][MODEL_A_FEATURES], y.iloc[test]
        ref = f1_score(y_test, pipe.predict(X_test), average="macro")
        for f in MODEL_A_FEATURES:
            # Gộp các bản xáo vào một lần predict cho nhanh
            copies = []
            for _ in range(PERM_REPEATS):
                c = X_test.copy()
                c[f] = rng.permutation(c[f].to_numpy())
                copies.append(c)
            preds = pipe.predict(pd.concat(copies)).reshape(PERM_REPEATS, -1)
            drops[f].append(ref - np.mean([f1_score(y_test, p, average="macro") for p in preds]))
    for f in sorted(drops, key=lambda k: -np.mean(drops[k])):
        print(f"  {f:<14} mất {np.mean(drops[f]):.4f}  (độ lệch giữa các phần {np.std(drops[f]):.4f})")


def study_correlation(df: pd.DataFrame, y: pd.Series, base: np.ndarray) -> None:
    X = df[MODEL_A_FEATURES].copy()
    X[NUMERIC_LOG] = np.log2(X[NUMERIC_LOG])  # tương quan trên đúng thang mô hình dùng
    corr = X.corr()
    print("\n(b) TƯƠNG QUAN PEARSON (RAM/SSD đã log2)")
    print(corr.round(2).to_string())
    pairs = [(corr.iloc[i, j], a, b) for i, a in enumerate(corr) for j, b in enumerate(corr) if i < j]
    pairs.sort(key=lambda p: -abs(p[0]))
    print(f"  Cặp |r| >= {HIGH_CORR}, kèm macro-F1 khi bỏ CẢ HAI cột:")
    for r, a, b in pairs:
        if abs(r) >= HIGH_CORR:
            print(f"  r={r:+.2f}  {a} + {b}: {paired(cv_scores(make_pipe(drop=(a, b)), df, y), base)}")
    eig = np.linalg.eigvalsh(corr.to_numpy())[::-1]
    print(f"  PCA trên 11 cột chuẩn hóa: {np.searchsorted(np.cumsum(eig) / eig.sum(), 0.9) + 1} thành phần giữ >= 90% phương sai;"
          f" số chiều hiệu dụng (tổng)^2/tổng bình phương = {eig.sum() ** 2 / (eig ** 2).sum():.1f}")


def study_distance_share(df: pd.DataFrame, y: pd.Series, base: np.ndarray) -> None:
    prep = build_model_a_preprocessor()
    Z = prep.fit_transform(df[MODEL_A_FEATURES])
    var = Z.var(axis=0)
    # Hai máy lấy ngẫu nhiên: E[(a-b)^2] = 2 x phương sai, nên tỷ trọng = phương sai / tổng phương sai
    share = var / var.sum()
    knn = KNeighborsClassifier(**KNN_PARAMS).fit(Z, y)
    idx = knn.kneighbors()[1]  # láng giềng của từng máy, không tính chính nó
    sq = ((Z[:, None, :] - Z[idx]) ** 2).sum(axis=(0, 1))
    print("\n(c) TỶ TRỌNG TRONG KHOẢNG CÁCH BÌNH PHƯƠNG (1.000 máy)")
    print(f"  {'cột':<14} {'phương sai':>10} {'cặp ngẫu nhiên':>15} {'với 7 láng giềng':>17}")
    for f, v, s, n in zip(MODEL_A_FEATURES, var, share, sq / sq.sum()):
        print(f"  {f:<14} {v:>10.3f} {s:>15.1%} {n:>17.1%}")
    print(f"  Chuẩn hóa cả 2 cột 0/1: {paired(cv_scores(make_pipe(scale_binary=True), df, y), base)}")


def contrast(Z: np.ndarray) -> tuple[float, float, float, float]:
    """Trung bình theo từng máy: gần nhất/trung bình, thứ 7/trung bình, xa nhất/trung bình, (xa nhất - gần nhất)/gần nhất (trung vị)."""
    d = np.sqrt(np.maximum(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(axis=2), 0))
    np.fill_diagonal(d, np.nan)
    mean, near, far = np.nanmean(d, axis=1), np.nanmin(d, axis=1), np.nanmax(d, axis=1)
    seventh = np.sort(d, axis=1)[:, 6]  # nan được xếp cuối
    ok = near > 0  # bỏ máy trùng khít (chia cho 0)
    return (float((near / mean).mean()), float((seventh / mean).mean()), float((far / mean).mean()),
            float(np.median((far[ok] - near[ok]) / near[ok])))


def study_dimensionality(df: pd.DataFrame, y: pd.Series, base: np.ndarray) -> None:
    print(f"\n(d) SỐ CHIỀU: thêm cột nhiễu N(0, 1), trung bình {NOISE_DRAWS} bộ nhiễu")
    print("  số cột | gần nhất/TB | thứ 7/TB | xa nhất/TB | trung vị (xa-gần)/gần | macro-F1")
    Z = build_model_a_preprocessor().fit_transform(df[MODEL_A_FEATURES])
    c = contrast(Z)
    print(f"  11 + {0:>2} | {c[0]:.3f} | {c[1]:.3f} | {c[2]:.3f} | {c[3]:.2f} | {base.mean():.4f}")
    for m in NOISE_COUNTS:
        ratios, scores = [], []
        for draw in range(NOISE_DRAWS):
            noise = np.random.default_rng(RANDOM_STATE + draw).normal(size=(len(df), m))
            names = tuple(f"noise_{i}" for i in range(m))
            data = pd.concat([df, pd.DataFrame(noise, columns=names, index=df.index)], axis=1)
            ratios.append(contrast(np.hstack([Z, noise])))
            scores.append(cv_scores(make_pipe(extra=names), data, y))
        c = np.mean(ratios, axis=0)
        print(f"  11 + {m:>2} | {c[0]:.3f} | {c[1]:.3f} | {c[2]:.3f} | {c[3]:.2f} | {paired(np.mean(scores, axis=0), base)}")


def study_price(df: pd.DataFrame, y: pd.Series, base: np.ndarray) -> None:
    print("\n(e) THÊM GIÁ (kiểm tra quyết định D-04)")
    data = df.assign(log_price=np.log2(df["price_vnd"]))
    for name in ("price_vnd", "log_price"):
        scores = cv_scores(make_pipe(extra=(name,)), data, y)
        print(f"  + {name:<10} {paired(scores, base)}")
    X = data[MODEL_A_FEATURES].copy()
    X[NUMERIC_LOG] = np.log2(X[NUMERIC_LOG])
    A = np.column_stack([np.ones(len(X)), X.to_numpy(dtype=float)])
    t = data["log_price"].to_numpy()
    resid = t - A @ np.linalg.lstsq(A, t, rcond=None)[0]
    print(f"  11 cột đã giải thích được R2 = {1 - resid.var() / t.var():.3f} của log2(giá) (hồi quy tuyến tính, khớp trên 1.000 máy)")


def main() -> int:
    start = time.time()
    df, _ = load_dataset()
    df = df.reset_index(drop=True)
    y = df["segment"]
    base = cv_scores(make_pipe(), df, y)
    # Biến thể gốc tự dựng phải trùng pipeline thật, nếu không mọi phép so đều vô nghĩa
    real = cv_scores(build_pipeline().set_params(**{f"knn__{k}": v for k, v in KNN_PARAMS.items()}), df, y)
    assert np.allclose(base, real), "Pipeline gốc không khớp build_pipeline()"
    print(f"GỐC: 11 cột, k=7, uniform, euclidean; {N_SPLITS} phần x {N_REPEATS} lần: macro-F1 = {base.mean():.4f} (độ lệch giữa các phần {base.std():.4f})")
    for study in (study_importance, study_correlation, study_distance_share, study_dimensionality, study_price):
        study(df, y, base)
    print(f"\nThời gian chạy: {time.time() - start:.0f} giây")
    return 0


if __name__ == "__main__":
    sys.exit(main())
