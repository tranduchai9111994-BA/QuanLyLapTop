# 11 — Kịch bản demo và bộ câu hỏi hội đồng

## 1. Chuẩn bị
- Chạy local cả 3 dịch vụ + SQL Server (dùng shortcut Desktop `SmartLap` hoặc chạy tay theo
  `00_README.md` mục 5); đã `seed` và `seed:telemetry`.
- Mở sẵn tab: trang chủ (`/`), `/laptops` (Danh mục), `/admin/models` (Quản lý mô hình),
  `/admin/feedback` (Phân tích phản hồi), `/admin/dashboard` (KPI + cảnh báo), `/admin/review-queue`
  (Duyệt nhãn), terminal ML service.
- Đăng nhập sẵn 1 tài khoản CUSTOMER (`khach@smartlap.vn` / `Demo@123`) và 1 tài khoản ADMIN
  (`admin@smartlap.vn` / `Demo@123`) — nếu `VITE_DEMO=true` thì form đăng nhập tự điền sẵn.
- Có sẵn 1 laptop "mới" chưa nhập (thông số ghi giấy) để demo gợi ý phân khúc.
- Hàng đợi Duyệt nhãn có máy để duyệt: chạy `npx tsx scripts/seedReviewQueue.ts` trong `backend/` (đưa tối đa 6 máy mà mô hình đang dùng thật sự đoán dưới ngưỡng tin cậy; kết quả lấy từ ML service nên phải bật ML service trước). Mẫu dữ liệu cho Dashboard/Ghim: `scripts/seedAlerts.ts`, `scripts/seedKnowledgePins.ts`.
- Đăng nhập admin (không phải staff) mới thấy Dashboard, Quản lý mô hình, Cấu hình tri thức, Phản hồi.

## 2. Kịch bản 10 phút

| Phút | Việc | Lời dẫn chính | Tiêu chí thể hiện |
|---|---|---|---|
| 0–1 | Trang chủ: khối "Cách SmartLap hoạt động" + "Đáng tiền nhất tuần này" | "Người mua khó quy đổi nhu cầu thành cấu hình; bộ lọc cứng thì trả về 0 hoặc 80 kết quả. SmartLap còn tự xếp hạng máy đáng tiền nhất mỗi tuần theo điểm hiệu năng/giá." | C1 mục tiêu |
| 1 | Trang Danh mục (`/laptops`), bấm banner "Không biết chọn gì? Để AI tư vấn" | "Từ danh mục lọc cứng, người dùng luôn có lối tắt sang tư vấn AI." | Điều hướng, UX |
| 1–3 | Wizard, chọn "Chưa rõ" + **chỉ tick** Chơi game; ngân sách 18–22 tr | "Mô hình kNN phân lớp đang so nhu cầu với hàng trăm máy đã gán nhãn — 4/7 láng giềng là Gaming, độ tin cậy 57%." | C2, trải nghiệm thông minh |
| 3–5 | Kết quả, mở "Vì sao gợi ý?" | "Điểm phù hợp tính từ khoảng cách Euclidean có trọng số; đây là đóng góp của từng đặc trưng." | Giải thích được |
| 5 | Kéo ưu tiên Di động lên 5, chạy lại | "Trọng số đổi → máy nặng tụt hạng. Cùng dữ liệu, khác người dùng, khác kết quả." | Cá nhân hóa |
| 5–6 | 👎 "Quá nặng"; mở Chi tiết → xem % đáng tiền theo phân khúc + biểu đồ lịch sử giá → Laptop tương tự | "Phản hồi được ghi lại; trang chi tiết so máy này với trung vị phân khúc và giá qua thời gian; máy tương tự dùng kNN item-item." | Telemetry, minh bạch giá |
| 6–7 | Quản trị → Thêm laptop mới → Gợi ý bằng AI | "Nhân viên không cần tự phân loại; tin cậy thấp thì vào hàng đợi duyệt (`/admin/review-queue`); bấm icon "!" hoặc nút Chi tiết để xem 5 bước tính bằng toán học; nhãn đã duyệt tự được bảo vệ, mô hình không tự sửa lại." | Human-in-the-loop |
| 7–8 | `/admin/benchmarks/cpu` hoặc `/admin/benchmarks/gpu`: sửa thử một điểm benchmark | "Hệ thống cảnh báo ngay: đổi điểm linh kiện này ảnh hưởng mọi máy đang dùng nó." | Kiểm soát rủi ro dữ liệu |
| 8–9 | `/admin/models`: đường cong k, confusion matrix, baseline, bảng precision/recall/F1 theo phân khúc | "k chọn bằng 5-fold CV theo macro-F1; với bản đang dùng, kNN đạt 78,7% so với luật if-else 63,2% (hơn 15,5 điểm) và luôn-đoán-lớp-đông-nhất 12,8%; từng phân khúc có precision/recall/F1 riêng để soi lớp yếu (CREATOR chỉ recall 37,5%)." | C2 đánh giá |
| 9 | `/admin/feedback`: lý do 👎 phổ biến nhất (vd "Máy quá nặng"), câu nhu cầu tự do đã học từ 👍; rồi `/admin/knowledge` → tab Trọng số theo phân khúc: tăng trọng số Di động cho Gaming | "Tri thức mới sinh từ tương tác; con người nhìn số liệu rồi tự quyết định chỉnh trọng số, có hiệu lực ngay từ lượt tư vấn sau." (hệ thống chưa tự sinh đề xuất chỉnh trọng số) | C3 tạo & ghi đè tri thức |
| 9–10 | Tắt ML service (Ctrl+C), tư vấn lại; xem `/admin/dashboard` | "Hệ thống không sập — chế độ dự phòng, dashboard bật cảnh báo." | C3 giảm nhẹ sai lầm |

## 3. Câu hỏi thường gặp và gợi ý trả lời

**H1. kNN là "học lười", vậy "học" ở đâu?**
kNN không ước lượng tham số nhưng vẫn là học có giám sát: tri thức nằm ở tập mẫu có nhãn và các siêu tham số (k, độ đo, cách bỏ phiếu) được chọn từ dữ liệu bằng cross-validation. Nhóm có giai đoạn huấn luyện thật (grid search), có đánh giá trên tập test tách riêng, có phiên bản mô hình.

**H2. Vì sao chọn k = …?**
Chỉ đường cong macro-F1 theo k trong `/admin/models`: k nhỏ thì overfit, k lớn thì làm mờ ranh giới lớp. Chọn đỉnh của kiểm thử chéo; bản đang dùng chọn k = 7 (macro-F1 CV 0,794; k = 1 chỉ 0,757, k = 31 chỉ 0,697) và k này đi kèm lưới thử 16 giá trị k lẻ từ 1 đến 31, 2 cách bỏ phiếu, 2 độ đo.

**H3. Không chuẩn hóa thì sao?**
Chạy `python -m app.lifecycle.ablation`: bỏ StandardScaler làm macro-F1 giảm khoảng 0,03 (0,779 → 0,746) trong khi độ dao động giữa các phần CV cũng cỡ 0,03, nên nói đúng là "có dấu hiệu chuẩn hóa có ích", chưa phải kết luận chắc. Lý do chính để scaler nằm trong pipeline là tránh rò rỉ dữ liệu khi CV và để các cột khác đơn vị (điểm CPU hàng chục nghìn, trọng lượng vài kg) không lấn át nhau; có test chặn.

**H4. Nhãn phân khúc ở đâu ra? Có phải nhóm tự đặt luật rồi cho mô hình học lại?**
Cần nói thẳng: catalog hiện tại (1.000 máy) là dữ liệu **tổng hợp có logic** do `data/generate_catalog.py` sinh, nhãn gán bằng điểm số có trọng số cộng nhiễu để các phân khúc chồng lấn tự nhiên, nên chưa có kappa giữa hai người gán và chưa chạy trên Kaggle. Điểm CPU/GPU là PassMark tham chiếu. Điều mô hình học được là ranh giới mờ do công thức đó tạo ra; thay bằng catalog thu thập thật (giữ nguyên tên cột) là bước cần làm tiếp. Bằng chứng kNN không chỉ "học lại luật": nó vượt luật if-else viết tay 15,5 điểm macro-F1 trên 200 máy chưa thấy.

**H5. Vì sao Mô hình A không dùng giá?**
Phân khúc do cấu hình quyết định; giá biến động theo thời gian và khuyến mãi, đưa vào sẽ gây trôi dữ liệu. Giá được dùng ở Mô hình B, nơi nó là nhu cầu của người dùng.

**H6. Lớp Đồ họa ít mẫu xử lý thế nào?**
Dùng macro-F1 thay accuracy, so 3 cách: không xử lý, bỏ phiếu theo khoảng cách, oversampling chỉ trong fold train. Báo cáo recall từng lớp.

**H7. Đánh giá khuyến nghị thế nào khi không có "đáp án đúng"?**
Ba lớp: 30 persona chạy qua đúng luồng nghiệp vụ, độ liên quan chấm tự động theo hạng phân vị (P@5, nDCG@5, so với 3 baseline: giá tăng dần, hiệu năng/giá, ngẫu nhiên; ngoại tuyến); test ràng buộc cứng (ngân sách, RAM tối thiểu...) và độ nhạy với mức ưu tiên; và tỷ lệ 👍 / tương tác thực tế trên Dashboard (trực tuyến, trong demo là dữ liệu giả lập).

**H8. Hệ thống tốt lên theo thời gian bằng cách nào?**
Ba đường: máy mới vào catalog gợi ý ngay sau khi lưu (lazy learning, đồng bộ sang ML service), nhãn được nhân viên xác nhận → admin xuất CSV, đưa vào `catalog_vn.csv` (bước thủ công, huấn luyện chỉ đọc file này) → huấn luyện bản "Dự phòng" → so macro-F1 với bản đang dùng → duyệt ("Đưa vào sử dụng"), và phản hồi 👎 cho admin thấy lý do chê phổ biến để tự chỉnh trọng số trong Cấu hình tri thức (chưa có bước tự sinh đề xuất).

**H9. Vì sao không tự động promote mô hình mới?**
Sai lầm của mô hình ảnh hưởng trực tiếp người mua. Quy tắc định lượng lọc trước, con người duyệt sau; có rollback một chạm.

**H10. Sao không dùng collaborative filtering?**
Người mua laptop mua rất thưa (vài năm một lần), ma trận người dùng–sản phẩm cực thưa và gặp vấn đề khởi đầu lạnh. Content-based dùng được ngay từ người dùng đầu tiên. Collaborative là hướng phát triển khi có đủ dữ liệu tương tác.

**H11. Khi catalog lên hàng chục nghìn máy?**
Mô hình A đã dùng KD-tree (scikit-learn tự chọn): trung vị khoảng 6 ms với 800 máy, khoảng 8 đến 19 ms khi thử 80.000 máy (hai lần đo, docs/21 mục 7). Mô hình B vẫn so lần lượt từng máy (brute force) vì dùng khoảng cách tự viết, nên cần lọc cứng ở backend trước để thu hẹp số máy; chưa đo Mô hình B ở quy mô này. Lớn hơn nữa thì dùng thư viện tìm gần đúng (ANN). (Độ trễ cả luồng chưa đo ở quy mô này; NFR-01 đo cả luồng qua backend, p95 < 800 ms).

**H12. Lời nguyền số chiều?**
Mô hình A chỉ 11 đặc trưng (9 liên tục đã chuẩn hóa + 2 nhị phân), Mô hình B 16 đặc trưng; hãng máy đi vào dưới dạng `brand_tier` 1–5 chứ không one-hot — khoảng cách vẫn có ý nghĩa phân biệt.

**H13. Điểm "phù hợp 91%" có phải xác suất?**
Không — đó là biến đổi `100·exp(−d/τ)` của khoảng cách để dễ đọc, τ = 0,9 cố định (không chuẩn hóa theo top-N nên so sánh được giữa các lần truy vấn). Giao diện ghi "độ phù hợp", không ghi "xác suất".

## 4. Hạn chế nên chủ động nêu
- Catalog là dữ liệu tổng hợp có logic (1.000 máy), không phải thu thập thật; giá là ảnh chụp tại thời điểm sinh.
- Điểm benchmark là một chỉ số tổng hợp, không phản ánh hết tản nhiệt, độ bền, chất lượng bàn phím.
- Ranh giới Gaming – Đồ họa vốn mờ, một máy thực tế có thể thuộc cả hai.
- Phản hồi trong demo phần lớn là giả lập; cần triển khai thật để đo tiêu chí thành công.

**Hướng phát triển:** học trọng số từ phản hồi (metric learning), kết hợp collaborative khi đủ dữ liệu, cập nhật giá tự động qua API đối tác, đa nhãn phân khúc.
