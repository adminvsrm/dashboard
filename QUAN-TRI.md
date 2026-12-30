# Quản trị danh mục

GitHub Actions chạy theo lịch 6 giờ một lần (phút 23, giờ UTC 00, 06, 12, 18), có thể trễ theo tải của GitHub. Chạy thủ công qua [Actions → Refresh public catalog](https://github.com/adminvsrm/dashboard/actions/workflows/sync.yml) → Run workflow. Cần cho phép Actions và cho phép bot ghi vào main. Nếu không có thay đổi sẽ không tạo commit.

Chạy `python3 sync.py` để dựng lại HTML, README và CSV ngoại tuyến. Dùng `python3 sync.py --refresh` để lấy danh sách công khai. Tệp catalog.json lưu mô tả tiếng Việt (description), Anh (en), Trung giản thể (zh). Với kho mới, hệ thống dùng mô tả gốc hoặc nhãn chờ biên tập. Thêm bản dịch bằng cách cập nhật các trường trên. Đặt group để sửa nhóm chính và tags (mảng gồm OSINT, Red Team, PoC/Pentest) để thay thế lựa chọn tự động. Khi kho đổi tên lần đầu trước khi có ID, cần kiểm tra lại mô tả. Kho chuyển riêng tư hoặc bị xóa sẽ rời danh mục sau khi cập nhật thành công. Bản tải ngoại tuyến giữ dữ liệu tại thời điểm tải.

## Trang web

Trong Settings → Pages, chọn Deploy from a branch, nhánh main, thư mục / (root), rồi chọn Save. Kiểm tra địa chỉ GitHub thông báo sau khi triển khai. Có thể tải riêng index.html để tra cứu ngoại tuyến.

## Mô tả trên trang từng bản fork

Tập lệnh cap_nhat.py chỉ sửa trường mô tả About của các bản fork công khai khớp kho cha trong catalog.json. Mỗi mô tả kèm đường dẫn tới kho cha. Tệp không sửa mã nguồn hoặc README của các bản fork.

Dùng Python 3 và GitHub CLI đã đăng nhập adminvsrm với quyền chỉnh sửa cài đặt của các kho liên quan. Chạy trong thư mục đã tải về.

```sh
python cap_nhat.py
```

Lệnh trên chỉ xem trước. Để áp dụng, chạy `python cap_nhat.py --apply`. Chương trình lưu mô tả cũ và mới vào thư mục cá nhân trước khi ghi. Nếu GitHub ngắt giữa chừng, kiểm tra thông báo rồi chạy lại để tiếp tục với các kho còn thiếu.

