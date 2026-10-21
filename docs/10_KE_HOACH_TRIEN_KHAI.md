# 10 — Kế hoạch triển khai 7 giai đoạn

> Mỗi giai đoạn chỉ bắt đầu khi giai đoạn trước đạt **toàn bộ** tiêu chí nghiệm thu. Claude Code: làm từng giai đoạn, báo cáo kết quả tiêu chí trước khi sang giai đoạn sau.

## Trạng thái tổng thể

| Giai đoạn | Hạng mục | Trạng thái |
|---|---|---|
| GĐ 1 | Dữ liệu | ✅ Hoàn thành với dữ liệu tổng hợp có logic (chưa thu thập thật, chưa dùng Kaggle, chưa tính kappa) |
| GĐ 2 | Dịch vụ ML | ✅ Hoàn thành |
| GĐ 3 | Backend nền | ✅ Hoàn thành (trừ test tự động: backend mới có `labelExport.test.ts`) |
| GĐ 4 | Backend thông minh | ✅ Hoàn thành |
| GĐ 5 | Frontend khách hàng | ✅ Hoàn thành |
| GĐ 6 | Frontend quản trị | ✅ Hoàn thành |
| GĐ 7 | Hoàn thiện, báo cáo, bảo vệ | 🔶 Đang hoàn thiện (mã nguồn xong, ảnh kiểm thử chụp lại 21/10/2026; file báo cáo và slide bản cũ đã xóa khỏi repo ngày 13/10/2026, còn phải viết lại báo cáo/slide theo số liệu mới và luyện demo) |

Toàn bộ 3 dịch vụ (backend, ml-service, frontend) đã chạy được đồng thời qua shortcut Desktop
`SmartLap` (xem `00_README.md` mục 5). Phần còn lại của kế hoạch chủ yếu là viết báo cáo, chụp ảnh
minh hoạ và luyện tập kịch bản bảo vệ (`11_KICH_BAN_DEMO_VA_HOI_DAP.md`).

## GĐ 1 — Dữ liệu (song song: cả nhóm thu thập)
**Việc:** (kế hoạch gốc: mẫu Excel thu thập, thu 250–350 máy, tải Kaggle, tính Cohen's kappa trên 40 mẫu.) **Thực tế:** `data/generate_catalog.py` sinh 1.000 máy tổng hợp có logic (`raw/catalog_vn_raw.xlsx` → `processed/catalog_vn.csv`), bảng benchmark CPU (29 dòng) / GPU (21 dòng), `data_check.py`, 30 persona, 132 câu nhu cầu cho Mô hình C; không tải Kaggle.
**Nghiệm thu:**
- [x] `data_check.py` không còn lỗi; mỗi lớp ≥ 50 mẫu (hoặc ghi rõ lý do + quyết định gộp lớp theo D-03)
- [x] 100% CPU/GPU khớp bảng benchmark
- [ ] Kappa được tính và ghi vào `data/README.md` — **chưa làm** (dữ liệu tổng hợp, không có hai người gán nhãn độc lập; `data/README.md` ghi rõ điều này)
- [x] `personas.json` 30 mục, mỗi mục có `expect`

## GĐ 2 — Dịch vụ ML
**Việc:** `features.py`, `classifier.py`, `train.py` (grid search, baseline), `ablation.py` (cắt bỏ thành phần, cấu hình mất cân bằng), `retriever.py`, `explain.py`, `text_classifier.py`, `registry.py`, FastAPI routes, tests.
**Nghiệm thu:**
- [x] `pytest` xanh toàn bộ test 04 §11 (hiện 45 test)
- [x] `python -m app.lifecycle.train` sinh artifact + `metadata.json` + ảnh confusion matrix + đường cong k (+ `text_model.joblib` cho Mô hình C); không tự đổi `LATEST` trừ lần đầu
- [x] Bảng kết quả Mô hình A đủ các dòng: Dummy, Luật, kNN tốt nhất, cấu hình mất cân bằng, ablation (chạy bằng `python -m app.lifecycle.ablation`); dòng Kaggle **không có** vì không dùng Kaggle
- [x] `/recommend` trả kết quả < 50 ms với catalog 300 máy

## GĐ 3 — Backend nền
**Việc:** Prisma schema + migrate, seed, auth, CRUD brands/benchmarks/laptops, tính `ppi`, `performanceIdx`, `valueIdx`, `PriceHistory`, `mlClient`, `snapshotSync`.
**Nghiệm thu:**
- [x] `npx prisma migrate dev` chạy sạch trên SQL Server
- [x] Seed tạo 3 tài khoản demo và toàn bộ catalog
- [x] Sửa laptop → ML `/health` thấy `catalogSize` đúng trong < 5 s
- [x] Test service cho tính chỉ số

## GĐ 4 — Backend thông minh
**Việc:** `/recommendations` (các bước trong `recommend.service.ts`, 06 §3.3), `parse-need`, `infer-segment`, `fallback.service`, `similar`, `predict-segment`, events, labels (hàng đợi duyệt nhãn, xuất CSV), models (train/promote/rollback/xóa + kiểm quy tắc), knowledge config & pins, dashboard KPI, `alertScan`, users & audit-logs, `seed:telemetry`.
**Nghiệm thu:**
- [x] Tắt ML service → `/recommendations` vẫn 200, `mode = FALLBACK`
- [x] Máy BAN không bao giờ xuất hiện; máy PIN có nhãn đúng
- [x] Promote bị từ chối kèm lý do khi challenger vi phạm quy tắc 09 §2.3
- [x] Mọi lượt tư vấn có `RecommendationSession`
- [x] 30 persona chạy qua luồng Mô hình C → B đạt `expect` (`ml-service/tests/test_personas.py`, ở tầng ML service; chưa có integration test qua API backend)

## GĐ 5 — Frontend khách hàng
**Việc:** theme + tokens + ESLint rule, layout, component `smart/`, các màn: Trang chủ, Danh mục, Wizard, Kết quả, Chi tiết, So sánh, Yêu thích, Lịch sử.
**Nghiệm thu:**
- [x] Checklist 07 §12 đạt cho mọi màn
- [x] Luồng Trang chủ → Wizard → Kết quả → Vì sao → 👍 → Chi tiết → Tương tự → So sánh chạy trơn tru
- [x] Wizard "Chưa rõ" hiện gợi ý phân khúc thời gian thực

## GĐ 6 — Frontend quản trị
**Việc:** các màn quản trị: Hãng máy, Benchmark CPU/GPU, Laptop, Giá, Duyệt nhãn phân khúc (lọc/sắp xếp/phân trang, cửa sổ Chi tiết 5 bước toán học, xuất CSV), Quản lý mô hình (giải thích CV/macro-F1/ma trận/baseline, xóa phiên bản), Cấu hình tri thức, Dashboard, Phản hồi, Người dùng & nhật ký.
**Nghiệm thu:**
- [x] Thêm laptop mới → gợi ý phân khúc AI + láng giềng hiển thị
- [x] Màn Quản lý mô hình hiện confusion matrix, đường cong k, baseline, bảng precision/recall/F1, promote/rollback hoạt động
- [x] Màn Phản hồi hiện số liệu hài lòng, hành vi, lý do "Không thích" phổ biến và câu nhu cầu đã học với dữ liệu `seed:telemetry` (kế hoạch gốc có "đề xuất chỉnh trọng số" nhưng chưa cài đặt)
- [x] Dashboard hiện cảnh báo khi hạ ngưỡng thử

## GĐ 7 — Hoàn thiện, báo cáo, bảo vệ
**Việc:** chạy kịch bản demo 3 lần, sửa lỗi; chụp màn hình cho báo cáo; xuất bảng số liệu; viết báo cáo theo khung dưới; slide.
**Nghiệm thu:**
- [ ] Demo 10 phút không lỗi, có phương án khi mất mạng (chạy local toàn bộ)
- [ ] Mọi con số trong báo cáo truy được về file artifact/metadata

## Khung báo cáo gợi ý
| Chương báo cáo | Nội dung | Nguồn |
|---|---|---|
| 1. Tổng quan | Bài toán, vì sao cần hệ thông minh, mục tiêu | 01 §1–2 |
| 2. Cơ sở lý thuyết | Hệ khuyến nghị, content-based, kNN, khoảng cách, chuẩn hóa, đánh giá | 04 §2, 12 |
| 3. Phân tích thiết kế | Use case, CSDL, kiến trúc, API | 02, 05, 06 |
| 4. Dữ liệu và mô hình | Thu thập, gán nhãn, kappa, đặc trưng, thực nghiệm, kết quả | 03, 04 |
| 5. Triển khai và vòng đời trí tuệ | Giao diện, phản hồi, versioning, dự phòng, giám sát | 07–09 |
| 6. Kết luận | Đạt được, hạn chế, hướng phát triển | 11 §4 |

## Phân công đề xuất
| Thành viên | Vai trò chính |
|---|---|
| Trần Đức Hải | Dịch vụ ML, thực nghiệm, chương 2 & 4 báo cáo, điều phối |
| Cao Thị Vân | Frontend + UI/UX, dữ liệu phân khúc Mỏng nhẹ & Văn phòng, chương 5 |
| Nguyễn Quốc Duy | Backend + CSDL, dữ liệu Gaming & Đồ họa, chương 3 |
