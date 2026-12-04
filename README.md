# AI Speaking Placement Test (Cambridge Standard)

Ứng dụng kiểm tra kỹ năng Nói đầu vào bằng AI dành cho trung tâm Anh ngữ, chạy trực tiếp trên **Streamlit Community Cloud** và sử dụng **Gemini API** để chấm điểm theo chuẩn Cambridge (`Pre-Starters`, `Starters`, `Movers`, `KET`, `PET`, `FCE`).

## Cấu trúc thư mục
```text
ai-speaking-placement-test/
├── app.py                         # Giao diện chính (Streamlit)
├── gemini_service.py              # Module chấm điểm Speaking bằng Gemini API
├── requirements.txt               # Thư viện Python
├── .streamlit/secrets.toml.example
└── data/
    ├── questions.json             # Bộ đề 3 nhóm tuổi (4-8, 9-15, 16-30)
    ├── images/teacher.jpg         # Ảnh giáo viên AI 3D
    └── videos/                    # (Tùy chọn) Đặt các file k1.mp4, t1.mp4... vào đây
```

## Cách triển khai lên GitHub & Streamlit Cloud
1. Giải nén tệp zip này và đẩy toàn bộ thư mục lên một repository trên **GitHub**.
2. Truy cập [share.streamlit.io](https://share.streamlit.io/) -> chọn **Create app** -> chọn repository vừa tạo -> Main file path là `app.py`.
3. Vào mục **Settings -> Secrets** trên Streamlit Cloud và dán dòng sau:
   ```toml
   GEMINI_API_KEY = "AIzaSy..."
   ```
4. Bấm **Deploy** để chạy thử ngay.

## Nâng cấp Video Giáo viên AI chuyển động
Khi bạn tạo xong video khẩu hình (`.mp4`) từ HeyGen hoặc D-ID, chỉ cần chép vào thư mục `data/videos/` theo đúng tên trong `data/questions.json` (ví dụ `k1.mp4`, `k2.mp4`, `t1.mp4`...) rồi đẩy lên GitHub. Ứng dụng sẽ tự động phát video thay cho ảnh tĩnh.
