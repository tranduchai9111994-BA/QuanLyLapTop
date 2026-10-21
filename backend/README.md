# backend — SmartLap API (Express + TypeScript + Prisma + SQL Server)

## Chạy

```bash
npm install
npx prisma migrate dev     # can SQL Server that (xem .env)
npm run seed                # 3 tai khoan demo + catalog + benchmark
npm run seed:telemetry      # 400 phien tu van gia lap cho dashboard/phan hoi
npm run dev                  # http://localhost:4000
npm run test                 # vitest (hiện mới có src/modules/labels/labelExport.test.ts)
npm run build && npm start   # biên dịch TypeScript rồi chạy dist/server.js
```

Khi khởi động, backend tự đồng bộ catalog sang ML service (thử lại tối đa 60 lần x 5 giây nếu ML chưa lên),
đồng bộ lại lúc 02:00 hằng ngày, và quét cảnh báo mỗi giờ (cron `node-cron` trong `src/server.ts`).

Dữ liệu mẫu bổ sung cho các màn quản trị (chạy trong thư mục `backend/`, không tự chạy khi `npm run seed`):

```bash
npx tsx scripts/seedReviewQueue.ts [--dry]   # hàng đợi Duyệt nhãn từ dự đoán thật của mô hình đang dùng (cần ML service chạy)
npx tsx scripts/seedAlerts.ts                # 6 cảnh báo mẫu cho Dashboard
npx tsx scripts/seedKnowledgePins.ts         # vài dòng Ghim/Cấm máy mẫu
```

`.env.example` liệt kê biến môi trường cần có. `DATABASE_URL` mặc định trỏ tới SQL Server cục bộ
(database `SmartLap`, login `smartlap_app`) — đã kiểm thử thật trên máy phát triển, không phải giả lập.
Tài khoản demo (admin/staff/khách): xem [`../docs/00_README.md`](../docs/00_README.md) mục "Chạy hệ thống".

## Đã kiểm thử thủ công (end-to-end với SQL Server + ML service thật)

- `POST /auth/login`, `GET /laptops` — hoạt động.
- `POST /recommendations` với `segment=null` → gọi ML `/infer-segment` → lọc cứng → ML `/recommend`
  → ghi `RecommendationSession` — hoạt động, trả về giải thích tiếng Việt.
- **Tắt ML service** → `POST /recommendations` vẫn trả `200` với `mode: "FALLBACK"` (xếp hạng theo
  `performanceIdx`/`valueIdx`) — **đạt tiêu chí nghiệm thu GĐ4 quan trọng nhất**.
- `GET /dashboard/kpis` sau khi chạy `seed:telemetry` → số liệu hợp lý (403 phiên, likeRate 72,8%).
- CRUD quản trị (Hãng máy/Benchmark CPU-GPU/Laptop/Quản lý giá) kiểm thử trên browser bằng
  `scripts/capture_crud_test.py`, ảnh bằng chứng ở `crud_test_screenshots/`.

## Việc còn thiếu / rút gọn so với đặc tả đầy đủ (docs/06)

Các phần sau được **rút gọn hoặc chưa làm** (đối chiếu lại với code ngày 21/10/2026):

- `models/train` chạy đồng bộ (chờ ML huấn luyện xong mới trả response, timeout 60 giây) thay vì chạy
  nền + `jobId` như đặc tả. Với 1.000 mẫu mất khoảng 30 giây (frontend chờ tối đa 70 giây) nên chấp nhận
  được cho demo, nhưng cần đổi sang hàng đợi nền nếu dữ liệu lớn hơn.
- `retrainCheck` (cron Chủ nhật huấn luyện challenger tự động) **chưa cài đặt**. `alertScan` **đã có**
  (`modules/jobs/alertScan.ts`: 6 luật, chạy mỗi giờ và lúc khởi động, hoặc thủ công qua
  `POST /dashboard/alerts/scan`; ngưỡng đọc từ `KnowledgeConfig` khóa `alert_thresholds`).
- Rate limit `/recommendations` (30 req/phút/IP) và header `X-Internal-Key` cho ML service **chưa
  được middleware thực sự kiểm tra** ở phía ML (mới gửi header từ backend, ML service chưa validate).
- Test tự động (`vitest`) mới có 3 test cho `labelExport.ts` (xuất CSV nhãn); `supertest` đã cài nhưng chưa
  dùng. Phần còn lại kiểm thử thủ công qua `curl`/trình duyệt. Nên bổ sung test cho `recommend.service.ts`
  (đặc biệt nhánh fallback) và tính chỉ số laptop trước khi coi là hoàn thiện.
- `/labels/review-queue`, `/labels/export`, `/users`, `/audit-logs` **đã có route** (hàng đợi duyệt nhãn,
  xuất CSV nhãn đã duyệt, quản lý tài khoản nội bộ, nhật ký hệ thống). `/models` có thêm `DELETE /:version`
  (xóa phiên bản dư) và huấn luyện không còn tự thay mô hình đang dùng.
- Giao diện Sửa/Xóa hãng máy và benchmark vẫn hiện với STAFF dù API chỉ cho `ADMIN` (STAFF bấm sẽ nhận 403);
  tương tự nút "Điều chỉnh hàng loạt" ở Quản lý giá (`POST /laptops/bulk-price` chỉ `ADMIN`).

Những phần trên nên làm tiếp trước khi bảo vệ nếu hội đồng hỏi sâu về vòng đời trí tuệ (docs/09).
