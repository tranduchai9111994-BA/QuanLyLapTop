"""Phân tích lỗi lớp CREATOR (Đồ họa) của Mô hình A: sai ở đâu, vì sao, cách xử lý nào có ích.

Chạy (từ thư mục ml-service):  python -m app.analysis_a.creator_errors
Chỉ đọc dữ liệu và in kết quả, không ghi file. Tham số giữ cố định như bản đang dùng: k = 7, uniform, euclidean.
"""
from __future__ import annotations

import sys
import time

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE, RandomOverSampler
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict

from app.data.features import MODEL_A_FEATURES
from app.lifecycle.train import load_dataset
from app.models.classifier import RANDOM_STATE, build_pipeline

K = 7
N_REPEATS = 10  # 10 lần x 5 phần = 50 lần chấm cho mỗi cách
THRESHOLDS = [i / K for i in range(1, K + 1)]  # ngưỡng CREATOR thử ở vòng trong (bội số 1/7)


def make_pipe(weights: str = "uniform"):
    return build_pipeline().set_params(knn__n_neighbors=K, knn__weights=weights, knn__metric="euclidean")


def scores(y_true, pred) -> dict:
    """Các chỉ số dùng chung; G->C là tỷ lệ máy GAMING bị đoán thành CREATOR."""
    y_true, pred = np.asarray(y_true), np.asarray(pred)
    rec = recall_score(y_true, pred, labels=["CREATOR", "GAMING"], average=None, zero_division=0)
    return {
        "macro-F1": f1_score(y_true, pred, average="macro"),
        "P_CREATOR": precision_score(y_true, pred, labels=["CREATOR"], average=None, zero_division=0)[0],
        "R_CREATOR": rec[0],
        "R_GAMING": rec[1],
        "TB recall C+G": rec.mean(),
    }


def with_threshold(proba, classes, t: float):
    """Đủ t phiếu CREATOR thì nhận CREATOR, ngược lại lấy nhãn nhiều phiếu nhất."""
    c = list(classes).index("CREATOR")
    return np.where(proba[:, c] >= t - 1e-9, "CREATOR", classes[proba.argmax(axis=1)])


def predict_all_variants(X_tr, y_tr, X_te) -> tuple[dict, float]:
    """Mọi cách xử lý lệch lớp trên cùng một phần chia. Chỉ dùng phần học để chỉnh."""
    out = {}
    base = make_pipe().fit(X_tr, y_tr)
    proba, classes = base.predict_proba(X_te), base.classes_
    out["giữ nguyên"] = base.predict(X_te)
    out["distance"] = make_pipe("distance").fit(X_tr, y_tr).predict(X_te)

    # Oversampling làm trên dữ liệu ĐÃ chuẩn hóa của phần học
    prep = base.named_steps["prep"]
    Z_tr, Z_te = prep.transform(X_tr), prep.transform(X_te)
    for name, sampler in (("RandomOverSampler", RandomOverSampler(random_state=RANDOM_STATE)),
                          ("SMOTE", SMOTE(random_state=RANDOM_STATE))):
        Z_bal, y_bal = sampler.fit_resample(Z_tr, y_tr)
        out[name] = make_pipe().named_steps["knn"].fit(Z_bal, y_bal).predict(Z_te)

    # Chia số phiếu cho tỷ lệ lớp: lớp hiếm được bù
    prior = y_tr.value_counts(normalize=True).reindex(classes).to_numpy()
    out["phiếu / tỷ lệ lớp"] = classes[(proba / prior).argmax(axis=1)]

    # Ngưỡng riêng cho CREATOR, chọn bằng CV vòng trong trên phần học
    inner = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    p_in = cross_val_predict(make_pipe(), X_tr, y_tr, cv=inner, method="predict_proba")
    best_t = max(THRESHOLDS, key=lambda t: f1_score(y_tr, with_threshold(p_in, classes, t), average="macro"))
    out["ngưỡng CREATOR (vòng trong)"] = with_threshold(proba, classes, best_t)
    return out, best_t


def summarize(rows: list[dict], base_name: str) -> None:
    """In trung bình từng cách và chênh ghép cặp macro-F1, recall CREATOR so với cách gốc."""
    df = pd.DataFrame(rows)
    names = list(dict.fromkeys(df["cách"]))
    metrics = [c for c in df.columns if c not in ("cách", "lượt", "phần")]
    print(df.groupby("cách")[metrics].mean().loc[names].round(3).to_string())
    print(f"\nChênh ghép cặp so với '{base_name}' (trung bình từng lượt CV; ± là độ lệch giữa {df['lượt'].nunique()} lượt; "
          "số phần chấm cao hơn / bằng / thấp hơn)")
    for name in names:
        if name == base_name:
            continue
        for m in ("macro-F1", "R_CREATOR"):
            wide = df[df["cách"].isin([name, base_name])].pivot(index=["lượt", "phần"], columns="cách", values=m)
            d = wide[name] - wide[base_name]
            per_rep = d.groupby(level="lượt").mean()
            print(f"  {name:<30} {m:<10} {d.mean():+.3f} ± {per_rep.std(ddof=1):.3f}"
                  f"   {(d > 1e-9).sum():>2} / {(d.abs() <= 1e-9).sum():>2} / {(d < -1e-9).sum():>2}")


def part_a(df: pd.DataFrame) -> None:
    X, y = df[MODEL_A_FEATURES], df["segment"]
    cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    pred = pd.Series(index=df.index, dtype=object)
    votes = pd.DataFrame(0, index=df.index, columns=sorted(y.unique()))
    for tr, te in cv.split(X, y):
        pipe = make_pipe().fit(X.iloc[tr], y.iloc[tr])
        pred.iloc[te] = pipe.predict(X.iloc[te])
        # predict_proba x 7 = số phiếu từng nhãn trong 7 láng giềng
        votes.iloc[te] = np.rint(pipe.predict_proba(X.iloc[te]) * K).astype(int)

    is_c = y == "CREATOR"
    print("=== (a) CREATOR bị đoán thành gì (5 phần, seed 42, mỗi máy chấm một lần khi chưa thấy) ===")
    print(pred[is_c].value_counts().to_string())
    groups = {
        "C đúng": is_c & (pred == "CREATOR"),
        "C->GAMING": is_c & (pred == "GAMING"),
        "GAMING thật": y == "GAMING",
    }
    med = pd.DataFrame({f"{n} (n={m.sum()})": X[m].median() for n, m in groups.items()})
    # Chênh trung bình đo bằng độ lệch chuẩn toàn catalog để so được giữa các cột
    mean = {n: X[m].mean() for n, m in groups.items()}
    med["C đúng - C->G (sd)"] = (mean["C đúng"] - mean["C->GAMING"]) / X.std()
    med["C->G - GAMING (sd)"] = (mean["C->GAMING"] - mean["GAMING thật"]) / X.std()
    print("\nTrung vị 11 cột; hai cột cuối là chênh TRUNG BÌNH tính theo độ lệch chuẩn")
    print(med.round(2).to_string())
    print("\nTỷ lệ có sRGB 100%:", {n: round(float(X.loc[m, 'srgb_100'].mean()), 3) for n, m in groups.items()})
    print("Tỷ lệ >= 144 Hz:   ", {n: round(float((X.loc[m, 'refresh_hz'] >= 144).mean()), 3) for n, m in groups.items()})

    print("\nSố phiếu trung bình trong 7 láng giềng")
    print(pd.DataFrame({n: votes[m].mean() for n, m in {"mọi CREATOR": is_c, **groups}.items()}).T.round(2).to_string())
    print("Số phiếu CREATOR của máy CREATOR thật (0..7):",
          votes.loc[is_c, "CREATOR"].value_counts().reindex(range(K + 1), fill_value=0).to_dict())

    wrong = df[groups["C->GAMING"]].assign(phieu_G=votes["GAMING"], phieu_C=votes["CREATOR"])
    wrong = wrong.sort_values(["phieu_G", "sku"], ascending=[False, True])
    picked = wrong.iloc[[0, len(wrong) // 2, len(wrong) - 1]]  # sai chắc nhất, giữa, sai sát nhất
    cols = ["sku", "name", "cpu_model", "gpu_model", "ram_gb", "ssd_gb", "screen_inch", "resolution",
            "refresh_hz", "srgb_100", "weight_kg", "battery_wh", "phieu_G", "phieu_C"]
    print("\nBa máy CREATOR bị đoán GAMING (sai chắc nhất, ở giữa, sai sát nhất)")
    print(picked[cols].T.to_string(header=False))


def part_b(df: pd.DataFrame) -> None:
    X, y = df[MODEL_A_FEATURES], df["segment"]
    rows, chosen = [], []
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    for i, (tr, te) in enumerate(cv.split(X, y)):
        preds, t = predict_all_variants(X.iloc[tr], y.iloc[tr], X.iloc[te])
        chosen.append(round(t * K))
        rows += [{"cách": n, "lượt": i // 5, "phần": i % 5, **scores(y.iloc[te], p)} for n, p in preds.items()]
    print(f"\n=== (b) Xử lý lệch lớp ({N_REPEATS} lượt x 5 phần, cùng cách chia cho mọi cách) ===")
    summarize(rows, "giữ nguyên")
    print("Ngưỡng CREATOR được chọn ở vòng trong (số phiếu/7 -> số lần):",
          pd.Series(chosen).value_counts().sort_index().to_dict())


def part_c(df: pd.DataFrame) -> None:
    X, y = df[MODEL_A_FEATURES], df["segment"]
    rows, sizes = [], {}
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=N_REPEATS, random_state=RANDOM_STATE)
    for i, (tr, te) in enumerate(cv.split(X, y)):
        rng = np.random.default_rng(RANDOM_STATE + i)
        y_tr = y.iloc[tr].to_numpy()
        idx = {s: tr[y_tr == s] for s in np.unique(y_tr)}
        n_c = len(idx["CREATOR"])
        # Chỉ đổi phần HỌC; phần chấm giữ nguyên để so được với nhau
        plans = {
            "đủ máy": tr,
            "GAMING = số CREATOR": np.concatenate(
                [rng.choice(v, n_c, replace=False) if s == "GAMING" else v for s, v in idx.items()]),
            "mọi lớp còn 50% (giữ tỷ lệ)": np.concatenate(
                [rng.choice(v, len(v) // 2, replace=False) for v in idx.values()]),
            "riêng CREATOR còn 50%": np.concatenate(
                [rng.choice(v, len(v) // 2, replace=False) if s == "CREATOR" else v for s, v in idx.items()]),
        }
        for name, use in plans.items():
            sizes[name] = y.iloc[use].value_counts().to_dict()
            pred = make_pipe().fit(X.iloc[use], y.iloc[use]).predict(X.iloc[te])
            rows.append({"cách": name, "lượt": i // 5, "phần": i % 5, **scores(y.iloc[te], pred)})
    print("\n=== (c) Ít mẫu hay chồng lấn cấu hình? (chỉ đổi phần học, phần chấm giữ nguyên) ===")
    for name, s in sizes.items():
        print(f"  {name:<30} {s}")
    summarize(rows, "đủ máy")


def main() -> int:
    start = time.time()
    pd.set_option("display.width", 200)
    df, _ = load_dataset()
    part_a(df)
    part_b(df)
    part_c(df)
    print(f"\nThời gian chạy: {time.time() - start:.0f} giây")
    return 0


if __name__ == "__main__":
    sys.exit(main())
