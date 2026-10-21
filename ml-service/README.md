# ml-service — SmartLap ML (FastAPI + scikit-learn)

## Chạy

```bash
pip install -r requirements.txt
python -m app.data.data_check         # kiểm tra dữ liệu
python -m app.lifecycle.train               # huấn luyện Mô hình A + C, sinh artifacts/<version>/ (KHÔNG tự đổi mô hình đang dùng)
python -m app.lifecycle.evaluate             # đánh giá Mô hình A/B/C so baseline (P@5, nDCG@5, macro-F1) -> artifacts/evaluation.json
pytest                              # 45 test (classifier, retriever, độ đo một phía, độ nhạy ưu tiên, personas, định dạng CSV, giải thích phân khúc, import)
uvicorn app.main:app --reload --port 8001
```

Lệnh phụ (chỉ đọc hoặc thí nghiệm, đều chạy từ thư mục `ml-service/`):

```bash
python -m app.lifecycle.ablation             # cắt bỏ thành phần + cấu hình mất cân bằng lớp (docs/19 mục 8)
python -m app.lifecycle.inspect_model [<version>]   # xem trung bình/độ lệch chuẩn z-score trong model.joblib (docs/17)
python -m app.lifecycle.split_ratio          # độ nhạy điểm thi theo tỷ lệ chia học/thi (docs/19 D0.8)
python -m app.lifecycle.retrain_from_feedback --demo   # Mô hình C học thêm từ câu được 👍
```

**Phiên bản đang dùng** do file `artifacts/LATEST` quyết định (hiện `clf-2026.09.27-160831`, đã đưa lên git để máy khác
clone về chạy được; các thư mục `artifacts/*/` khác bị `.gitignore`). `train.py` chỉ ghi `LATEST` ở lần chạy đầu tiên khi
chưa có file này; sau đó muốn đổi phải bấm "Đưa vào sử dụng" / "Quay lại phiên bản này" ở `/admin/models` (backend gọi
`POST /models/{version}/activate`). Cách đọc `metadata.json`: xem [`artifacts/README-metadata.md`](artifacts/README-metadata.md).

## Endpoint FastAPI (`app/main.py`, cổng 8001; backend gọi qua `mlClient.ts`)

| Method | Đường dẫn | Việc |
|---|---|---|
| GET | `/health` | Tình trạng, `catalogSize`, phiên bản mô hình đang nạp |
| POST | `/catalog/sync` | Backend đẩy toàn bộ catalog vào RAM của ML service |
| POST | `/predict-segment` | Mô hình A: phân khúc + xác suất + láng giềng + `explain` (số liệu cho cửa sổ toán học) |
| POST | `/parse-need`, `/infer-segment` | Mô hình C đọc câu tự do; Mô hình A suy phân khúc từ hoạt động |
| POST | `/recommend`, `/similar` | Mô hình B: top-N theo hồ sơ nhu cầu; máy tương tự |
| POST | `/train` | Huấn luyện bản mới (Mô hình A + C), không đổi mô hình đang dùng |
| POST / GET / DELETE | `/models/{version}/activate`, `/models/{version}` | Kích hoạt (rollback) / xem chi tiết / xóa phiên bản (không xóa được bản đang dùng) |

## 3 mô hình kNN trong service này

| | File | Loại bài toán | Dùng khi nào |
|---|---|---|---|
| Mô hình A | `app/models/classifier.py` | Phân lớp (`KNeighborsClassifier`) | Đoán phân khúc cho máy mới (admin thêm laptop, màn Duyệt nhãn) và suy phân khúc khi khách chọn "Chưa rõ" ở Wizard |
| Mô hình B | `app/models/retriever.py` | Truy hồi có trọng số, khoảng cách một phía (`NearestNeighbors`) | Gợi ý top-N máy theo hồ sơ nhu cầu (màn "Kết quả") |
| Mô hình C | `app/models/text_classifier.py` | Phân lớp văn bản (TF-IDF + kNN cosine) | Hiểu câu nhu cầu tự do người dùng gõ (màn Wizard) |

Giải thích đầy đủ (lịch sử, nguyên lý, ví dụ, trích dẫn code) ở
[`../docs/13_GIAI_THICH_THUAT_TOAN_KNN.md`](../docs/13_GIAI_THICH_THUAT_TOAN_KNN.md).

## Kết quả hiện tại

Số liệu đo lường đầy đủ (macro-F1, P@5/nDCG@5, so baseline, đo công sức tìm kiếm) nằm ở
[`../docs/14_KET_QUA_THUC_NGHIEM.md`](../docs/14_KET_QUA_THUC_NGHIEM.md) — đây là **nguồn số liệu duy nhất, cập
nhật mỗi lần retrain**; không chép lại con số cụ thể ở file này để tránh bị lệch mỗi khi dữ liệu
đổi (file này từng có số liệu cũ từ giai đoạn dữ liệu mô phỏng ban đầu, đã bị lỗi thời và gỡ bỏ).

Tóm tắt việc chạy để tái tạo số liệu mới nhất:
```bash
python -m app.lifecycle.train      # in macro-F1 CV/test, luu artifact
python -m app.lifecycle.evaluate   # in P@5/nDCG@5, cap nhat artifacts/evaluation.json
```

## Việc còn thiếu

- `registry.py` hỗ trợ activate theo version cục bộ, chưa có "kiểm quy tắc" khi promote; quy tắc này chạy ở backend
  (`models.routes.ts`, xem `docs/09_VONG_DOI_TRI_TUE.md` §2.3), so `test.f1_macro` đã lưu của hai phiên bản.
- Header `X-Internal-Key` do backend gửi nhưng ML service chưa kiểm tra (không có middleware xác thực).
- Hạn chế về dữ liệu/thực nghiệm (Kaggle, ablation khuyến mãi, quy mô Mô hình C…): xem
  [`../docs/14_KET_QUA_THUC_NGHIEM.md`](../docs/14_KET_QUA_THUC_NGHIEM.md) mục 7.
