# 21 — Mô hình A: góc nhìn mở rộng cho buổi trình bày cuối kỳ

> **File này bổ sung điều gì?** File [19](19_BAI_TRINH_BAY_MO_HINH_A.md) dạy cách nói từng bước, file [20](20_MO_HINH_A_BAN_CHAT.md) giải thích
> bản chất. File này trả lời các câu mà hai file đó chưa đo: *kNN so với thuật toán khác ra sao, điểm có chắc không,
> còn cải thiện được bao nhiêu, lúc nào mô hình không đáng tin.*
>
> **Số liệu:** đo ngày 26/12/2026 trên `data/processed/catalog_vn.csv` (1.000 máy) và bản mô hình đang dùng
> `clf-2026.09.27-160831`. Các số chính đã được tính lại bằng một chương trình độc lập và khớp nhau. Chỗ nào chỉ đo một lần, bài ghi rõ.

---

## 0. Tóm tắt 30 giây (nói được ngay)

"Mô hình A đạt macro-F1 **0,787** trên 200 máy giữ riêng, khoảng tin cậy 95% là **0,72 đến 0,85**. Nhóm đã so với 6 thuật toán khác:
**Random Forest chính xác hơn, 0,84 so với 0,78** ở cùng cách đo. Nhóm vẫn chọn kNN vì mỗi kết quả đều chỉ ra được 7 máy làm bằng chứng,
và cùng một cách làm dùng được cho phần gợi ý. Điểm yếu là phân khúc Đồ họa. Vì vậy hệ thống chuyển máy có độ tin cậy dưới 60%
cho nhân viên xác minh."

| Con số | Ý nghĩa | Mục |
|---|---|---|
| 0,787 (0,72 đến 0,85) | điểm trên 200 máy giữ riêng, kèm khoảng tin cậy | 2 |
| 0,78 / 0,84 / khoảng 0,87 | kNN / Random Forest / mức tham chiếu khi biết đúng công thức gán nhãn | 1, 3 |
| 95% | tỷ lệ đúng thật khi cả 7 phiếu cùng một phân khúc | 4 |
| 50% | số máy Đồ họa (CREATOR) được nhận ra khi kiểm tra chéo | 6 |

**Trước đây tài liệu còn thiếu gì?**

| Góc nhìn | Trước | Nay |
|---|---|---|
| kNN chạy thế nào, tính tay từng bước | đủ (file 13, 19, 20) | giữ nguyên |
| So với thuật toán khác | chưa đo | mục 1 |
| Độ chắc chắn của điểm số | chỉ có một con số | mục 2 |
| Còn cải thiện được bao nhiêu | chưa có | mục 3 |
| "Độ tin cậy 100%" có thật là 100% không | chưa kiểm tra | mục 4 |
| Vai trò của 11 đặc trưng | mới bỏ thử 2 cột | mục 5 |
| Vì sao yếu ở CREATOR, đã thử sửa chưa | mới nêu hiện tượng | mục 6 |
| Máy lạ, dữ liệu thiếu | chưa có | mục 7 |

---

## 1. So với 6 thuật toán khác

**Lời nói:** "Nhóm cho 7 thuật toán làm cùng một đề: cùng 1.000 máy, cùng 11 đặc trưng, cùng 50 lượt chấm."

| Thuật toán | macro-F1 | Nhận ra CREATOR | Chênh với kNN (khoảng tin cậy 95%) | Kết luận |
|---|---|---|---|---|
| **kNN (đang dùng)** | **0,780** | 0,50 | — | mốc so sánh |
| Random Forest | **0,840** | 0,70 | +0,060 (+0,031 đến +0,089) | **hơn rõ** |
| HistGradientBoosting | 0,831 | 0,72 | +0,052 (+0,025 đến +0,079) | **hơn rõ** |
| SVM (RBF) | 0,802 | 0,55 | +0,022 (−0,005 đến +0,049) | chưa đủ bằng chứng khác nhau |
| Logistic Regression | 0,800 | 0,59 | +0,020 (−0,011 đến +0,051) | chưa đủ bằng chứng khác nhau |
| Decision Tree | 0,793 | 0,66 | +0,013 (−0,021 đến +0,047) | chưa đủ bằng chứng khác nhau |
| Gaussian Naive Bayes | 0,469 | 0,05 | −0,311 (−0,362 đến −0,260) | kém rõ |

**Cách đọc:** khoảng tin cậy chứa số 0 nghĩa là chưa kết luận được bên nào hơn.

**Vậy vì sao vẫn chọn kNN?**
1. **Có bằng chứng cụ thể cho từng kết quả.** Màn hình chỉ ra 7 máy thật đã bỏ phiếu. Nhân viên kiểm tra lại được ngay.
2. **Một ý tưởng dùng cho cả hệ thống.** Mô hình B cũng tìm "máy gần nhất" để gợi ý.
3. **Có đường an toàn.** Máy có độ tin cậy thấp được chuyển cho người xác minh.
4. **Cái giá:** khoảng 0,06 macro-F1. Nếu ưu tiên độ chính xác, Random Forest là hướng nâng cấp đầu tiên.

**Hạn chế nói thẳng:**
- kNN đã được dò 64 tổ hợp tham số, sáu đối thủ dùng tham số mặc định. Vì vậy phép so đang hơi *có lợi cho kNN*.
- Nhãn sinh từ một công thức có nhiều ngưỡng. Mô hình dạng cây *có thể* hợp với kiểu dữ liệu này, nên không suy ra thứ hạng trên máy thật.

**Tự kiểm tra** (khoảng 5 phút, đứng ở thư mục `ml-service`):

```powershell
python -m app.analysis_a.compare_algorithms
```

---

## 2. Con số 0,787 chắc đến đâu?

**Lời nói:** "0,787 là kết quả trên một đề thi 200 máy. Đổi đề thì điểm dao động, nên nhóm báo kèm khoảng tin cậy."

| Con số | Đo cái gì | Khi nào dùng |
|---|---|---|
| **0,787** (0,72 đến 0,85) | mô hình đang dùng, trên 200 máy giữ riêng | số chính khi báo cáo |
| **0,779** ± 0,032 | đúng bộ tham số đang dùng, kiểm tra chéo 5 phần trên 1.000 máy | nêu kèm để cho thấy điểm ổn định |
| **0,770** ± 0,065 | cả quy trình "dò tham số rồi học" (nested CV) | khi bị hỏi "điểm có lạc quan không?" |
| 0,794 ± 0,046 | điểm của bộ thắng trong 64 tổ hợp | chỉ để giải thích cách chọn k, vì hơi lạc quan |
| 0,773 ± 0,044 | `evaluate.py`, dùng **k = 15, weights = distance** | không phải mô hình đang dùng |

- **Đính chính:** các bản trước gọi 0,773 là điểm "chạy lại" của mô hình A. Thật ra `evaluate.py:249` cố định k = 15 và distance.
  Với đúng mô hình đang dùng (k = 7, uniform), số tương ứng là **0,779**. Hai cấu hình không khác nhau rõ (chênh −0,004, khoảng −0,028 đến +0,021).
- **Mục tiêu 0,75:** điểm đo được 0,787 đã đạt. Nhưng cận dưới là 0,72, nên nói "đạt trên tập thi", không nói "chắc chắn luôn đạt".
- **k = 7 có phải tốt nhất không?** Năm lượt nested CV chọn ra k = 17, 7, 5, 5, 13. Nên nói: "k = 7 nằm trong vùng cho điểm tốt".
- **Một chi tiết nhỏ:** khi hai phân khúc hòa phiếu, giao diện và hàm `predict()` có thể chọn nhãn khác nhau. Trên 200 máy thi có 3 máy như vậy;
  tính theo nhãn giao diện hiện thì macro-F1 là 0,771. Cả 3 máy đều có độ tin cậy 43%, nên thuộc diện cần người xác minh.

**Tự kiểm tra:** cùng lệnh ở mục 1, xem phần (b), (c), (d) của kết quả in ra.

---

## 3. Còn cải thiện được bao nhiêu?

**Lời nói:** "Nhãn trong dữ liệu có thêm nhiễu mô phỏng. Vì thế ngay cả người biết đúng công thức gán nhãn cũng không thể đạt 100%."

- Nhiễu đã làm đổi nhãn của **113 trên 1.000 máy**.
- Biết đúng công thức và cả giá bán thì macro-F1 kỳ vọng khoảng **0,87**. Đây là *mức tham chiếu*, không phải giới hạn tuyệt đối:
  trên một tập nhỏ 200 máy, một mô hình vẫn có thể vượt mức này nhờ may rủi.

```
đoán lớp đông   luật if-else        kNN    Random Forest   mức tham chiếu
    0,13            0,63            0,78       0,84            0,87
```

(Hai mốc đầu đo trên 200 máy giữ riêng, ba mốc sau đo trên 1.000 máy; dùng để hình dung vị trí, không trừ trực tiếp cho nhau.)

- Từ 0,78 lên 0,84 là phần **do giới hạn của kNN**, vì Random Forest dùng cùng dữ liệu mà làm tốt hơn. Không đổ hết cho nhiễu.
- **Thêm dữ liệu có giúp không?** Có, nhưng chậm dần:

| Số máy để học | 100 | 200 | 400 | 600 | 800 |
|---|---|---|---|---|---|
| macro-F1 (k = 7) | 0,70 | 0,74 | 0,76 | 0,76 | 0,78 |

Thử sinh thêm dữ liệu cùng công thức: 3.000 máy đạt khoảng 0,80; 20.000 máy khoảng 0,82 (đo một lần, bằng chương trình kiểm chứng riêng).

**Tự kiểm tra** (vài phút, nên chạy trước buổi trình bày):

```powershell
python -m app.analysis_a.noise_ceiling
```

---

## 4. "Độ tin cậy" có đáng tin không?

**Lời nói:** "Độ tin cậy là tỷ lệ phiếu. Nhóm kiểm tra xem tỷ lệ phiếu đó có khớp với tỷ lệ đúng thật hay không."

| Số phiếu cao nhất | Giao diện hiện | Số máy | Đúng thật | Hệ thống làm gì |
|---|---|---|---|---|
| 3/7 | 43% | 30 | 47% | chờ xác minh |
| 4/7 | 57% | 133 | 58% | chờ xác minh |
| 5/7 | 71% | 168 | 69% | tự duyệt |
| 6/7 | 86% | 211 | 87% | tự duyệt |
| 7/7 | 100% | 458 | **95%** | tự duyệt |

(Kiểm tra chéo 5 phần trên 1.000 máy.)

- Càng nhiều phiếu thì càng đúng, lệch trung bình khoảng 3 điểm %.
- **Câu nên nói khi giao diện hiện 100%:** "100% nghĩa là cả 7 máy gần nhất cùng phân khúc. Thực tế nhóm này đúng khoảng 95%."

**Ngưỡng 0,6 đổi lấy điều gì?** Với k = 7, ngưỡng 0,6 nghĩa là cần ít nhất 5 phiếu.

| Cần ít nhất | Tự duyệt | Đúng trong nhóm tự duyệt | Phải xác minh tay |
|---|---|---|---|
| 4/7 | 970 máy | 84% | 30 |
| **5/7 (đang dùng)** | **837 máy** | **88%** | **163** |
| 6/7 | 669 máy | 93% | 331 |
| 7/7 | 458 máy | 95% | 542 |

- Ngưỡng hiện tại đưa 72 trên 173 máy đoán sai vào hàng đợi. **101 máy sai vẫn được tự duyệt**, nên hàng đợi giảm rủi ro chứ không xóa hết.
- Với 120 máy Đồ họa thật: 69 máy được tự duyệt, trong đó 36 máy sai. Ngưỡng này chưa bảo vệ tốt phân khúc Đồ họa.
- Cửa hàng muốn chắc hơn thì nâng ngưỡng ở trang Cấu hình tri thức. Đổi lại, nhân viên phải duyệt nhiều hơn.

**Tự kiểm tra** (dưới 1 phút):

```powershell
python -m app.analysis_a.confidence_study
```

---

## 5. Trong 11 đặc trưng, cái nào có ích?

**Lời nói:** "Nhóm bỏ từng cột ra rồi chấm lại. Điểm giảm càng nhiều thì cột đó càng có ích."

| Bỏ cột | Điểm đổi | Nhận xét |
|---|---|---|
| Tần số quét | −0,038 | dấu hiệu rõ nhất, tách Gaming |
| Chuẩn màu sRGB | −0,026 | có dấu hiệu, tách Đồ họa |
| Cân nặng | −0,024 | có dấu hiệu, tách Mỏng nhẹ và Gaming |
| RAM, pin, điểm GPU, card rời | −0,011 đến −0,016 | chưa đủ rõ |
| Mật độ điểm ảnh, CPU, màn hình, SSD | −0,005 đến +0,009 | chưa đủ rõ |

- **Không nói "GPU không quan trọng".** Cân nặng, card rời và điểm GPU đi cùng nhau rất chặt (tương quan 0,84 đến 0,93), nên bỏ một cột thì
  hai cột còn lại bù vào.
- **Có nên bỏ SSD không?** Chưa. Mức +0,009 nằm trong dao động ngẫu nhiên.
- **Vì sao không dùng giá?** Nhóm đã thử thêm giá: +0,004, không phân biệt được với 0. Vì vậy quyết định D-04 (không dùng giá) không làm mất điểm đo được.
- **Điểm có thể bị hỏi vặn:** hai cột có/không (card rời, sRGB) đang giữ nguyên 0 và 1, nên mỗi cột chỉ góp khoảng 2,5% vào khoảng cách, trong khi mỗi
  cột số góp khoảng 10,5%. Thử chuẩn hóa cả hai cột: 0,800 thay vì 0,780. Mức tăng này *sát ranh giới* có ý nghĩa, nên là hướng cải tiến cần kiểm chứng thêm.
- **Nhiều cột hơn có tốt hơn không?** Không. Thêm 10 cột ngẫu nhiên thì điểm giảm còn khoảng 0,70. Đây là "lời nguyền số chiều" của kNN.

**Tự kiểm tra** (3 đến 4 phút):

```powershell
python -m app.analysis_a.feature_study
```

---

## 6. Vì sao yếu ở phân khúc Đồ họa, và nhóm đã thử gì?

**Lời nói:** "Trong 120 máy Đồ họa, mô hình nhận đúng 59. Có 46 máy bị xếp sang Gaming, vì cấu hình rất giống nhau."

| Trung vị | Đồ họa, đoán đúng | Đồ họa, bị xếp sang Gaming | Gaming thật |
|---|---|---|---|
| Mật độ điểm ảnh (ppi) | 216 | **145** | 141 |
| Tần số quét (Hz) | 90 | **120** | 144 |

Máy Đồ họa bị nhầm thường có màn hình gần giống máy Gaming.

**Nhóm đã thử nhiều cách khắc phục; bảng nêu hai cách tiêu biểu, so với giữ nguyên:**

| Cách | macro-F1 | Nhận ra Đồ họa | Nhận ra Gaming |
|---|---|---|---|
| Giữ nguyên (đang dùng) | 0,780 | 0,50 | 0,93 |
| Nhân bản máy Đồ họa khi học (oversample) | 0,756 | 0,73 | 0,78 |
| Đặt mức phiếu riêng cho Đồ họa | 0,783 | 0,59 | 0,88 |

- Cách nào cũng là **đánh đổi**: nhận thêm máy Đồ họa thì nhầm thêm máy Gaming. Chưa cách nào cải thiện rõ điểm chung, nên nhóm giữ nguyên.
- Nguyên nhân gồm **cả hai**: Đồ họa ít máy (120 so với 335 Gaming) và cấu hình chồng lấn.
- Random Forest nhận ra khoảng 70% máy Đồ họa mà vẫn tăng điểm chung. Đây là hướng cải tiến có cơ sở nhất.

**Tự kiểm tra** (khoảng 1 phút):

```powershell
python -m app.analysis_a.creator_errors
```

---

## 7. Khi nào không nên tin mô hình?

1. **Máy khác hẳn dữ liệu đã học.** kNN luôn tìm ra 7 máy "gần nhất", kể cả khi chúng rất xa.
   Ví dụ giả định: máy 480 Hz nhưng card tích hợp yếu vẫn được **7/7 phiếu Gaming**. Khoảng cách trung bình tới 7 máy là 5,72, trong khi 99% máy đã học
   chỉ ở mức 2,53 trở xuống. **Hệ thống hiện chưa cảnh báo trường hợp này.** Hướng cải tiến: khoảng cách trung bình lớn hơn 2,53 thì chuyển sang xác minh.
2. **Thiếu tần số quét.** Hệ thống điền mặc định 60 Hz. Nếu *mọi* máy đều thiếu thì tỷ lệ đúng giảm từ 83% xuống 76%. Nên nhập đủ tần số quét, nhất là máy Gaming.
3. **Suy phân khúc từ hoạt động ở Wizard.** Đầu vào là một "máy tưởng tượng" ghép từ trung vị và các phân vị của từng cột, nên **không được lấy 0,787 làm điểm của bước này**.
   Chọn *Lập trình + Chơi game* ra Văn phòng 5/7; chỉ chọn *Chơi game* mới ra Gaming 4/7 (57%).
4. **Dữ liệu là tổng hợp.** Mọi điểm số cho biết mô hình khôi phục công thức gán nhãn tốt đến đâu, chưa phải độ chính xác ngoài thị trường.

**Tốc độ:** trung vị khoảng 6 mili giây mỗi máy với 800 máy đã học; thử nhân lên 80.000 máy khoảng 8 đến 19 mili giây (hai lần đo trên máy của nhóm, dao động theo tải máy, chỉ tính phần mô hình).
Với cấu hình hiện tại, scikit-learn tự chọn cấu trúc `kd_tree`, không so lần lượt với từng máy.

---

## 8. Câu hỏi hội đồng (tự trả lời trước, rồi đối chiếu)

**M1. Random Forest tốt hơn, sao không dùng?**
- Trả lời: "Đúng là chính xác hơn khoảng 0,06. Nhóm ưu tiên việc giải thích được từng kết quả bằng 7 máy thật và dùng chung cách làm với phần gợi ý. Nếu triển khai thật
  và ưu tiên độ chính xác, nhóm sẽ thử Random Forest trước."
- Bằng chứng: bảng mục 1. Hạn chế: mới so trên dữ liệu tổng hợp.

**M2. 0,787 là may hay thật?**
- Trả lời: "Khoảng tin cậy là 0,72 đến 0,85. Kiểm tra chéo trên 1.000 máy cho 0,779, gần với kết quả này."
- Hạn chế: khoảng này chỉ tính dao động do chọn 200 máy thi.

**M3. Giao diện hiện 100%, vậy có chắc chắn đúng không?**
- Trả lời: "Không. 100% là 7 trên 7 phiếu. Thực tế nhóm này đúng khoảng 95%."

**M4. Vì sao ngưỡng 60% mà không phải 80%?**
- Trả lời: "Ngưỡng 80% cần 6 phiếu: tỷ lệ đúng tăng từ 88% lên 93%, nhưng số máy phải duyệt tay tăng từ 163 lên 331. Đây là lựa chọn nghiệp vụ, đổi được trong Cấu hình tri thức."

**M5. Phân khúc Đồ họa chỉ nhận ra một nửa, nhóm xử lý thế nào?**
- Trả lời: "Nhóm đã thử nhân bản dữ liệu và đặt mức phiếu riêng. Cả hai đều làm giảm khả năng nhận ra Gaming, nên nhóm giữ nguyên và nêu rõ đây là hạn chế."
- Hạn chế: hàng đợi không bắt hết; 36 trên 69 máy Đồ họa được tự duyệt vẫn sai.

**M6. Thêm dữ liệu thì có tốt hơn không?**
- Trả lời: "Có nhưng chậm dần. Từ 400 lên 800 máy chỉ tăng khoảng 0,02, nhỏ hơn dao động giữa các lần chia."

**M7. Đưa một máy rất lạ vào thì sao?**
- Trả lời: "Mô hình vẫn trả lời, có khi rất tự tin. Hệ thống chưa cảnh báo. Nhóm đã xác định được cách làm: so khoảng cách trung bình với mức 2,53."

**M8. Nhãn do công thức sinh ra, vậy mô hình có ý nghĩa gì?**
- Trả lời: "Đồ án chứng minh quy trình hoàn chỉnh: chuẩn hóa, chọn tham số, đánh giá, giải thích, người xác minh, đổi phiên bản. Khi có dữ liệu thật, chỉ cần thay file dữ liệu
  và chạy lại quy trình này."
- Hạn chế: điểm số trên dữ liệu thật có thể khác.

---

## 9. Nói thế nào cho đúng mực

| Không nên nói | Nên nói |
|---|---|
| "kNN là tốt nhất" | "kNN phù hợp vì giải thích được; Random Forest chính xác hơn" |
| "k = 7 là tối ưu" | "k = 7 có điểm trung bình cao nhất trong các giá trị đã thử" |
| "Tin cậy 100% là chắc chắn đúng" | "7 trên 7 phiếu, thực tế đúng khoảng 95%" |
| "Hàng đợi chặn hết lỗi" | "Hàng đợi đưa khoảng 4 trên 10 lỗi cho người xem lại" |
| "Đã đạt mức tối đa" | "Đạt gần 90% mức tham chiếu, vẫn còn chỗ cải thiện" |

## 10. Thầy hỏi "phần này nằm ở đâu trong mã nguồn?"

Bấm nút **Mã nguồn** cạnh mỗi bước trên giao diện quản trị. Cửa sổ hiện file, số dòng và vài dòng code thật; bấm **Mở trong VS Code** để tới đúng chỗ.
Nút chỉ có khi chạy bằng `start-smartlap` hoặc `npm run dev`, không có trong bản build.

| Phần được hỏi | Quy tắc nhớ | File |
|---|---|---|
| Chuẩn hóa | xử lý đặc trưng thì ở `data` | `ml-service/app/data/features.py` |
| kNN, k, cách đo | mô hình thì ở `models` | `ml-service/app/models/classifier.py` |
| Huấn luyện, chấm điểm | vòng đời thì ở `lifecycle` | `ml-service/app/lifecycle/train.py` |
| Dự đoán một máy | cổng nhận yêu cầu | `ml-service/app/main.py` |
| Ngưỡng, hàng đợi | quy tắc nghiệp vụ thì ở `backend` | `backend/src/modules/laptops/segment.service.ts` |
| Bảng 5 bước | phần trình bày thì ở `frontend` | `frontend/src/components/admin/SegmentMathModal.tsx` |

Trước buổi trình bày, kiểm tra mọi nút còn trỏ đúng (đứng ở thư mục `frontend`):

```powershell
npm run check:code-map
```

## 11. Hướng phát triển, xếp theo mức ưu tiên

1. Thu thập máy thật và cho hai người gán nhãn độc lập.
2. Thử Random Forest, giữ phần "7 máy gần nhất" để giải thích.
3. Cảnh báo máy lạ dựa trên khoảng cách trung bình.
4. Kiểm chứng việc chuẩn hóa hai cột có/không.
