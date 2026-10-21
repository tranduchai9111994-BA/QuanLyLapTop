# 01 — Phân tích đề tài và ánh xạ tiêu chí môn học

## 1. Bài toán

Thị trường laptop có hàng trăm mẫu, thông số kỹ thuật dày đặc (CPU, GPU, RAM, SSD, tần số quét, độ phủ màu, trọng lượng, pin). Người mua phổ thông — đặc biệt sinh viên — khó quy đổi "tôi cần máy học lập trình, chơi game nhẹ, dưới 20 triệu" thành cấu hình cụ thể. Nhân viên tư vấn thì mỗi người tư vấn một kiểu, thiếu nhất quán.

**Mục tiêu có ý nghĩa (C1):** giúp người dùng tìm được laptop phù hợp nhu cầu và ngân sách trong dưới 2 phút, với lời giải thích dễ hiểu, và hệ thống tốt dần lên theo phản hồi.

## 2. Vì sao bài toán cần hệ thống thông minh (C1, C3)

Đối chiếu với các dạng bài toán trong slide C1/C3:

| Dạng bài toán (giáo trình) | Thể hiện trong đề tài |
|---|---|
| Vấn đề lớn | Không gian 1.000 mẫu × 11 đặc trưng (Mô hình A) / 16 đặc trưng (Mô hình B) × vô số tổ hợp nhu cầu; luật if-else không bao phủ nổi |
| Vấn đề mở | "Máy phù hợp" không có đáp án duy nhất; phụ thuộc mức ưu tiên từng người |
| Thay đổi theo thời gian | Mẫu mới ra liên tục, giá thay đổi hàng tuần, CPU thế hệ mới đẩy mặt bằng hiệu năng lên |
| Khó nội tại | Ranh giới phân khúc mờ: một máy có thể vừa gaming vừa đồ họa |

Vì sao **không** giải bằng lọc truyền thống: bộ lọc cứng (RAM ≥ 16, giá ≤ 20 tr) trả về hoặc 0 kết quả, hoặc 80 kết quả không xếp hạng. kNN xếp hạng theo **độ gần** với nhu cầu nên luôn trả về các lựa chọn tốt nhất có thể, kể cả khi không máy nào thỏa hoàn toàn.

## 3. Vì sao chọn kNN (C2)

| Tiêu chí | kNN | Ghi chú so sánh |
|---|---|---|
| Có trong danh mục thầy ưu tiên | Có (slide C2 mục "Học máy cổ điển") | |
| Tự nhiên với bài toán khuyến nghị | Rất cao — "tìm sản phẩm gần nhất" chính là kNN | SVM/Naïve Bayes chỉ phân lớp, không xếp hạng |
| Giải thích được | Cao — chỉ ra được các láng giềng và đặc trưng gây khoảng cách | Deep learning khó giải thích |
| Dữ liệu nhỏ (1.000 mẫu) | Phù hợp, không cần huấn luyện nặng | Deep learning cần nhiều dữ liệu hơn |
| Cập nhật khi có máy mới | Chỉ cần thêm điểm vào tập, không cần huấn luyện lại tham số | |

Hệ thống dùng kNN theo **hai vai trò chính** (cộng thêm Mô hình C đọc câu nhu cầu tự do):
- **Mô hình A — kNN phân lớp (`KNeighborsClassifier`)**: gán phân khúc cho laptop mới nhập và suy ra phân khúc từ nhu cầu người dùng. Là học có giám sát đúng nghĩa, đánh giá bằng accuracy / macro-F1.
- **Mô hình B — kNN truy hồi (`NearestNeighbors`)**: tìm top-N laptop gần "hồ sơ lý tưởng" với khoảng cách **một phía có trọng số** (máy mạnh hơn/rẻ hơn/nhẹ hơn mức mong muốn không bị phạt). Đây là khuyến nghị dựa trên nội dung (content-based), dạng hybrid theo phân loại của Burke (2002).
- **Mô hình C — kNN phân loại văn bản (TF-IDF + kNN cosine)**: đọc câu nhu cầu tự do ở Wizard, đoán nhóm nhu cầu rồi điền sẵn hoạt động/ưu tiên.

## 4. Ánh xạ tiêu chí C0–C4

| Chương | Yêu cầu giáo trình | Thiết kế đáp ứng | File |
|---|---|---|---|
| C1 | Mục tiêu có ý nghĩa | Tìm máy phù hợp < 2 phút, có đo đạc | 01 §1, 09 §6 |
| C1 | Trải nghiệm thông minh | Wizard 3 bước, gợi ý phân khúc, giải thích từng máy, laptop tương tự | 08 §3–5 |
| C1 | Trí tuệ cải thiện theo thời gian qua tương tác | Phản hồi 👍 → câu nhu cầu mới cho Mô hình C; nhãn người duyệt → xuất CSV đưa vào dữ liệu huấn luyện Mô hình A → huấn luyện lại | 09 §2 |
| C2 | Thuật toán học máy có giám sát | kNN phân lớp, chọn k bằng cross-validation | 04 §3–5 |
| C2 | Khoảng cách Euclidean / Manhattan | So sánh cả hai trong grid search | 04 §4 |
| C2 | Tiền xử lý, chuẩn hóa | StandardScaler, log2 (RAM/SSD) trong Pipeline | 03 §5 |
| C2 | Đánh giá mô hình | Tách train/test phân tầng, confusion matrix, baseline | 04 §6 |
| C3 | Quy trình xây dựng | 7 giai đoạn có tiêu chí nghiệm thu | 10 |
| C3 | Giám sát tiêu chí thành công | Dashboard KPI + cảnh báo ngưỡng | 09 §6 |
| C3 | Kiểm tra các tương tác (telemetry) | `RecommendationSession`, `InteractionEvent` | 05, 09 §5 |
| C3 | Cân bằng trải nghiệm | Ngưỡng tin cậy: dưới 0,6 thì hỏi lại thay vì khẳng định | 04 §7, 09 §3 |
| C3 | Ghi đè tri thức | Admin duyệt/chọn nhãn, ghim / loại máy, chỉnh trọng số mặc định | 09 §3 |
| C3 | Tạo tri thức mới | Nhãn admin xác nhận (xuất CSV) + phản hồi 👍 → tập huấn luyện mới | 09 §2 |
| C3 | Giảm nhẹ sai lầm | Chế độ dự phòng khi ML lỗi, rollback / xóa phiên bản mô hình dư | 09 §4 |
| C4 | Phát triển ứng dụng | Kiến trúc 3 dịch vụ, API contract, frontend AntD | 06, 07, 08 |

## 5. Nhật ký quyết định

| Mã | Quyết định | Lý do | Phương án loại | Tiêu chí |
|---|---|---|---|---|
| D-01 | kNN hai vai trò (phân lớp + truy hồi) | Theo lựa chọn của nhóm; phân lớp cho chỉ số đánh giá rõ ràng, truy hồi là lõi khuyến nghị | Chỉ truy hồi (thiếu chỉ số có giám sát để bảo vệ) | C2 |
| D-02 | **Nguồn dữ liệu** (xem 03 §1): kế hoạch ban đầu là catalog thị trường VN tự thu thập + Kaggle đối chứng. **Thực tế hiện tại:** catalog 1.000 máy là dữ liệu **tổng hợp có logic** do `data/generate_catalog.py` sinh (ràng buộc CPU–GPU khả dĩ, giá theo cấu hình × hãng, nhãn chấm điểm có nhiễu nên các phân khúc chồng lấn); điểm CPU/GPU là PassMark tham chiếu; **chưa** dùng Kaggle, **chưa** tính Cohen's kappa | Đủ số mẫu mỗi lớp (≥ 100), tái lập được (seed 42), không vướng pháp lý cào dữ liệu. Hạn chế phải nêu khi bảo vệ: nhãn do công thức của nhóm sinh ra nên hội đồng có thể hỏi "mô hình học lại luật của nhóm à?"; thay bằng catalog thật là việc cần làm tiếp (xem `data/README.md`) | Chỉ Kaggle: máy đời 2015–2018, giá EUR, lệch miền | C2, C3 |
| D-03 | 4 phân khúc: Văn phòng – Học tập, Mỏng nhẹ – Di động, Gaming, Đồ họa – Kỹ thuật | Khớp danh mục của các nhà bán lẻ VN; tách Mỏng nhẹ vì trọng lượng/pin là nhu cầu phổ biến. Nếu thiếu dữ liệu, gộp Mỏng nhẹ vào Văn phòng (3 lớp) | 3 lớp cứng | C2 |
| D-04 | Mô hình A **không** dùng giá làm đặc trưng | Phân khúc do cấu hình quyết định; giá biến động theo thời gian gây trôi dữ liệu | Có giá | C2, C3 |
| D-05 | Tách train/test **phân tầng ngẫu nhiên** (stratified), không tách theo thời gian | Dữ liệu là danh mục sản phẩm, không phải chuỗi thời gian. (Khác đề tài kho đồ uống — ở đó dùng tách theo thời gian là đúng) | Tách theo thời gian | C2 |
| D-06 | Khoảng cách **một phía** có trọng số theo mức ưu tiên người dùng (máy vượt mức mong muốn về hiệu năng, giá rẻ, nhẹ thì không bị phạt; hàm đưa thẳng vào metric của `NearestNeighbors`, xem 04 mục 4) | Mỗi người ưu tiên khác nhau; "mạnh hơn nhu cầu" không phải là "xa nhu cầu". Mô hình A vẫn dùng Euclidean/Manhattan chuẩn (chọn trong grid search) | Euclidean đối xứng thuần (phạt cả máy mạnh hơn); Cosine (mất thông tin độ lớn, không hợp đặc trưng giá) | C2 |
| D-07 | Ngưỡng tin cậy 0,6 cho Mô hình A | Dưới ngưỡng → gắn "Cần xác minh", người duyệt quyết định | Luôn tự gán | C3 |
| D-08 | Chuyển phiên bản mô hình phải có người bấm duyệt | An toàn, đúng tinh thần ghi đè tri thức | Tự động promote | C3 |
| D-09 | Giao diện sáng xanh dương – trắng, font Be Vietnam Pro | Công nghệ, tin cậy; font hiển thị dấu tiếng Việt chuẩn | Dark mode mặc định | C4 |
| D-10 | Bỏ cờ "khóa nhãn" (`locked`): nhãn do người quyết định (đã VERIFIED và nguồn khác `MODEL`, hoặc có người xác nhận) tự được bảo vệ khỏi việc mô hình ghi đè | Bớt một thao tác thủ công; cột `locked` còn trong schema chỉ để tương thích dữ liệu cũ | Nút khóa nhãn riêng ở màn Duyệt nhãn | C3 |
| D-11 | Huấn luyện lại **không** tự thay mô hình đang dùng; chỉ nút "Đưa vào sử dụng" mới đổi `LATEST` (cụ thể hóa D-08) | Phiên bản mới ở trạng thái "Dự phòng", admin xem macro-F1/ma trận/baseline rồi mới duyệt | Tự promote sau khi train | C3 |

## 6. Phạm vi

**Trong phạm vi:** tư vấn theo nhu cầu, danh mục, so sánh, laptop tương tự, yêu thích, phản hồi, quản trị laptop / benchmark / mô hình / tri thức, dashboard.
**Ngoài phạm vi:** đặt hàng, thanh toán, tồn kho, cào dữ liệu tự động từ website bán lẻ.
