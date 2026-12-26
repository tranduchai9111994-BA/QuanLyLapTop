/**
 * Bản đồ "chỗ này trên giao diện nằm ở đâu trong code", dùng cho nút "Mã nguồn" (components/admin/CodeHint.tsx).
 *
 * KHÔNG ghi số dòng ở đây: `anchor` là một đoạn chữ có thật và chỉ xuất hiện MỘT lần trong file; số dòng được dò lại mỗi lần
 * bấm (codeMapPlugin.ts) nên sửa code vẫn trỏ đúng. Đổi tên hàm thì sửa `anchor`; kiểm tra bằng `npm run check:code-map`.
 */
export type CodeLayer = 'Giao diện' | 'Backend' | 'ML';

export interface CodeSpot {
  layer: CodeLayer;
  /** Đoạn code này làm gì, nói bằng lời để đọc cho người hỏi. */
  what: string;
  /** Đường dẫn tính từ thư mục gốc dự án. */
  file: string;
  anchor: string;
  /** Số dòng code hiện kèm, tính từ dòng chứa `anchor` (mặc định 1). */
  lines?: number;
}

export interface CodeTopic {
  title: string;
  /** Quy tắc tìm file, nói trong một câu. */
  tip: string;
  spots: CodeSpot[];
}

const FEATURES = 'ml-service/app/data/features.py';
const CLASSIFIER = 'ml-service/app/models/classifier.py';
const TRAIN = 'ml-service/app/lifecycle/train.py';
const ML_API = 'ml-service/app/main.py';
const SEGMENT_SERVICE = 'backend/src/modules/laptops/segment.service.ts';
const MODELS_ROUTES = 'backend/src/modules/models/models.routes.ts';
const LABELS_ROUTES = 'backend/src/modules/labels/labels.routes.ts';
const MATH_MODAL = 'frontend/src/components/admin/SegmentMathModal.tsx';

export const CODE_MAP = {
  predictFlow: {
    title: 'Luồng xử lý khi AI gợi ý phân khúc',
    tip: 'Cùng tên "predict-segment" ở cả 3 tầng: giao diện, backend và main.py của ML.',
    spots: [
      { layer: 'Giao diện', what: '1. Giao diện gửi cấu hình máy', file: 'frontend/src/components/admin/SegmentSuggester.tsx', anchor: "await api.post('/laptops/predict-segment'" },
      { layer: 'Backend', what: '2. Cổng nhận yêu cầu, kiểm tra quyền', file: 'backend/src/modules/laptops/laptops.routes.ts', anchor: "laptopsRouter.post('/predict-segment'", lines: 3 },
      { layer: 'Backend', what: '3. Tra điểm CPU/GPU trong bảng benchmark', file: SEGMENT_SERVICE, anchor: 'const [cpu, gpu] = await Promise.all([', lines: 4 },
      { layer: 'Backend', what: '4. Gửi 11 thông số sang ML', file: SEGMENT_SERVICE, anchor: "await mlClient.post('/predict-segment'", lines: 18 },
      { layer: 'ML', what: '5. Mô hình dự đoán và trả kết quả', file: ML_API, anchor: '@app.post("/predict-segment")', lines: 3 },
    ],
  },
  zscore: {
    title: 'Chuẩn hóa 11 thông số (log₂ và z-score)',
    tip: 'Chuẩn hóa là xử lý đặc trưng, nên nằm ở data/features.py.',
    spots: [
      { layer: 'ML', what: 'Hàm dựng bước chuẩn hóa: điền thiếu, log₂, z-score', file: FEATURES, anchor: 'def build_model_a_preprocessor' },
      { layer: 'ML', what: 'Dòng lấy log₂ cho RAM và SSD', file: FEATURES, anchor: '("log", FunctionTransformer(np.log2' },
      { layer: 'ML', what: 'Dòng tính z-score: (giá trị − trung bình) ÷ độ lệch chuẩn', file: FEATURES, anchor: '("sc", StandardScaler()),  # z-score' },
      { layer: 'ML', what: 'Danh sách 11 thông số đưa vào mô hình', file: FEATURES, anchor: 'MODEL_A_FEATURES = NUMERIC_LOG' },
      { layer: 'ML', what: 'Lấy trung bình và độ lệch chuẩn để trình bày trên bảng', file: 'ml-service/app/models/segment_explain.py', anchor: 'def scaling_info' },
    ],
  },
  distance: {
    title: 'Đo khoảng cách và tìm k máy gần nhất',
    tip: 'Khoảng cách do thư viện scikit-learn tính: khai báo ở models/classifier.py, gọi kneighbors ở main.py.',
    spots: [
      { layer: 'ML', what: 'Tìm các máy gần nhất và khoảng cách tới chúng', file: ML_API, anchor: 'neigh_dist, neigh_idx = knn.kneighbors(Z)' },
      { layer: 'ML', what: 'Khai báo thuật toán kNN, đứng sau bước chuẩn hóa', file: CLASSIFIER, anchor: 'def build_pipeline', lines: 6 },
      { layer: 'ML', what: 'Hai cách đo được so sánh: Euclidean và Manhattan', file: CLASSIFIER, anchor: '"knn__metric": [' },
      { layer: 'Giao diện', what: 'Tính hiệu từng cột để trình bày trên bảng', file: MATH_MODAL, anchor: 'const diffs = features.map(', lines: 4 },
    ],
  },
  vote: {
    title: 'Láng giềng bỏ phiếu',
    tip: 'Cách đếm phiếu là tham số weights của kNN, nên cũng ở models/classifier.py.',
    spots: [
      { layer: 'ML', what: 'Hai cách tính phiếu được so sánh: uniform và distance', file: CLASSIFIER, anchor: '"knn__weights": [' },
      { layer: 'ML', what: 'Lấy nhãn của từng láng giềng', file: ML_API, anchor: 'train_labels = knn.classes_[knn._y]' },
      { layer: 'Giao diện', what: 'Tính số phiếu của mỗi máy để trình bày trên bảng', file: MATH_MODAL, anchor: 'function voteWeights(', lines: 6 },
    ],
  },
  probability: {
    title: 'Số phiếu thành xác suất và nhãn',
    tip: 'main.py gọi predict_proba của scikit-learn; khi mỗi máy một phiếu thì xác suất = số phiếu ÷ k.',
    spots: [
      { layer: 'ML', what: 'Tính xác suất của 4 phân khúc', file: ML_API, anchor: 'proba = registry.model.predict_proba(' },
      { layer: 'ML', what: 'Chọn phân khúc có xác suất cao nhất', file: ML_API, anchor: 'order = np.argsort(row_proba)', lines: 4 },
    ],
  },
  threshold: {
    title: 'So với ngưỡng tin cậy khi lưu máy',
    tip: 'Duyệt tự động hay chờ xác minh là quy tắc nghiệp vụ, nên nằm ở backend.',
    spots: [
      { layer: 'Backend', what: 'Quyết định: tự duyệt hay đưa vào hàng đợi', file: SEGMENT_SERVICE, anchor: "const status = requested ? 'VERIFIED'" },
      { layer: 'Backend', what: 'Đọc ngưỡng từ Cấu hình tri thức', file: SEGMENT_SERVICE, anchor: 'async function getConfidenceThreshold', lines: 5 },
      { layer: 'Backend', what: 'Ngưỡng mặc định khi chưa cấu hình', file: SEGMENT_SERVICE, anchor: 'const DEFAULT_CONFIDENCE_THRESHOLD =' },
    ],
  },
  review: {
    title: 'Hàng đợi Duyệt nhãn',
    tip: 'Nghiệp vụ duyệt nhãn nằm ở backend/src/modules/labels.',
    spots: [
      { layer: 'Backend', what: 'Lấy danh sách máy đang chờ', file: LABELS_ROUTES, anchor: "labelsRouter.get('/review-queue'" },
      { layer: 'Backend', what: 'Lưu nhãn khi bấm Duyệt', file: LABELS_ROUTES, anchor: "labelsRouter.patch('/review-queue/:laptopId'" },
      { layer: 'Backend', what: 'Bảo vệ nhãn người đã duyệt, mô hình không ghi đè', file: SEGMENT_SERVICE, anchor: 'function isHumanDecided', lines: 3 },
      { layer: 'Backend', what: 'Xuất nhãn đã duyệt ra CSV', file: LABELS_ROUTES, anchor: "labelsRouter.get('/export'" },
    ],
  },
  train: {
    title: 'Huấn luyện mô hình mới',
    tip: 'Huấn luyện thuộc vòng đời mô hình, nên nằm ở lifecycle/train.py.',
    spots: [
      { layer: 'Backend', what: 'Nút Huấn luyện gọi vào đây', file: MODELS_ROUTES, anchor: "modelsRouter.post('/train'", lines: 3 },
      { layer: 'ML', what: 'Cổng nhận lệnh huấn luyện', file: ML_API, anchor: '@app.post("/train")', lines: 2 },
      { layer: 'ML', what: 'Hàm chạy toàn bộ 11 bước huấn luyện', file: TRAIN, anchor: 'def run_training' },
      { layer: 'ML', what: 'Đọc dữ liệu catalog_vn.csv', file: TRAIN, anchor: 'def load_dataset' },
      { layer: 'ML', what: 'Lưu mô hình thành file model.joblib', file: TRAIN, anchor: 'joblib.dump(best_pipe' },
      { layer: 'Backend', what: 'Lưu bản mới ở trạng thái "Dự phòng" (CHALLENGER)', file: MODELS_ROUTES, anchor: "status: 'CHALLENGER'" },
    ],
  },
  crossValidation: {
    title: 'Chọn k bằng kiểm tra chéo (CV)',
    tip: 'Tham số của kNN ở models/classifier.py: PARAM_GRID là các giá trị cần thử, grid_search chọn bộ tốt nhất.',
    spots: [
      { layer: 'ML', what: '64 tổ hợp tham số cần thử', file: CLASSIFIER, anchor: 'PARAM_GRID = {', lines: 5 },
      { layer: 'ML', what: 'Thử từng tổ hợp trên 5 phần, chọn macro-F1 cao nhất', file: CLASSIFIER, anchor: 'def grid_search', lines: 9 },
      { layer: 'ML', what: 'Tính đường cong macro-F1 theo k', file: CLASSIFIER, anchor: 'def k_curve' },
      { layer: 'ML', what: 'Chọn k chỉ trên tập học, không dùng tập thi', file: TRAIN, anchor: 'search = grid_search(X_train' },
    ],
  },
  testScore: {
    title: 'Chấm điểm trên tập thi',
    tip: 'Chia dữ liệu và chấm điểm đều nằm trong run_training của lifecycle/train.py.',
    spots: [
      { layer: 'ML', what: 'Chia 80% học, 20% thi', file: TRAIN, anchor: 'X_train, X_test, y_train, y_test = train_test_split(', lines: 3 },
      { layer: 'ML', what: 'Dự đoán tập thi bằng mô hình đã chọn', file: TRAIN, anchor: 'y_pred_test = best_pipe.predict(' },
      { layer: 'ML', what: 'Tính macro-F1', file: TRAIN, anchor: 'test_f1_macro = f1_score(' },
      { layer: 'ML', what: 'Precision, Recall, F1 từng phân khúc', file: TRAIN, anchor: 'report = classification_report(' },
      { layer: 'ML', what: 'Ma trận nhầm lẫn', file: TRAIN, anchor: 'cm = confusion_matrix(' },
    ],
  },
  baseline: {
    title: 'Hai đường cơ sở để so sánh',
    tip: 'Hai mốc so sánh đặt cạnh kNN trong models/classifier.py, tên hàm có chữ baseline.',
    spots: [
      { layer: 'ML', what: 'Luật if-else viết tay', file: CLASSIFIER, anchor: 'def rule_based_baseline', lines: 14 },
      { layer: 'ML', what: 'Luôn đoán phân khúc đông nhất', file: CLASSIFIER, anchor: 'def dummy_baseline', lines: 5 },
      { layer: 'ML', what: 'Chấm luật if-else trên tập thi', file: TRAIN, anchor: 'rule_pred = rule_based_baseline(X_test)', lines: 2 },
    ],
  },
  promote: {
    title: 'Đưa mô hình vào sử dụng',
    tip: 'Quy tắc kiểm duyệt ở backend; việc nạp mô hình ở ML.',
    spots: [
      { layer: 'Backend', what: 'Cổng kiểm tra trước khi đổi mô hình', file: MODELS_ROUTES, anchor: "modelsRouter.post('/:version/promote'" },
      { layer: 'Backend', what: 'Quy tắc 1: không kém bản đang dùng quá 0,02', file: MODELS_ROUTES, anchor: 'if (challengerF1 < championF1 - 0.02)' },
      { layer: 'Backend', what: 'Quy tắc 2: F1 từng phân khúc phải từ 0,5', file: MODELS_ROUTES, anchor: "if (m['f1-score'] < 0.5)" },
      { layer: 'ML', what: 'Nạp mô hình được chọn và ghi nhớ cho lần khởi động sau', file: ML_API, anchor: 'registry.activate(version)', lines: 2 },
      { layer: 'Backend', what: 'Quay lại bản cũ: chuyển ngay, không kiểm tra lại 2 quy tắc', file: MODELS_ROUTES, anchor: "modelsRouter.post('/:version/rollback'", lines: 5 },
    ],
  },
} satisfies Record<string, CodeTopic>;

export type CodeTopicKey = keyof typeof CODE_MAP;
