## 1. Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

Có. Fanout Exchange gửi một bản sao thông báo đến từng Queue riêng, nên cả ba chương trình đều nhận được.

![Đăng ký](./img/11.png)
![Email](./img/12.png)
![Học phí](./img/13.png)
![Thời khóa biểu](./img/14.png)

## 2. Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

Mỗi thông báo chỉ được giao cho một Consumer trong nhóm. RabbitMQ phân phối message giữa các Consumer cùng đọc một Queue, không gửi bản sao cho cả ba.

![Đăng ký](./img/21.png)
![Email](./img/22.png)
![Học phí](./img/23.png)
![Thời khóa biểu](./img/24.png)

## 3. Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

Có, nếu Queue đã được tạo và cấu hình Durable, đồng thời message được gửi ở chế độ Persistent. Khi Học phí chạy lại, chương trình nhận các message còn trong Queue.

![Queue lưu thông báo](./img/31.png)
![Học phí nhận lại thông báo](./img/32.png)

## 4. Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

Không. Chỉ cần tạo Queue mới cho chương trình Thống kê và bind Queue đó vào Fanout Exchange hiện tại.

![Chương trình thống kê](./img/41.png)
![Kết quả thống kê](./img/42.png)
![Bindings](./img/43.png)
![Queue thống kê](./img/44.png)
![Kết quả bổ sung](./img/45.png)

## 5. Một thông báo bị gửi 2 lần: Học phí có bị cộng 2 lần không? Sửa thế nào?

Không, chương trình kiểm tra `notification_id` đã xử lý hay chưa. Nếu mã đã tồn tại trong `processed_ids` thì bỏ qua, không tính học phí lần nữa.

![Gửi lại thông báo](./img/51.png)
![Kiểm tra thông báo trùng](./img/52.png)
