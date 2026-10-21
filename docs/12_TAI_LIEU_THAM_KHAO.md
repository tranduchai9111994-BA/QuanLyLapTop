# 12 — Tài liệu tham khảo

> Trình bày theo APA. Nhóm kiểm tra lại thông tin xuất bản từng mục trước khi đưa vào báo cáo.

## kNN và khoảng cách
1. Fix, E., & Hodges, J. L. (1951). *Discriminatory analysis. Nonparametric discrimination: Consistency properties* (Technical Report 4). USAF School of Aviation Medicine, Randolph Field, Texas.
2. Cover, T., & Hart, P. (1967). Nearest neighbor pattern classification. *IEEE Transactions on Information Theory, 13*(1), 21–27.
3. Beyer, K., Goldstein, J., Ramakrishnan, R., & Shaft, U. (1999). When is "nearest neighbor" meaningful? In *Proceedings of the 7th International Conference on Database Theory (ICDT)* (pp. 217–235). Springer.

## Hệ khuyến nghị
4. Burke, R. (2002). Hybrid recommender systems: Survey and experiments. *User Modeling and User-Adapted Interaction, 12*(4), 331–370.
5. Lops, P., de Gemmis, M., & Semeraro, G. (2011). Content-based recommender systems: State of the art and trends. In F. Ricci, L. Rokach, B. Shapira, & P. Kantor (Eds.), *Recommender Systems Handbook* (pp. 73–105). Springer.
6. Aggarwal, C. C. (2016). *Recommender Systems: The Textbook*. Springer.
7. Tintarev, N., & Masthoff, J. (2007). A survey of explanations in recommender systems. In *IEEE 23rd International Conference on Data Engineering Workshop* (pp. 801–810).

## Đánh giá, dữ liệu mất cân bằng, gán nhãn
8. Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection. In *Proceedings of IJCAI* (pp. 1137–1143).
9. He, H., & Garcia, E. A. (2009). Learning from imbalanced data. *IEEE Transactions on Knowledge and Data Engineering, 21*(9), 1263–1284.
10. Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46.

## Hệ thống thông minh và công cụ
11. Hulten, G. (2018). *Building Intelligent Systems: A Guide to Machine Learning Engineering*. Apress.
12. Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

## Nguồn dữ liệu (ghi ngày truy cập)
13. Kaggle — *Laptop Prices* dataset. **Hiện chưa dùng trong đồ án** (catalog là dữ liệu tổng hợp có logic, xem `data/README.md`); chỉ đưa vào báo cáo nếu sau này thực sự tải và chạy đối chứng (khi đó ghi đúng tên tác giả, URL, giấy phép).
14. PassMark Software — CPU Benchmarks và Video Card Benchmarks (ghi ngày tra điểm).
15. Trang sản phẩm công khai của các nhà bán lẻ laptop tại Việt Nam — **chưa dùng**: cột `source_url` trong `catalog_vn.csv` hiện chỉ là giá trị giả (`https://example-retailer.vn/mock`); chỉ trích dẫn mục này khi thay bằng catalog thu thập thật.

## Giáo trình môn học
16. Bài giảng C0–C4 môn Xây dựng hệ thống thông minh (GVHD Nguyễn Ngọc Duy): C1 khái niệm hệ thống thông minh; C2 học máy (kNN, khoảng cách Euclidean/Manhattan); C3 xây dựng và triển khai (giám sát, ghi đè tri thức, tạo tri thức mới); C4 phát triển ứng dụng.

## Xử lý văn bản (Mô hình C)
17. Salton, G., & Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. *Information Processing & Management, 24*(5), 513–523. (Cơ sở của TF-IDF dùng trong Mô hình C.)
