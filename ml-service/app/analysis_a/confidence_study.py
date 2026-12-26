"""Độ tin cậy của Mô hình A: hiệu chuẩn, ngưỡng 0,6, máy lạ, độ bền, tốc độ.

Chạy (từ thư mục ml-service):  python -m app.analysis_a.confidence_study
Chỉ đọc dữ liệu và in kết quả, không ghi gì vào artifacts.
"""
from __future__ import annotations

import sys
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from app.data.features import MODEL_A_FEATURES
from app.lifecycle.train import ARTIFACTS_DIR, load_dataset
from app.models.classifier import RANDOM_STATE, build_pipeline

K = 7
N_REPEATS_NOISE = 20  # số lần lặp nhiễu ngẫu nhiên ở phần độ bền


def make_pipe():
    """Mô hình A với bộ tham số đang dùng."""
    return build_pipeline().set_params(knn__n_neighbors=K, knn__weights="uniform", knn__metric="euclidean")


def app_label(proba: np.ndarray, classes: np.ndarray) -> np.ndarray:
    """Chọn nhãn đúng như main.py (argsort đảo ngược), kể cả khi hòa phiếu."""
    return classes[np.array([np.argsort(row)[::-1][0] for row in proba])]


def fit_folds(X: pd.DataFrame, y: np.ndarray) -> list:
    """5 mô hình của kiểm thử chéo, kèm chỉ số các máy mà mỗi mô hình chưa thấy."""
    cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    return [(make_pipe().fit(X.iloc[tr], y[tr]), te) for tr, te in cv.split(X, y)]


def oof_predict(folds: list, X: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Dự đoán ngoài mẫu: mỗi máy do mô hình chưa học nó dự đoán. Trả về (nhãn, số phiếu cao nhất)."""
    label = np.empty(len(X), dtype=object)
    votes = np.zeros(len(X), dtype=int)
    for pipe, te in folds:
        proba = pipe.predict_proba(X.iloc[te])
        label[te] = app_label(proba, pipe.classes_)
        votes[te] = np.rint(proba.max(axis=1) * K).astype(int)
    return label, votes


def calibration(y, label, votes) -> None:
    print("\n=== (a) Hiệu chuẩn: số phiếu và tỷ lệ đúng thật ===")
    ok = label == y
    ece = 0.0
    for v in range(2, K + 1):
        m = votes == v
        if not m.any():
            continue
        ece += m.mean() * abs(ok[m].mean() - v / K)
        print(f"  {v}/7 = {v / K:.3f}: {m.sum():4d} máy, đúng {ok[m].sum():4d} = {ok[m].mean():.3f}")
    print(f"  Chung: tin cậy TB {votes.mean() / K:.3f}, đúng {ok.mean():.3f}, ECE = {ece:.4f}")
    for c in np.unique(label):
        m = label == c
        print(f"  đoán {c:<10} {m.sum():4d} máy: tin cậy TB {votes[m].mean() / K:.3f}, đúng {ok[m].mean():.3f}")


def threshold_tradeoff(y, label, votes) -> None:
    print("\n=== (b) Đánh đổi ngưỡng (tự gán khi số phiếu >= v) ===")
    ok = label == y
    creator = y == "CREATOR"
    for v in range(3, K + 1):
        auto = votes >= v
        review = ~auto
        # Tỷ lệ sai trong nhóm chờ duyệt: cao nghĩa là công duyệt của người không bị phí
        wrong_review = (~ok[review]).mean() if review.any() else float("nan")
        print(f"  >= {v}/7 ({v / K:.3f}): tự gán {auto.sum():4d} ({auto.mean():.1%}), đúng {ok[auto].mean():.3f}, "
              f"lọt lỗi {(auto & ~ok).sum():3d} | duyệt {review.sum():3d}, trong đó sai {(review & ~ok).sum():3d} ({wrong_review:.1%}) | "
              f"CREATOR thật: tự gán {(auto & creator).sum():3d}, sai lọt {(auto & creator & ~ok).sum():3d}, duyệt {(review & creator).sum():3d}")


def strange_machines(X: pd.DataFrame) -> None:
    print("\n=== (c) Máy lạ trên model.joblib đang dùng ===")
    version = (ARTIFACTS_DIR / "LATEST").read_text(encoding="utf-8").strip()
    model = joblib.load(ARTIFACTS_DIR / version / "model.joblib")
    prep, knn = model.named_steps["prep"], model.named_steps["knn"]
    # Tập học: bỏ chính nó (không truyền X) để lấy khoảng cách trung bình tới 7 láng giềng thật
    ref = knn.kneighbors()[0].mean(axis=1)
    p95, p99 = np.percentile(ref, [95, 99])
    print(f"  {version}, {len(ref)} máy học. Khoảng cách TB tới 7 láng giềng: trung vị {np.median(ref):.2f}, "
          f"p95 {p95:.2f}, p99 {p99:.2f}, lớn nhất {ref.max():.2f}")

    base = dict(ram_gb=16, ssd_gb=512, cpu_score=50, gpu_score=10, screen_inch=15.6, ppi=141.2, refresh_hz=60,
                weight_kg=1.7, battery_wh=55, gpu_dedicated=0, srgb_100=0)
    cases = {
        "Máy văn phòng bình thường (đối chứng)": {},
        "Gõ nhầm cân nặng 17 kg (đúng ra 1,7)": dict(weight_kg=17),
        "Máy trạm: RAM 256 GB, SSD 8 TB, CPU/GPU 100": dict(ram_gb=256, ssd_gb=8192, cpu_score=100, gpu_score=100,
                                                         gpu_dedicated=1, srgb_100=1, weight_kg=3.5, battery_wh=99),
        "Màn 7 inch cầm tay chơi game 0,6 kg": dict(screen_inch=7, ppi=323, refresh_hz=120, weight_kg=0.6, battery_wh=40, gpu_score=15),
        "Màn 480 Hz, GPU tích hợp yếu": dict(refresh_hz=480),
        "Mâu thuẫn: 1 kg, GPU 100 điểm nhưng không card rời": dict(weight_kg=1.0, gpu_score=100),
        "Pin 5 Wh, RAM 2 GB, SSD 32 GB": dict(battery_wh=5, ram_gb=2, ssd_gb=32),
        "Thiếu hết, điền 0,001 cho mọi cột": {c: 0.001 for c in base},
    }
    for name, change in cases.items():
        row = pd.DataFrame([{**base, **change}])[MODEL_A_FEATURES].astype(float)
        proba = model.predict_proba(row)
        dist = knn.kneighbors(prep.transform(row))[0].mean()
        pct = (ref <= dist).mean()
        flag = "LẠ (> p99)" if dist > p99 else "hơi lạ (> p95)" if dist > p95 else "quen"
        print(f"  {name:<52} {app_label(proba, model.classes_)[0]:<10} {round(proba.max() * K)}/7 | "
              f"khoảng cách TB {dist:6.2f}, xa hơn {pct:.1%} máy học -> {flag}")


def robustness(X, y, folds, label, votes) -> None:
    print("\n=== (d) Độ bền: sửa đầu vào, mô hình giữ nguyên, dự đoán ngoài mẫu ===")
    rng = np.random.default_rng(RANDOM_STATE)
    base_acc = (label == y).mean()

    def report(name: str, variants: list[pd.DataFrame]) -> None:
        changed, status, acc = [], [], []
        for Xv in variants:
            lab, vo = oof_predict(folds, Xv)
            changed.append((lab != label).mean())
            status.append(((vo >= 5) != (votes >= 5)).mean())  # đổi giữa tự gán và chờ duyệt
            acc.append((lab == y).mean())
        print(f"  {name:<42} nhãn đổi {np.mean(changed):6.1%} | đổi trạng thái duyệt {np.mean(status):6.1%} | "
              f"đúng {np.mean(acc):.3f} (gốc {base_acc:.3f})")

    report("Thiếu pin -> 55 Wh (backend)", [X.assign(battery_wh=55.0)])
    report("Thiếu tần số quét -> 60 Hz (backend)", [X.assign(refresh_hz=60.0)])
    report("Thiếu cả hai", [X.assign(battery_wh=55.0, refresh_hz=60.0)])
    n = len(X)
    noisy = {
        "Cân nặng sai số chuẩn 0,05 kg": lambda: X.assign(weight_kg=X["weight_kg"] + rng.normal(0, 0.05, n)),
        "Cân nặng sai số chuẩn 0,10 kg": lambda: X.assign(weight_kg=X["weight_kg"] + rng.normal(0, 0.10, n)),
        "Pin sai số chuẩn 5%": lambda: X.assign(battery_wh=X["battery_wh"] * rng.normal(1, 0.05, n)),
        "Cả cân nặng 0,05 kg và pin 5%": lambda: X.assign(weight_kg=X["weight_kg"] + rng.normal(0, 0.05, n),
                                                        battery_wh=X["battery_wh"] * rng.normal(1, 0.05, n)),
    }
    for name, make in noisy.items():
        report(name, [make() for _ in range(N_REPEATS_NOISE)])
    # Riêng máy có tần số quét cao: đây là nhóm chịu ảnh hưởng của giá trị mặc định 60
    lab60, _ = oof_predict(folds, X.assign(refresh_hz=60.0))
    for c in np.unique(y):
        m = y == c
        print(f"    thiếu tần số quét, {c:<10} recall {(label[m] == c).mean():.3f} -> {(lab60[m] == c).mean():.3f}")


def latency(X: pd.DataFrame, y: np.ndarray) -> None:
    print("\n=== (e) Độ trễ predict_proba cho 1 máy (cả chuẩn hóa) ===")
    rng = np.random.default_rng(RANDOM_STATE)
    for n in (800, 8_000, 80_000):
        idx = rng.choice(len(X), n, replace=n > len(X))
        Xn = X.iloc[idx].reset_index(drop=True).astype(float)
        if n > len(X):  # nhân bản kèm nhiễu nhỏ, CHỈ để đo tốc độ, không dùng để chấm điểm
            for c in ("weight_kg", "battery_wh", "ppi"):
                Xn[c] *= rng.normal(1, 0.02, n)
        pipe = make_pipe().fit(Xn, y[idx])
        queries = [X.iloc[[i]] for i in rng.choice(len(X), 220)]
        times = []
        for q in queries:
            t0 = time.perf_counter()
            pipe.predict_proba(q)
            times.append((time.perf_counter() - t0) * 1000)
        times = np.array(times[20:])  # bỏ 20 lần đầu (khởi động)
        print(f"  {n:>6} máy: trung vị {np.median(times):6.2f} ms, p95 {np.percentile(times, 95):6.2f} ms "
              f"(cách tìm: {pipe.named_steps['knn']._fit_method})")


def main() -> int:
    start = time.perf_counter()
    df, _ = load_dataset()
    X, y = df[MODEL_A_FEATURES], df["segment"].to_numpy()
    folds = fit_folds(X, y)
    label, votes = oof_predict(folds, X)
    calibration(y, label, votes)
    threshold_tradeoff(y, label, votes)
    strange_machines(X)
    robustness(X, y, folds, label, votes)
    latency(X, y)
    print(f"\nTổng thời gian: {time.perf_counter() - start:.1f} giây")
    return 0


if __name__ == "__main__":
    sys.exit(main())
