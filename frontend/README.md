# frontend — SmartLap (React + TypeScript + Vite + AntD)

## Chạy

```bash
npm install
npm run dev -- --port 5180   # shortcut SmartLap chạy Vite cổng 5180 (--strictPort); `npm run dev` trần thì Vite lấy 5173
npm run build               # tsc -b && vite build
npm run lint                # oxlint + scripts/check-no-hardcoded-colors.mjs (cấm hardcode màu)
npx tsc --noEmit            # kiểm tra kiểu tĩnh (không build)
```

Biến môi trường (`frontend/.env`): `VITE_API_URL` (mặc định `http://localhost:4000/api`), `VITE_DEMO=true` để form đăng nhập tự điền tài khoản demo (tắt khi triển khai thật).

Backend (port 4000) và ML service (port 8001) phải đang chạy để trang hoạt động đầy đủ (xem
[`../docs/00_README.md`](../docs/00_README.md) mục "Chạy hệ thống").

## Cấu trúc trang (route)

| Route | Trang | Mô tả |
|---|---|---|
| `/` | `Home.tsx` | Trang chủ, giới thiệu + CTA vào Wizard |
| `/wizard` | `Wizard.tsx` | Nhập nhu cầu (câu tự do → Mô hình C; "Chưa rõ" → suy phân khúc bằng Mô hình A) |
| `/results` | `Results.tsx` | Danh sách top-5 gợi ý — gọi Mô hình B |
| `/laptops` | `Catalog.tsx` | Danh mục đầy đủ, lọc đa điều kiện (phân khúc/giá/RAM/hãng/dòng máy/card rời) và sắp xếp, banner sang Wizard |
| `/laptop/:id` | `Detail.tsx` | Chi tiết 1 máy + máy tương tự (item-item kNN) |
| `/compare` | `Compare.tsx` | So sánh tối đa 3 máy dạng bảng |
| `/login` | `CustomerLogin.tsx` | Đăng nhập / đăng ký khách hàng |
| `/favorites` | `Favorites.tsx` | Máy yêu thích (cần đăng nhập khách hàng) |
| `/history` | `History.tsx` | Lịch sử tư vấn (cần đăng nhập khách hàng) |
| `/admin/login` | `admin/AdminLogin.tsx` | Đăng nhập quản trị (tài khoản demo: xem `../docs/00_README.md` mục "Chạy hệ thống") |
| `/admin/brands`, `/admin/benchmarks/cpu`, `/admin/benchmarks/gpu`, `/admin/laptops` | `AdminBrands.tsx`, `AdminBenchmarks.tsx`, `AdminLaptops.tsx` | CRUD dùng chung `components/admin/CrudTable.tsx` (Laptop có nút AI gợi ý phân khúc) |
| `/admin/prices` | `admin/AdminPrices.tsx` | Quản lý giá + khuyến mãi + lượt bán riêng, lịch sử giá, điều chỉnh hàng loạt (API chỉ ADMIN) |
| `/admin/review-queue` | `admin/AdminReviewQueue.tsx` | Duyệt nhãn phân khúc: lọc/sắp xếp/phân trang, nút Chi tiết (cửa sổ 5 bước toán học), xuất CSV nhãn đã duyệt |
| `/admin/dashboard` | `admin/AdminDashboard.tsx` | KPI 30 ngày + cảnh báo (chỉ ADMIN) |
| `/admin/models` | `admin/AdminModels.tsx` | Quản lý mô hình: huấn luyện, giải thích CV/macro-F1/ma trận/baseline, "Đưa vào sử dụng", rollback, xóa phiên bản (chỉ ADMIN) |
| `/admin/knowledge` | `admin/AdminKnowledge.tsx` | Cấu hình tri thức: ghim/cấm máy, ngưỡng, trọng số, ngưỡng cảnh báo (chỉ ADMIN) |
| `/admin/feedback` | `admin/AdminFeedback.tsx` | Phân tích phản hồi (chỉ ADMIN) |
| `/admin/users` | `admin/AdminUsers.tsx` | Tài khoản nội bộ & nhật ký hệ thống (chỉ ADMIN) |

Khu quản trị dùng `admin/AdminLayout.tsx` (sidebar nhóm Tổng quan / Dữ liệu / Trí tuệ / Hệ thống; STAFF chỉ thấy nhóm Dữ liệu).

## Component đáng chú ý

- `components/admin/CrudTable.tsx` — bảng CRUD dùng chung cho 4 màn quản trị (Brand/Benchmark
  CPU/Benchmark GPU/Laptop): sinh cột/form tự động từ khai báo `fields`, có xuất/nhập Excel, cột
  thao tác chỉ gồm icon Sửa/Xóa, popup Thêm/Sửa có thanh cuộn riêng.
- `components/smart/DiscountBadge.tsx` — hiển thị giá gốc gạch ngang + % giảm + "Đã bán N", dùng
  chung ở Catalog/RecommendationCard/Detail.
- `components/admin/SegmentSuggester.tsx` — nút "AI gợi ý phân khúc từ cấu hình" khi thêm/sửa
  laptop (tiêu chí 3: hệ thống tự học/tự phân loại máy mới), gọi Mô hình A qua
  `POST /laptops/predict-segment`; hiện nhãn dự đoán, xác suất, các láng giềng đã bỏ phiếu, icon "!" và nút
  "Chi tiết" mở `SegmentMathModal.tsx`.
- `components/admin/SegmentMathModal.tsx` — cửa sổ giải thích bằng toán học (chuẩn hóa z-score, khoảng cách
  tới các máy đã ghi nhớ, bỏ phiếu, đếm phiếu, so ngưỡng tin cậy); dùng ở form Laptop và màn Duyệt nhãn.
- `components/smart/` còn có `ExplainDrawer`, `RecommendationCard`, `RadarComparison`, `ConfidenceIndicator`,
  `NeedTextInput`, `PrioritySlider`, `FallbackBanner`... (các khối giao diện "thông minh" của khách hàng).
- `components/smart/LaptopThumbnail.tsx` — ảnh sản phẩm: ảnh thật (DummyJSON API, 5 hãng) hoặc
  minh hoạ vẽ tay (7 hãng còn lại). Ảnh thật tải qua `../scripts/fetch_brand_photos.py` (gọi API
  thật, không phải file tĩnh không rõ nguồn gốc).

## Kiểm thử đã làm

- `npx tsc --noEmit` — sạch, chạy lại sau mỗi lần sửa lớn.
- CRUD admin đã kiểm thử THẬT trên browser (thủ công + script Playwright tự động
  `../scripts/capture_crud_test.py`) — ảnh chụp từng thao tác ở `../crud_test_screenshots/` (mỗi giai đoạn có script `capture_phase*.py` riêng; chạy lại để cập nhật ảnh khi giao diện đổi).
- Chưa có test tự động cấp component (Vitest/Testing Library) — mọi kiểm thử hiện tại là thủ
  công qua trình duyệt hoặc script Playwright cấp end-to-end.
