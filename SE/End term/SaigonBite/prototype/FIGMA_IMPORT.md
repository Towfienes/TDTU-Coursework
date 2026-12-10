# Hoàn thiện Figma — SaigonBite, Part 2

File của nhóm: https://www.figma.com/design/Bj7alLGP1ERLUqii2f7pUW/Untitled?node-id=0-1

Ảnh nhóm gửi ngày 06/11 cho thấy Anyone → View đã được chọn, nhưng canvas còn trống. Máy kiểm tra bị CloudFront chặn HTTP 403; chưa thể xác minh truy cập ẩn danh. File chưa hoàn thiện chỉ vì có link.

## 1. Nhập bộ màn hình đã chuẩn bị

1. Đổi tên file thành **SaigonBite — TeamG4 — Part 2**.
2. Tạo bốn page: **01 Sketch**, **02 Wireframe**, **03 Visual**, **04 Prototype**.
3. Mở thư mục `figma-import/` trong gói ZIP. Kéo các SVG trong thư mục tương ứng vào từng page.
4. Có 13 màn hình mỗi giai đoạn: chín màn hình desktop 1440 px, Menu/Checkout/Tracking mobile 390 px và một Payment Tourist desktop.
5. Nếu Figma nhập SVG thành group: chọn mỗi group → **Frame selection** để biến thành frame. Đặt tên giống tên file. Sắp xếp màn hình theo hàng, đừng chồng lên nhau.
6. So với PNG gốc trong `screens/`. SVG có thể khác emoji/font; sửa ký tự lỗi và kiểm tra menu/giá/trạng thái. Bộ này được xuất từ layout HTML, không phải bằng chứng đã import thành công.

Sketch là các khối thô; Wireframe giữ nội dung dạng xám; Visual và Prototype dùng màu/nội dung thật. Những trang này là tài sản thiết kế đã chuẩn bị, không phải lịch sử họp hoặc review đã thực hiện. Visual/Prototype có SVG shapes và text; chưa có Auto Layout hay component system native. Tạo ít nhất component thanh điều hướng, nút chính, item card và price row để thể hiện tái sử dụng, giữ cùng token.

## 2. Nối prototype trong Figma

Chỉ nối ở page **04 Prototype**. Chọn tab Prototype ở thanh phải. Tạo hotspot trên nút thực tế rồi kéo connector đến frame đích; chọn **On click → Navigate to**, animation Instant. Không nối toàn màn hình thay cho nút.

| Frame nguồn | Vùng bấm | Frame đích |
|---|---|---|
| 01-hubs | View menu / brand card | 02-menu |
| 02-menu | + Add / Cart | 03-cart |
| 03-cart | Continue / Checkout | 04-checkout |
| 04-checkout | Continue to payment | 05-payment |
| 05-payment | Pay | 06-track |
| 05-payment | Foreign tourist | 10-payment-tourist |
| 10-payment-tourist | Local customer | 05-payment |
| 10-payment-tourist | Pay | 06-track |
| Sidebar của mọi frame | Revenue | 07-revenue |
| Sidebar của mọi frame | Hub utilization | 08-utilization |
| Sidebar của mọi frame | Admin dashboard | 09-dashboard |
| Sidebar của mọi frame | Hubs / Menu / Cart | 01 / 02 / 03 tương ứng |

Tạo thêm các biến thể tracking bằng duplicate frame: Placed → Confirmed → Preparing → Ready → OutForDelivery → Delivered; thêm Cancelled/Failed. Kitchen chỉ chuyển ba bước đầu tại hub của mình; Admin gán shipper khi Ready; Shipper được gán mới đi giao; COD cần nút xác nhận tiền mặt trước Delivered. Thêm ít nhất một trạng thái lỗi BR8 và COD vượt hạn mức; HTML `index.html` là mẫu hành vi để đối chiếu. Đây là các bước native Figma còn cần làm, SVG tĩnh không tự tạo state machine.

Đặt **Flow starting point** ở 01-hubs. Kiểm tra nút Play, Back/navigation và cả hai loại khách. Kiểm tra riêng ba màn hình mobile, không nối desktop sang mobile ngẫu nhiên.

## 3. Chia việc kiểm tra đúng người

- Tiến: checkout/breakdown, Local/Tourist payments, pending/failure, sửa và hủy đơn.
- Thành: brands/menu, component tái sử dụng, R1 Revenue.
- Phú: hub/capacity, tracking/assignment/COD, R2 Utilization.

R1 cần date range; dashboard cần hub-selection và chart/table nhất quán. Trong Figma có thể dùng các frame filter-state để minh hoạ tương tác; không ghi đó là dữ liệu server thật.

## 4. Kiểm tra trước nộp

- Share → Anyone → View; Save nếu đang có thay đổi.
- Mở link bằng cửa sổ ẩn danh, không đăng nhập. Kiểm tra thấy đủ bốn page và Play mở được flow.
- Giữ nguyên link file đã ghi trong report; bổ sung link Present/flow vào report/slides nếu có.
- Gửi lại ảnh toàn canvas và flow đang chạy để kiểm tra sau import. Chỉ đổi trạng thái incomplete khi đã có nội dung và kiểm tra được.
- Report phải nộp bản chung Part 1–2, không dùng lại PDF Part 2 A4/TNR cũ.

## Dựng lại tài sản khi HTML thay đổi

```sh
node prototype/build-figma-assets.mjs
node prototype/verify-part2.mjs
```

Đây là kiểm tra HTML và bộ SVG; không chứng nhận file Figma hay ứng dụng ASP.NET đã đạt kiểm thử.
