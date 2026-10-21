# data/ — Ghi chú nguồn dữ liệu

## Trạng thái hiện tại: dữ liệu tổng hợp CÓ LOGIC (không phải catalog thu thập thật)

`generate_catalog.py` sinh dữ liệu theo các ràng buộc thực tế (không phải random thuần):

- Chỉ ghép CPU–GPU **khả dĩ trên thị trường** (không Apple+RTX, không Celeron+card rời, không
  U-series+RTX 4070/4080).
- Giá = hàm của cấu hình (CPU/GPU/RAM/SSD/màn hình) × hệ số thương hiệu × nhiễu ngẫu nhiên.
- Phân khúc được gán bằng điểm số có trọng số + nhiễu (không phải luật if-else cứng) → phân khúc
  **chồng lấn tự nhiên** giữa các nhóm liền kề (đúng yêu cầu góp ý giảng viên).
- Thương hiệu có `tier` (1–5, uy tín) ảnh hưởng cả giá lẫn cấu hình được phép bán.
- Mỗi máy có xác suất 35% đang giảm giá (`originalPriceVnd` cao hơn `priceVnd` hiện tại, giảm 5–25%; bản catalog hiện tại có 373/1000 máy, 37,3%),
  `salesCount` tương quan với độ "đáng tiền" + uy tín thương hiệu + có đang giảm giá hay không.
- `series` (dòng máy, vd "Gram Pro", "Legion") được gán SAU KHI đã có nhãn phân khúc, từ đúng
  nhóm dòng máy phù hợp phân khúc đó (tránh lỗi "MSI Prestige" — tên dòng văn phòng — bị gắn nhãn
  Gaming).

Các file:
- `raw/catalog_vn_raw.xlsx` — 1000 dòng (1 sheet, 22 cột), cột theo `docs/03_DU_LIEU_VA_TIEN_XU_LY.md` mục 2. Cột `source_url` hiện chỉ là giá trị giả (`https://example-retailer.vn/mock`), không phải trang nhà bán lẻ thật.
- `processed/catalog_vn.csv` — bản đã gán `segment`, `discount_percent`/gốc, `sales_count`
  (dùng để huấn luyện Mô hình A và Mô hình B).
- `processed/cpu_benchmark.csv` (29 dòng), `processed/gpu_benchmark.csv` (21 dòng) — điểm **PassMark tham chiếu thật**
  (từ kiến thức có sẵn, nhóm nên đối chiếu lại trên cpubenchmark.net/videocardbenchmark.net và ghi
  ngày tra — xem cột "Nguồn tra cứu"/"Ngày tra" trong màn Admin Benchmark CPU/GPU).
- `personas/personas.json` — 30 persona kiểm thử (viết tay, ngân sách theo phân vị thật của
  catalog, không dùng để huấn luyện).
- `need_phrases.json` — 132 câu tiếng Việt viết tay cho Mô hình C (TF-IDF + kNN câu tự do).
- `generate_catalog.py`, `generate_personas.py` — script sinh lại dữ liệu (seed cố định 42). Sinh xong, chạy `npm run seed -- --reset` ở `backend/` để nạp lại DB và `python -m app.lifecycle.train` ở `ml-service/` rồi "Đưa vào sử dụng" để mô hình khớp dữ liệu mới.
- Muốn thêm dữ liệu huấn luyện (kể cả nhãn do nhân viên duyệt, xuất ở `/admin/review-queue` → "Xuất nhãn đã duyệt (CSV)"): chép dòng vào `processed/catalog_vn.csv` rồi chạy `python -m app.data.data_check` (kiểm tra cả định dạng khi sửa bằng Excel: dấu phẩy, dấu chấm thập phân, nhãn viết HOA) — hướng dẫn chi tiết ở `docs/15_HUONG_DAN_3_THANH_VIEN.md` mục 1.14.

**Việc cần làm khi có dữ liệu thật:** thay các file trên bằng catalog thu thập thật từ nhà bán lẻ
(giữ nguyên tên cột/đường dẫn để không phải sửa code phía sau), tính lại Cohen's kappa với 2 người
gán nhãn độc lập.

## Phân bố mẫu theo phân khúc (dữ liệu hiện tại, 1000 dòng)

Xem số liệu cập nhật nhất (đổi mỗi lần `generate_catalog.py` chạy lại) tại
[`../docs/14_KET_QUA_THUC_NGHIEM.md`](../docs/14_KET_QUA_THUC_NGHIEM.md) mục 1 — không chép số cố định ở đây để
tránh lệch mỗi lần tái sinh dữ liệu. Mọi lớp đều được sinh ≥ 100 mẫu (vượt xa tiêu chí ≥ 50/lớp).

## Cohen's kappa

Chưa tính được — dữ liệu vẫn là tổng hợp có logic, không phải 2 người gán nhãn độc lập trên dữ
liệu thị trường thật. Mục này bắt buộc phải cập nhật khi thay bằng catalog VN thật thu thập thủ công.

## Kiểm tra chất lượng

Chạy `python -m app.data.data_check` (từ thư mục `ml-service/`) → xem `ml-service/app/data/data_check.py`.
