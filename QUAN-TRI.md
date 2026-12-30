# Quản trị danh mục

Trang README và giao diện index.html là bản chụp dữ liệu công khai ngày 30/12/2026. Không đưa dữ liệu riêng tư vào kho này. Khi sửa catalog.json, cần cập nhật cả bảng README và mảng data, groups cùng số tổng trong index.html.

## Trang web

Trong Settings → Pages, chọn Deploy from a branch, nhánh main, thư mục / (root), rồi chọn Save. Kiểm tra địa chỉ GitHub thông báo sau khi triển khai. Có thể tải riêng index.html để tra cứu ngoại tuyến.

## Mô tả trên trang từng bản fork

Tập lệnh cap_nhat.py chỉ sửa trường mô tả About của các bản fork công khai khớp kho cha trong catalog.json. Mỗi mô tả kèm đường dẫn tới kho cha. Tệp không sửa mã nguồn hoặc README của các bản fork.

Dùng Python 3 và GitHub CLI đã đăng nhập adminvsrm với quyền chỉnh sửa cài đặt của các kho liên quan. Chạy trong thư mục đã tải về.

```sh
python cap_nhat.py
```

Lệnh trên chỉ xem trước. Để áp dụng, chạy `python cap_nhat.py --apply`. Chương trình lưu mô tả cũ và mới vào thư mục cá nhân trước khi ghi. Nếu GitHub ngắt giữa chừng, kiểm tra thông báo rồi chạy lại để tiếp tục với các kho còn thiếu.
