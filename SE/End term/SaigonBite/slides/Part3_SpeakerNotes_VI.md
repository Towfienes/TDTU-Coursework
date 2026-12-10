# Kịch bản Demo & Thuyết trình Part 3 — TeamG4 (SaigonBite)

**Thời lượng:** 10–12 phút (yêu cầu của thầy: 10–15 phút, đúng 7:00 sáng 30/11/2026).  
**Nguyên tắc:** Mỗi thành viên **tự chạy Use Case của mình** trên app đang mở (`http://localhost:5080`), **cùng show 2 báo cáo R1 & R2 live**, và chuẩn bị trả lời ít nhất **1 câu hỏi cá nhân** về use case của mình.

---

## Phân công chạy Live Demo
1. **Ngô Lâm Tiến (`524H0195`)** — Slide 1, 3, 6, 9, 10 | **Chạy Live:** UC-D (Đặt & quản lý đơn), UC-C (Voucher), Pricing BR1–BR12, Payment Strategy BR13–BR14.
2. **Nguyễn Công Thành (`524H0191`)** — Slide 4, 7 | **Chạy Live:** UC-A (Quản lý Brand & Menu), UC-E (Tài khoản), Soft delete, **R1 Revenue Report**.
3. **Nguyễn Trọng Phú (`524H0179`)** — Slide 5, 7, 8 | **Chạy Live:** UC-B (Quản lý Hub & Capacity), UC-F (Giao hàng & xác nhận COD), **R2 Hub Utilization Report**, Change Request Impact Note.

---

## Kịch bản từng phần

### 1. Mở đầu & Kiến trúc (Tiến — 1.5 phút | Slide 1–3)
- Chào thầy, giới thiệu TeamG4 và phân công Use Case.
- Nêu nhanh Stack Tier 4: ASP.NET Core MVC (.NET 8) + EF Core Code-First + Bootstrap 5 + Chart.js + Strategy Payment + 133 Unit tests.
- Nhấn mạnh 3 điểm giữ nguyên từ Part 2: 3-tier separation, `PricingEngine` thuần không dính DB, `OrderStateMachine` chặn ở business layer.

### 2. Demo UC-A & Report R1 (Thành `524H0191` — 3 phút | Slide 4 & 7)
- Đăng nhập Admin → vào `/brands`: tạo/sửa 1 món ăn, bật/tắt trạng thái còn hàng, thực hiện **soft delete** 1 món đã từng có trong đơn cũ.
- Mở lại 1 đơn hàng cũ có món đó → chứng minh tên món và đơn giá lúc mua (`OrderLine` snapshot) vẫn giữ nguyên, không bị mất dữ liệu.
- Vào `/reports/revenue` (R1) và `/admin` dashboard: lọc theo khoảng ngày → chỉ bảng số liệu và biểu đồ Chart.js khớp tổng doanh thu (loại trừ đơn `Cancelled` và `Failed`).

### 3. Demo UC-B, UC-F & Report R2 (Phú `524H0179` — 3 phút | Slide 5, 7, 8)
- Vào `/hubs`: chỉ cách tính tải thực tế `HubLoad = (Confirmed + Preparing) / MaxCapacity` (không tính `Placed`).
- Chỉ Hub có tải `< 30%` (được giảm 10% Quiet Kitchen BR7) và Hub `>= 90%` (bị từ chối nhận đơn mới theo BR8).
- Vào `/deliveries` (UC-F): gán shipper cho đơn `Ready` → chuyển `OutForDelivery` → xác nhận thu tiền mặt COD (BR14) → `Delivered`.
- Vào `/reports/utilisation` (R2): show số đơn mỗi hub, thời gian trung bình `Confirmed -> Ready`, tải hiện tại và số đơn Quiet Kitchen.
- Nhắc Change Request (Slide 8): thêm phương thức thanh toán mới chỉ thêm 1 class + 1 dòng DI, **0 sửa class cũ**.

### 4. Demo UC-D, Pricing & Payments (Tiến `524H0195` — 3 phút | Slide 6)
- Đăng nhập **Local Customer** → chọn món từ 1 Hub (`/brands?hubId=...`) → vào giỏ hàng → áp Voucher (BR9) → Checkout.
- Chỉ bảng tính **9 bước BR10** (Subtotal → Delivery BR3 → Rush BR4 → Rain BR5 → Free waiver BR6 → Quiet Kitchen BR7 → Voucher BR9 → Làm tròn 1 lần cuối bước 9 BR11).
- Show phương thức thanh toán Local (`MoMo`, `VNPay`, `COD <= 1,000,000`) và so sánh với tài khoản **Tourist** (`ApplePay`, `PayPal`, `COD`).
- Demo sửa đơn khi ở trạng thái `Placed` và huỷ đơn (`Placed`/`Confirmed`) có ghi nhận `OrderStatusHistory`.

### 5. QA & Kết thúc (TeamG4 — 1.5 phút | Slide 9–10)
- Show kết quả `dotnet test`: **133/133 Pass**, **83 EP/BVA (>= 20)**, **6 illegal state transitions (>= 5)**, **0.0006 ms** NFR1, **57/57 Playwright E2E**.
- Sẵn sàng trả lời câu hỏi cá nhân cho từng Use Case.

---

## Câu hỏi Q&A gợi ý cho từng người
- **Tiến (UC-D):** Vì sao chỉ làm tròn 1 lần ở bước 9 (BR11) mà không làm tròn phí ship trước? *(Trả lời: tránh sai số cộng dồn, ví dụ 64,499.91 → 64,000 thay vì 65,000).*
- **Thành (UC-A & R1):** Làm sao đảm bảo xoá món không làm hỏng báo cáo doanh thu R1? *(Trả lời: Soft-delete bằng `IsDeleted` query filter + lưu snapshot tên và đơn giá tại `OrderLine`).*
- **Phú (UC-B & R2):** Vì sao `Placed` không tính vào Hub Load? *(Trả lời: Tránh tình trạng đơn chưa xác nhận/chưa thanh toán chiếm chỗ làm kẹt ngưỡng 90% của bếp).*
