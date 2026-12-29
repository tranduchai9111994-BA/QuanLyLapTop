import type { SegmentExplain } from '../components/admin/SegmentMathModal';

/**
 * Tỷ lệ đúng thật theo số phiếu cao nhất, đo bằng kiểm tra chéo 5 phần trên 1.000 máy (docs/21 mục 4,
 * chạy lại: `python -m app.analysis_a.confidence_study`). Chỉ đúng với cấu hình đã đo, xem điều kiện ở `measuredAccuracy`.
 */
const MEASURED: Record<number, { correctPct: number; machines: number }> = {
  3: { correctPct: 47, machines: 30 },
  4: { correctPct: 58, machines: 133 },
  5: { correctPct: 69, machines: 168 },
  6: { correctPct: 87, machines: 211 },
  7: { correctPct: 95, machines: 458 },
};

/** Câu "tỷ lệ phiếu này thực tế đúng bao nhiêu"; null khi mô hình đang dùng khác cấu hình đã đo (không hiện số không còn đúng). */
export function measuredAccuracy(model: SegmentExplain['model'], proba: number): string | null {
  if (model.k !== 7 || model.weights !== 'uniform' || model.metric !== 'euclidean' || model.n_train !== 800) return null;
  const votes = Math.round(proba * model.k);
  const m = MEASURED[votes];
  if (!m) return null;
  return `${Math.round(proba * 100)}% là tỷ lệ phiếu (${votes}/${model.k}), không phải xác suất đúng tuyệt đối. Khi kiểm tra chéo, nhóm ${votes}/${model.k} phiếu đúng khoảng ${m.correctPct}% (${m.machines} máy).`;
}
