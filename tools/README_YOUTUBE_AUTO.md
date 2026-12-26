# Hướng Dẫn Thiết Lập Đăng Video Tự Động & Auto-Comment (YouTube Data API v3)

Hệ thống này cho phép bạn chạy **1 lệnh duy nhất** cho mọi tập của kênh **`NẾU LÀ BẠN`** để tự động:
1. Upload video `.mp4` + hẹn lịch công khai (`publish_at`).
2. Upload ảnh Thumbnail (`.jpg`).
3. Upload phụ đề mềm đa ngôn ngữ (`vi` + `en` `.srt`).
4. Tự động đăng bình luận (`pin_comment`) sau khi video lên sóng 2 phút.

> **Lưu ý về tính năng Ghim bình luận (Pin Comment):** YouTube Data API v3 chính thức của Google **không có API ghim bình luận**. Sau khi bình luận được tự động đăng lúc `19:02`, bạn chỉ cần nhắn Antigravity *"ghim bình luận Tập 1"* (hoặc bấm nút `⋮ → Ghim` trong YouTube Studio) là xong trong 3 giây.

---

## Bước 1: Tạo file `client_secret.json` miễn phí (làm 1 lần duy nhất, ~3 phút)

1. Vào [Google Cloud Console](https://console.cloud.google.com/) bằng tài khoản Google quản lý kênh YouTube của bạn.
2. Tạo project mới (ví dụ: `NeuLaBan-Studio`).
3. Vào **APIs & Services → Library**, tìm **`YouTube Data API v3`** và bấm **Enable**.
4. Vào **APIs & Services → OAuth consent screen**:
   - Chọn **External** → điền tên ứng dụng (`NeuLaBan Studio`) và email của bạn.
   - Ở mục **Test users**, thêm chính địa chỉ Gmail quản lý kênh YouTube của bạn.
5. Vào **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - Application type: **Desktop app**.
   - Bấm **Create**, sau đó bấm **Download JSON**.
6. Đổi tên file tải về thành **`client_secret.json`** và đặt vào:
   ```text
   C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio\tools\credentials\client_secret.json
   ```

---

## Bước 2: Chạy đăng & hẹn lịch Tập 1 (`19:00` ngày `25/12/2026`)

Mở PowerShell (hoặc nhắn Antigravity chạy giúp):

```powershell
$py = "C:\Users\AN\AppData\Local\Programs\Python\Python312\python.exe"
$meta = "C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio\episodes\ep01-quay-lai-cap-3\publish_meta.json"

# 1. Upload video + thumbnail + phụ đề VI/EN + hẹn lịch 19:00 ngày 25/12/2026
& $py "C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio\tools\youtube_publish.py" --meta $meta

# 2. Tạo lịch Windows tự động đăng bình luận lúc 19:02 (2 phút sau khi video công khai)
powershell -ExecutionPolicy Bypass -File "C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio\tools\register_comment_task.ps1" -MetaPath $meta
```

*(Lần đầu tiên chạy, trình duyệt sẽ mở trang Google để bạn bấm **Allow / Cho phép** 1 lần; token sẽ được lưu tại `tools/credentials/token.json` cho mọi tập về sau.)*
