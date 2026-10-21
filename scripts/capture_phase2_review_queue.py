"""Chụp màn Duyệt nhãn (hàng đợi "Cần xác minh") trên browser thật. Chỉ đọc, không đổi dữ liệu:
hàng đợi là dữ liệu thật đã seed nên script không tạo máy test, không đổi ngưỡng, không bấm Duyệt.
Ảnh: menu có huy hiệu, danh sách, bộ lọc, cửa sổ Chi tiết (các bước tính).
Chạy khi 3 dịch vụ đang chạy: python scripts/capture_phase2_review_queue.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:5180"
OUT = Path(__file__).resolve().parent.parent / "crud_test_screenshots"
OUT.mkdir(exist_ok=True)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 1000})
        page.goto(f"{BASE}/admin/login")
        page.get_by_role("button", name="Đăng nhập").click()
        page.wait_for_url(lambda url: "/admin/login" not in url and "/admin" in url, timeout=10000)
        page.wait_for_timeout(800)
        page.screenshot(path=OUT / "phase2_01_menu_co_huy_hieu.png")

        page.goto(f"{BASE}/admin/review-queue")
        page.get_by_role("button", name="Chi tiết").first.wait_for(timeout=15000)
        page.wait_for_timeout(800)
        page.screenshot(path=OUT / "phase2_02_hang_doi_can_xac_minh.png")

        # Bộ lọc từ khóa + sắp xếp
        page.get_by_placeholder("Tìm theo tên, mã SKU hoặc hãng").fill("Acer")
        page.wait_for_timeout(600)
        page.screenshot(path=OUT / "phase2_03_bo_loc_tim_kiem.png")
        page.get_by_placeholder("Tìm theo tên, mã SKU hoặc hãng").fill("")
        page.wait_for_timeout(400)

        # Cửa sổ Chi tiết (tính lại bằng mô hình đang dùng)
        page.get_by_role("button", name="Chi tiết").first.click()
        page.locator(".ant-modal").wait_for(timeout=20000)
        page.wait_for_timeout(1500)
        page.screenshot(path=OUT / "phase2_04_chi_tiet_buoc_tinh.png")
        page.locator(".ant-modal-body").evaluate("e => e.scrollTo(0, e.scrollHeight)")
        page.wait_for_timeout(500)
        page.screenshot(path=OUT / "phase2_05_chi_tiet_dem_phieu_nguong.png")

        browser.close()
    print(f"Da luu anh phase2_* vao {OUT}")


if __name__ == "__main__":
    main()
