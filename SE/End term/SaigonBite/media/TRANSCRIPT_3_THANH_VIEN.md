# TRANSCRIPT CHÍNH THỨC VIDEO DEMO — TEAMG4 SAIGONBITE (TIẾNG VIỆT · GIỌNG THẬT)

Tài liệu này khớp chính xác từng phân cảnh trong video **[SaigonBite_Demo.mp4](SaigonBite_Demo.mp4)** (`2m 41s` · `160.80s` · `1440×900 H.264 + 48 kHz AAC` · `-16.3 LUFS` · `9 cảnh` trên giao diện Tiếng Việt trực tiếp).

- **Người thuyết minh chính:** **Ngô Lâm Tiến (`524H0195`)** — Trưởng nhóm TeamG4 (đại diện trình bày trọn vẹn phần demo tiếng Việt cho cả 3 thành viên Tiến · Thành · Phú).
- **Xử lý âm thanh:** Giọng thu thật từ iPhone Voice Memos được khử tạp âm quán cà phê bằng **RNNoise (`pyrnnoise`)** + lọc high-pass 90 Hz / vocal EQ, cắt bỏ các nhịp lặp/vấp bằng cosine crossfade, và chuẩn hóa âm lượng `-16 LUFS` theo chuẩn phát sóng trong [prepare-voice-vi.py](prepare-voice-vi.py).
- **Quy trình tái tạo video:**
  1. `uv run --with pyrnnoise python media/prepare-voice-vi.py` (xuất 9 file WAV 48 kHz sạch vào `media/raw/audio/`)
  2. `USE_SQLITE=1 dotnet run --project src/SaigonBite.Web --urls http://localhost:5080`
  3. `node media/record-demo.mjs` (quay live UI chuyển sang Tiếng Việt + phụ đề tiếng Việt)
  4. `python media/mux-demo.py` (ghép hình + 9 nhịp giọng nói khớp timeline thành `media/SaigonBite_Demo.mp4`)

---

## Timeline 9 Phân Cảnh & Phân Công Sở Hữu Use Case

| Cảnh | Thời gian | Màn hình / Use Case | Thành viên phụ trách kỹ thuật | Nội dung thuyết minh tiếng Việt (giọng thật Ngô Lâm Tiến) |
|---|---|---|---|---|
| **01** | `0:00–0:25` | `/` **Trang chủ & Chuyển đổi EN → VI** | **Ngô Lâm Tiến** (`524H0195`) | "Em xin chào thầy Phạm Thái Kỳ Trung. Em là Ngô Lâm Tiến, đại diện TeamG4 gồm em, Thành và Phú, sẽ trình bày demo sản phẩm SaigonBite — nền tảng đặt đồ ăn bếp tập trung cho Thành phố Hồ Chí Minh, xây dựng trên ASP.NET Core MVC .NET 8, EF Core và Bootstrap 5, hỗ trợ song ngữ Anh–Việt cho cả khách nội địa và khách du lịch." *(Chuyển nút `EN → VI` trực tiếp trên màn hình ở ~0:20)* |
| **02** | `0:25–0:45` | `/hubs` (**UC-B: Hubs & Công suất**) | **Nguyễn Trọng Phú** (`524H0179`) | "Tại màn hình Hubs, mức tải bếp được tính trực tiếp từ tổng đơn Confirmed và Preparing chia cho công suất tối đa. Hub tải dưới 30% sẽ tự động áp dụng giảm giá Quiet Kitchen theo BR7 (10%); còn từ 90% trở lên thì hệ thống từ chối nhận đơn mới theo BR8." |
| **03** | `0:45–0:52` | `/brands/1` & `/hubs` (**UC-A: Admin CRUD**) | **Nguyễn Công Thành** (`524H0191`) | "Admin sẽ có toàn quyền CRUD thương hiệu, thực đơn, hub và xóa mềm (bảo toàn snapshot lịch sử hóa đơn theo FR-A4)." |
| **04** | `0:52–1:15` | `/brands?hubId=1` → `/orders/cart` → `/orders/checkout` (**UC-D Khách nội địa & ZaloPay CR**) | **Ngô Lâm Tiến** (`524H0195`) | "Tiếp theo, khách nội địa Lan Nguyễn đăng nhập bằng số điện thoại, chọn bếp thành Hub và thêm món vào giỏ. Trang Checkout sẽ tính giá 9 bước trong PricingEngine, thuần túy và chỉ làm tròn 1 lần cuối theo BR11. Theo Change Request tuần 5 và BR13, khách nội địa có đủ MoMo, VNPay, ZaloPay và tiền mặt COD." |
| **05** | `1:15–1:34` | `/orders/{id}` → `/orders/{id}/edit` (**BR7 Snapshot & BR17**) | **Ngô Lâm Tiến** (`524H0195`) | "Khi đặt đơn, hệ thống lưu lại snapshot thời điểm đặt, tải bếp và mưa lớn theo BR7. BR17: trong lúc đơn còn ở trạng thái Placed, khách vẫn có thể chỉnh số lượng món và tính lại tổng tiền dựa đúng trên snapshot đã lưu." |
| **06** | `1:34–1:52` | `/deliveries` (**UC-F: Bếp → Admin → Shipper**) | **Nguyễn Trọng Phú** (`524H0179`) | "Nhân viên bếp xác nhận đơn qua các bước Confirmed, Preparing và Ready; mọi chuyển trạng thái hợp lệ đều ghi vào bảng lịch sử kiểm toán. Sau đó Admin điều phối Shipper nhận đơn, chuyển sang Đang giao, xác nhận đã thu tiền mặt COD theo BR14 và hoàn tất giao thành công." |
| **07** | `1:52–2:04` | `/orders/checkout` (**Luồng Khách du lịch & BR13**) | **Ngô Lâm Tiến** (`524H0195`) | "Với luồng khách du lịch, Emmanuel Wilson đăng nhập bằng hộ chiếu và email. Tại trang Checkout, khách nhập tên khách sạn và số phòng; quy tắc BR13 lập tức lọc phương thức thanh toán, chỉ còn Apple Pay, PayPal và COD." |
| **08** | `2:04–2:21` | `/reports/revenue`, `/reports/utilisation` & `/admin` (**R1, R2, Chart.js & BR5**) | **Thành** (`524H0191`) & **Phú** (`524H0179`) | "Trong trang quản trị Admin, nhóm kiểm chứng đủ 2 báo cáo: R1 doanh thu theo danh mục món và phương thức thanh toán, loại trừ đơn hủy và thất bại; cùng báo cáo R2 hiệu suất Hub kết hợp biểu đồ Chart.js trực quan và nút bật/tắt phụ phí mưa lớn BR5 cộng thêm 10.000 đồng." |
| **09** | `2:21–2:41` | `/vouchers` & `/admin` (**UC-C Vouchers & Tổng kết QA**) | **Ngô Lâm Tiến** (`524H0195`) | "Cuối cùng là toàn bộ 142 automated tests của hệ thống gồm 134 unit tests và 8 integration tests, cùng với 11 kịch bản Playwright E2E pass 100% không lỗi, xác minh trọn vẹn 18 Business Rules và 53 yêu cầu RTM. Cảm ơn thầy đã theo dõi." |

> **Ghi chú vấn đáp trực tiếp (Live Defense 3 thành viên):** Trong buổi chấm vấn đáp trực tiếp trên lớp, 3 thành viên tự demo màn hình và trả lời Q&A theo đúng phần phụ trách kỹ thuật (`Ngô Lâm Tiến 524H0195`: UC-D, UC-C, PricingEngine, Strategy/ZaloPay/VNPay & QA; `Nguyễn Công Thành 524H0191`: UC-A, UC-E, EF Core/Soft-Delete & R1; `Nguyễn Trọng Phú 524H0179`: UC-B, UC-F, State Machine, R2 & Impact Note).
