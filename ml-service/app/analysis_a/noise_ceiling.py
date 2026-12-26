"""Mức tham chiếu do nhiễu nhãn và đường cong học của Mô hình A.

Chạy (từ thư mục ml-service):  python -m app.analysis_a.noise_ceiling
Chỉ đọc dữ liệu và in kết quả, không ghi gì vào data hay artifacts.

Nhãn trong catalog = công thức điểm + nhiễu N(0; 0,32) (data/generate_catalog.py, assign_segment). Nhiễu là ngẫu nhiên
nên không mô hình nào đoán được; file này đo điểm kỳ vọng của người biết đúng công thức (kể cả giá, thứ Mô hình A không dùng).
Đây là mức tham chiếu, không phải chặn trên: trên một tập nhỏ, mô hình khác vẫn có thể vượt.
"""
from __future__ import annotations

import importlib.util
import random
import sys
import time

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score, recall_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict, train_test_split

from app.data.features import MODEL_A_FEATURES
from app.lifecycle.train import DATA_DIR, load_dataset
from app.models.classifier import RANDOM_STATE, build_pipeline

LABELS = ["CREATOR", "GAMING", "OFFICE", "ULTRABOOK"]
SCORE_ORDER = ["GAMING", "CREATOR", "ULTRABOOK", "OFFICE"]  # đúng thứ tự `scores` trong assign_segment
NOISE_STD = 0.32  # độ lệch chuẩn của nhiễu gán nhãn trong assign_segment
N_MONTE_CARLO = 20_000  # số lần gieo nhiễu để ước lượng xác suất từng nhãn
N_SCORED = 1_000  # số bộ nhãn giả lập đem chấm điểm
N_CV_REPEATS = 10  # số lần chia lại 5 phần
LEARNING_SIZES = (100, 200, 400, 600, 800)
N_LEARNING_REPEATS = 30


def load_generator():
    """Nạp data/generate_catalog.py như thư viện: main() không chạy nên không ghi file dữ liệu nào."""
    old_flag, sys.dont_write_bytecode = sys.dont_write_bytecode, True  # không tạo __pycache__ trong data/
    try:
        spec = importlib.util.spec_from_file_location("generate_catalog", DATA_DIR / "generate_catalog.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = old_flag
    return module


def clean_scores(df: pd.DataFrame, gen) -> np.ndarray:
    """Điểm KHÔNG nhiễu của 4 phân khúc (cột theo SCORE_ORDER), viết lại từ assign_segment."""
    cpu_pm = df["cpu_model"].map({c[1]: c[2] for c in gen.CPUS})
    gpu_pm = df["gpu_model"].map({g[1]: g[2] for g in gen.GPUS})
    dedicated = df["gpu_model"].map({g[1]: g[3] == "dgpu" for g in gen.GPUS}).astype(float)
    cpu_n, gpu_n = cpu_pm / cpu_pm_max(gen), gpu_pm / max(g[2] for g in gen.GPUS)
    refresh, weight = df["refresh_hz"], df["weight_kg"]

    gaming = 2.8 * gpu_n + 0.8 * cpu_n + (refresh >= 144) + 0.6 * dedicated - 0.6 * (weight < 1.6)
    creator = (1.5 * cpu_n + 1.2 * gpu_n + df["srgb_100"] + 0.7 * (df["ppi"] > 190)
               + 0.5 * (df["ram_gb"] >= 32) - 0.6 * (refresh >= 165))
    ultra = (2.2 * (2.10 - weight).clip(lower=0) + 0.5 * (df["battery_wh"] >= 58)
             + 0.4 * (1 - dedicated) + 0.45 * (df["screen_inch"] <= 14.5))
    office = (1.6 * (1 - cpu_n) + 0.7 * (1 - dedicated) + 0.6 * (df["price_vnd"] < 18_000_000)
              + 0.4 * (refresh <= 60) + 0.3 * (1 - df["srgb_100"]) - 0.9 * (1.35 - weight).clip(lower=0))
    return np.column_stack([gaming, creator, ultra, office]).astype(float)


def cpu_pm_max(gen) -> int:
    return max(c[2] for c in gen.CPUS)


def pick(scores: np.ndarray) -> np.ndarray:
    return np.array(SCORE_ORDER)[scores.argmax(axis=-1)]


def verify_reconstruction(df: pd.DataFrame, scores: np.ndarray, gen) -> tuple[int, int, float]:
    """Kiểm chứng: sinh lại 1.000 máy trong bộ nhớ (seed 42), ghi lại 4 số nhiễu thật của từng máy, rồi cộng vào `scores`.

    Trả về (số máy sinh lại trùng CSV, số nhãn dựng lại trùng CSV, độ lệch chuẩn của nhiễu thật)."""
    random.seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)
    cpu_max, gpu_max = cpu_pm_max(gen), max(g[2] for g in gen.GPUS)
    original_normal = np.random.normal
    machines, noises, idx = [], [], 1
    while len(machines) < len(df):
        m = gen.build_machine(idx)
        idx += 1
        if m is None:
            continue
        drawn: list[float] = []

        def recording_normal(*args, **kwargs):
            value = original_normal(*args, **kwargs)
            drawn.append(value)
            return value

        np.random.normal = recording_normal  # chỉ ghi lại, không đổi giá trị
        try:
            m["segment"] = gen.assign_segment(m, cpu_max, gpu_max)
        finally:
            np.random.normal = original_normal
        m["series"], m["name"] = gen.assign_series_name(m, len(machines) + 1)
        machines.append(m)
        noises.append(drawn)
    regenerated, noise = pd.DataFrame(machines), np.array(noises)
    cols = ["sku", "name", "cpu_model", "gpu_model", "ram_gb", "ssd_gb", "screen_inch", "resolution", "refresh_hz",
            "srgb_100", "weight_kg", "battery_wh", "price_vnd", "segment"]
    same_rows = int((regenerated[cols].to_numpy() == df[cols].to_numpy()).all(axis=1).sum())
    same_labels = int((pick(scores + noise) == df["segment"].to_numpy()).sum())
    return same_rows, same_labels, float(noise.std())


def describe(y_true, y_pred) -> str:
    recalls = recall_score(y_true, y_pred, labels=LABELS, average=None)
    return (f"macro-F1={f1_score(y_true, y_pred, average='macro'):.4f}  accuracy={accuracy_score(y_true, y_pred):.4f}  recall: "
            + "  ".join(f"{label}={r:.3f}" for label, r in zip(LABELS, recalls)))


def simulate_labels(scores: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """n bộ nhãn giả lập (mã 0-3 theo SCORE_ORDER), mỗi bộ là một lần gán nhãn với nhiễu mới."""
    out = np.empty((n, len(scores)), dtype=np.int8)
    for i in range(n):
        out[i] = (scores + rng.normal(0, NOISE_STD, scores.shape)).argmax(axis=1)
    return out


def monte_carlo(scores: np.ndarray) -> dict:
    rng = np.random.default_rng(RANDOM_STATE)
    votes = simulate_labels(scores, N_MONTE_CARLO, rng)
    proba = np.column_stack([(votes == c).mean(axis=0) for c in range(4)])
    best = proba.argmax(axis=1)  # nhãn xác suất cao nhất của từng máy
    first, second = simulate_labels(scores, N_SCORED, rng), simulate_labels(scores, N_SCORED, rng)
    creator = SCORE_ORDER.index("CREATOR")
    return {
        "best": np.array(SCORE_ORDER)[best],
        "same_as_clean": float((best == scores.argmax(axis=1)).mean()),
        "accuracy_theory": float(proba.max(axis=1).mean()),
        "f1": np.array([f1_score(y, best, average="macro") for y in first]),
        "accuracy": np.array([(y == best).mean() for y in first]),
        "recall_creator": np.array([(best[y == creator] == creator).mean() for y in first]),
        "agree": np.array([(a == b).mean() for a, b in zip(first, second)]),
        "agree_f1": np.array([f1_score(a, b, average="macro") for a, b in zip(first, second)]),
        "kappa": np.array([cohen_kappa_score(a, b) for a, b in zip(first, second)]),
        "agree_theory": float((proba ** 2).sum(axis=1).mean()),
    }


def knn_pipeline():
    """Tham số của mô hình đang dùng (k = 7, uniform, euclidean)."""
    return build_pipeline().set_params(knn__n_neighbors=7, knn__weights="uniform", knn__metric="euclidean")


def repeated_cv(X: pd.DataFrame, y_fit: np.ndarray, y_score: np.ndarray) -> np.ndarray:
    """Học theo y_fit, chấm theo y_score; mỗi dòng là (macro-F1, accuracy, recall CREATOR) của một lần chia 5 phần."""
    rows = []
    for r in range(N_CV_REPEATS):
        cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE + r)
        pred = cross_val_predict(knn_pipeline(), X, y_fit, cv=cv, n_jobs=2)
        rows.append((f1_score(y_score, pred, average="macro"), accuracy_score(y_score, pred),
                     recall_score(y_score, pred, labels=["CREATOR"], average=None)[0]))
    return np.array(rows)


def learning_curve(X: pd.DataFrame, y: pd.Series) -> list[tuple]:
    """Mỗi lần lặp giữ riêng 200 máy thi; lấy n máy từ 800 máy còn lại, giữ tỷ lệ phân khúc."""
    results: dict[int, list] = {n: [] for n in LEARNING_SIZES}
    for r in range(N_LEARNING_REPEATS):
        X_pool, X_test, y_pool, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=r)
        for n in LEARNING_SIZES:
            if n == len(X_pool):
                X_n, y_n = X_pool, y_pool
            else:
                X_n, _, y_n, _ = train_test_split(X_pool, y_pool, train_size=n, stratify=y_pool, random_state=r)
            fixed = knn_pipeline().fit(X_n, y_n).predict(X_test)
            search = GridSearchCV(knn_pipeline(), {"knn__n_neighbors": [1, 3, 5, 7, 9, 11, 15, 21]}, scoring="f1_macro",
                                  cv=StratifiedKFold(5, shuffle=True, random_state=r), n_jobs=2).fit(X_n, y_n)
            tuned = search.predict(X_test)
            results[n].append([
                f1_score(y_test, fixed, average="macro"), recall_score(y_test, fixed, labels=["CREATOR"], average=None)[0],
                f1_score(y_test, tuned, average="macro"), recall_score(y_test, tuned, labels=["CREATOR"], average=None)[0],
                search.best_params_["knn__n_neighbors"],
            ])
    return [(n, np.array(v)) for n, v in results.items()]


def main() -> int:
    start = time.time()
    df, _ = load_dataset()
    gen = load_generator()
    X, y = df[MODEL_A_FEATURES], df["segment"]
    scores = clean_scores(df, gen)

    same_rows, same_labels, noise_std = verify_reconstruction(df, scores, gen)
    print("=== Kiểm chứng việc dựng lại công thức ===")
    print(f"Máy sinh lại trùng CSV: {same_rows}/{len(df)}; điểm dựng lại + nhiễu thật ra đúng nhãn CSV: {same_labels}/{len(df)};"
          f" độ lệch chuẩn nhiễu thật: {noise_std:.4f}")
    if same_rows != len(df) or same_labels != len(df):
        print("CẢNH BÁO: công thức dựng lại không khớp dữ liệu, các số bên dưới không dùng được.")
        return 1

    y_clean = pick(scores)
    print("\n=== (a) Nhãn không nhiễu so với nhãn trong CSV ===")
    print(describe(y, y_clean))
    print(f"Số máy bị nhiễu làm đổi nhãn: {(y_clean != y).sum()}/{len(df)}")
    print(pd.crosstab(y.rename("nhãn CSV"), pd.Series(y_clean, name="không nhiễu")).to_string())

    mc = monte_carlo(scores)

    def show(name: str, v: np.ndarray) -> None:
        print(f"{name:<52} {v.mean():.4f} (95%: {np.percentile(v, 2.5):.4f} đến {np.percentile(v, 97.5):.4f})")

    print(f"\n=== (b) Monte Carlo ({N_MONTE_CARLO} lần gieo nhiễu, {N_SCORED} bộ nhãn đem chấm) ===")
    print(f"Nhãn xác suất cao nhất trùng nhãn không nhiễu: {mc['same_as_clean']:.1%} số máy")
    print("Nhãn xác suất cao nhất, chấm trên CSV: " + describe(y, mc["best"]))
    show("Mức tham chiếu (biết công thức và giá), macro-F1", mc["f1"])
    show(f"Trần kỳ vọng, accuracy (lý thuyết {mc['accuracy_theory']:.4f})", mc["accuracy"])
    show("Mức tham chiếu, recall CREATOR (không phải trần)", mc["recall_creator"])
    show(f"Hai lần gán độc lập, đồng thuận (lý thuyết {mc['agree_theory']:.4f})", mc["agree"])
    show("Hai lần gán độc lập, macro-F1", mc["agree_f1"])
    show("Hai lần gán độc lập, Cohen's kappa (MÔ PHỎNG)", mc["kappa"])

    print(f"\n=== (c) kNN k=7/uniform/euclidean, 5 phần x {N_CV_REPEATS} lần chia, trung bình (độ lệch) ===")
    for name, y_fit, y_score in (("học nhãn CSV, chấm nhãn CSV", y, y), ("học nhãn CSV, chấm nhãn không nhiễu", y, y_clean),
                                 ("học và chấm nhãn không nhiễu", y_clean, y_clean)):
        m = repeated_cv(X, np.asarray(y_fit), np.asarray(y_score))
        print(f"{name:<38} macro-F1={m[:, 0].mean():.4f} ({m[:, 0].std():.4f})  accuracy={m[:, 1].mean():.4f} ({m[:, 1].std():.4f})"
              f"  recall CREATOR={m[:, 2].mean():.3f} ({m[:, 2].std():.3f})")

    print(f"\n=== (d) Đường cong học, {N_LEARNING_REPEATS} lần lặp, thi trên 200 máy; trung bình (độ lệch) ===")
    print(f"{'n':>4} | {'k=7: macro-F1':>16} {'recall CREATOR':>16} | {'chọn lại k: macro-F1':>21} {'recall CREATOR':>16} {'k trung vị':>10}")
    for n, v in learning_curve(X, y):
        mean, std = v.mean(axis=0), v.std(axis=0)
        print(f"{n:>4} | {mean[0]:>8.4f} ({std[0]:.4f}) {mean[1]:>8.3f} ({std[1]:.3f}) | {mean[2]:>12.4f} ({std[2]:.4f})"
              f" {mean[3]:>8.3f} ({std[3]:.3f}) {np.median(v[:, 4]):>10.0f}")
    print(f"\nThời gian chạy: {time.time() - start:.0f} giây")
    return 0


if __name__ == "__main__":
    sys.exit(main())
