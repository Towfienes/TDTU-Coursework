# Speaker notes: Presentation 2, Design Review

Ghi chú tiếng Việt cho người nói; câu nói trên sân khấu viết bằng tiếng Anh. Tổng thời lượng kế hoạch 9 phút, chừa 1 phút đệm (yêu cầu của thầy: 7 đến 10 phút).

Phân công: Tiến 524H0195 (slide 1, 2, 4, 6, 8, 12), Thành 524H0191 (slide 3, 5, 7), Phú 524H0179 (slide 9, 10, 11). Mỗi người trả lời câu hỏi về use case của mình: D Tiến, A Thành, B Phú.

Nguyên tắc: không đọc slide. Mỗi slide chỉ nói 2 đến 3 ý. Nếu hết giờ, bỏ slide 5 và phần Security, Audit ở slide 8; không bỏ slide 4, 6 và phần demo.

Figma: https://www.figma.com/design/Bj7alLGP1ERLUqii2f7pUW/Untitled?node-id=11-615
Figma Present: mở file, chọn trang 04 Prototype, chọn flow Local order journey (frame hubs 1440), bấm Present. Chủ file phải thử Share, Anyone with the link, Can view trong cửa sổ ẩn danh trước khi nộp. Slide 10 là bản dự phòng offline nếu Figma không mở được.

## Slide 1: Title (0:00 to 0:20, Tiến)

**Nói:** "Good morning. This is the design that turns our requirements into a working structure. I am Tiến; with me are Thành and Phú. We will walk through the structure, the behaviour, the architecture and the Figma prototype, and each of us will answer for our own use case."

**Tiếng Việt:** Chào, giới thiệu 3 người, nêu 4 phần sẽ trình bày. Không đọc tên trường và không đọc mã số.

## Slide 2: Outline (0:20 to 0:40, Tiến)

**Nói:** "Four parts. Thành takes the structure, I take the behaviour and the architecture, and Phú closes with the Figma prototype and a live demo. The use case owners are on the slide."

**Tiếng Việt:** Slide định hướng, nói đúng 20 giây rồi chuyển ngay sang Thành.

## Slide 3: Overall use case model (0:40 to 1:30, Thành)

**Nói:** "One abstract Customer and two concrete types. This is a design decision, not a drawing. The two types register differently, may use different payment methods, and write addresses differently. A local customer gives a mobile number; a tourist gives a passport, a nationality and an email. The schema follows the diagram: one Users table with a discriminator and one profile table per type. Two customer tables would force a union in the revenue report."

**Tiếng Việt:** Chỉ vào hình khi nói "abstract Customer". Câu chốt: hai bảng khách hàng sẽ buộc báo cáo phải union. Nói rõ chủ sở hữu 6 use case.

## Slide 4: Order lifecycle (1:30 to 2:30, Tiến)

**Nói:** "Eight states and eight permitted transitions. Each arrow names the actor who may take it. Delivered, Cancelled and Failed are terminal. The important claim is where this is enforced: the service layer refuses an illegal transition and returns 409 or 422; hiding a button is not enough. A refused attempt writes no history row. For a cash order, the shipper must confirm the cash collected before the order can become Delivered."

**Tiếng Việt:** Đây là slide ăn điểm. Đi theo mũi tên từ trái sang phải, đừng đọc cả 8 chuyển tiếp thành tiếng. Nhấn: máy trạng thái là nơi phán quyết, không phải giao diện.

## Slide 5: CRC cards (2:30 to 3:15, Thành)

**Nói:** "We wrote the CRC cards before the class diagram: responsibilities and collaborators, no attributes. Four are shown; the report has thirteen responsibility groups. PricingEngine calculates and returns the reasons a calculation is forbidden. It has no input or output and no state. OrderStateMachine answers one question: may this actor move this order from here to there. That discipline decided the classes before any table was drawn."

**Tiếng Việt:** Nhấn: không thẻ CRC nào nhắc đến cơ sở dữ liệu. Nếu bị hỏi CRC để làm gì: buộc nhóm quyết định trách nhiệm trước khi tranh luận về cột và kiểu dữ liệu.

## Slide 6: Payments as a Strategy (3:15 to 4:15, Tiến)

**Nói:** "BR13 is not a validation rule; it is a family of behaviours with a rule about who may see each one. A switch inside OrderService would put five gateway calls and the actor rules in one method, and every new method would edit it. The Strategy isolates the varying part. OrderService asks the resolver; the resolver holds five implementations; OrderService never names a gateway. The actor rule lives in IsAvailableFor, next to the method it constrains. So the Week 5 change request costs one class and one registration line."

**Tiếng Việt:** Chỉ lần lượt 3 hộp trên rồi 5 hộp dưới. Câu chốt phải thuộc: one class plus one registration line, zero edits to existing payment classes. Bảng bên dưới là quy tắc BR13 theo loại khách.

## Slide 7: Database design (4:15 to 5:00, Thành)

**Nói:** "Two points about the schema. The final total is whole VND, but discounts and the raw total stay decimal until one half-up rounding; truncating in the middle can turn a correct 64,000 into 65,000. And nothing an order references is hard-deleted. The order line stores the item name and the unit price it was sold at, so a menu item removed next month does not change last month's delivered order or the revenue report. One Users table with a discriminator serves both customer types."

**Tiếng Việt:** "Money is not a float" dễ bị hỏi lại: chuẩn bị giải thích làm tròn 1.000 đồng. Nhấn: history never deleted.

## Slide 8: Architecture and quality (5:00 to 5:50, Tiến)

**Nói:** "Three tiers, and the dependency arrow points one way. The pricing rules live in the business tier. PricingEngine and the state machine depend on no framework, no database and no browser, so rule tests do not need any of them; Part 3 will report the actual results. Every quality attribute is tied to a mechanism. The one to remember is maintainability: adding a payment method touches one class and one registration line, and we will count modified files to prove it."

**Tiếng Việt:** Không đọc cả bảng. Nói NFR về khả năng bảo trì rồi "the rest are on the slide". Nếu hết giờ, bỏ phần Security và Audit.

## Slide 9: UI/UX design in four stages (5:50 to 6:30, Phú)

**Nói:** "The prototype went through four stages in Figma: sketch, wireframe, visual and an interactive prototype. These are three of the viewports we checked: 390 pixels for mobile, 768 for tablet and 1440 for desktop. Tables collapse into cards below 768, there is one column and no horizontal scrolling at 390, and status and money are always shown in words and numbers, not colour alone."

**Tiếng Việt:** Phú nói chậm, chỉ tay vào từng ảnh. Chuẩn bị mở sẵn Figma ở trang 04 Prototype trước khi sang slide 10.

## Slide 10: Figma demo: customer order journey (6:30 to 7:45, Phú)

**Nói:** "Now the prototype itself. I open Present on the Local order journey. A local customer picks a hub, adds dishes, and sees the cart. At checkout every price component of BR10 is shown separately, in the order the rule defines, ending in one rounded total. I apply the voucher and the total changes with it. Payment offers only the methods this customer type may use, and the order is then tracked through its states. The payment is simulated; no money is charged."

**Tiếng Việt:** DEMO TRỰC TIẾP trên Figma Present (khoảng 75 giây). Nếu Figma không mở được, đứng nguyên slide này và đi theo 6 ảnh như bản dự phòng offline. Không nói đã kiểm tra bấm Present công khai nếu chưa thử.

## Slide 11: Figma demo: Admin reports (7:45 to 8:30, Phú)

**Nói:** "The same prototype also covers the Admin reports. R1 shows revenue by category and by payment method, and both views reach the same total. R2 shows each hub's load against the ninety percent refusal threshold, with the preparation time. Both reports are visible to the Admin only. The data in the prototype is illustrative; the live figures come from the server in Part 3."

**Tiếng Việt:** Chỉ vào hai tổng bằng nhau ở R1 và thanh 91 phần trăm màu đỏ ở R2. Nói rõ dữ liệu trong Figma là minh hoạ, không phải kết quả server.

## Slide 12: Close (8:30 to 9:00, Tiến)

**Nói:** "We expect the Week 5 change request to be a new payment method: one class, one registration line, and no existing payment class opened. The impact note will list the exact files. Thank you. Questions on any use case; its owner will answer."

**Tiếng Việt:** Kết thúc dứt khoát, không xin lỗi, không nói "còn thiếu". Chuyển sang Q&A: Tiến trả lời D, Thành trả lời A, Phú trả lời B.

## Câu hỏi dự phòng

- Vì sao không đưa xác nhận tiền mặt vào state machine? Máy chỉ mô hình trạng thái đơn; tiền là dữ kiện của đơn, chặn một chuyển tiếp.
- Vì sao một bảng Users thay vì hai? Báo cáo và tìm kiếm của admin trải cả hai loại; hai bảng buộc phải union.
- Hub capacity bằng 0 thì sao? Chặn lúc tạo bằng check constraint; chia cho 0 là trường hợp spec không định nghĩa.
- Thêm một quy tắc giá thì sửa ở đâu? Một bước trong PricingEngine và cặp biên của nó; không đụng controller, view, entity hay migration.
- Vì sao lưu tên món trên OrderLine? Để đơn đã giao vẫn tái hiện được sau khi thực đơn đổi; cùng lý do với price snapshot.
- Requirement nào khó test nhất? BR17, vì cần một chuỗi thao tác (đặt, đổi dữ kiện, sửa) chứ không phải một lời gọi.
- Không nói "em nghĩ là" hay "chắc là" về một con số trong báo cáo: mở đúng bảng hoặc nói đó là giả định A-x, không phải quy tắc của đề.
