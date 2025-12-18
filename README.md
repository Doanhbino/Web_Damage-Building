# 🏗️ Hệ Thống Phát Hiện Khuyết Tật Xây Dựng (YOLOv11 Nano - FastAPI)

Đây là một ứng dụng Web tích hợp trí tuệ nhân tạo (AI) toàn diện, được thiết kế để nhận diện và phân tích các lỗi/khuyết tật trên bề mặt công trình xây dựng từ hình ảnh và video thực tế.

## 🌟 Giới thiệu chung

Dự án được xây dựng trên nền tảng **FastAPI** mạnh mẽ và mô hình **YOLOv11n (Nano)** — phiên bản mới nhất và tối ưu nhất của dòng YOLO. Hệ thống cho phép người dùng tải lên dữ liệu hình ảnh hoặc video để tự động xác định các vị trí hỏng hóc, giúp tiết kiệm thời gian và giảm thiểu sai sót trong công tác kiểm định công trình.

## 🚀 Các tính năng chính

- **Phát hiện ảnh tĩnh:** Phân tích ảnh nhanh chóng, vẽ khung bao (Bounding Box) và dán nhãn loại khuyết tật trực tiếp lên ảnh.
- **Streaming Video thời gian thực:** Sử dụng kỹ thuật **MJPEG Streaming** để xử lý video theo từng khung hình, cho phép xem kết quả phát hiện ngay lập tức.
- **Giao diện Dark Mode tối ưu:** UI được thiết kế theo phong cách hiện đại, tập trung vào khu vực hiển thị kết quả AI.
- **Quản lý bộ nhớ:** Tự động lưu trữ video tạm thời và giải phóng tài nguyên sau khi stream kết thúc.

## 🏗️ Kiến trúc hệ thống

Hệ thống hoạt động theo mô hình Client-Server:

1.  **Client (Giao diện):** Gửi yêu cầu qua API bằng JavaScript (Fetch API).
2.  **Server (FastAPI):** Tiếp nhận file, điều phối dữ liệu qua các module xử lý.
3.  **AI Engine:** Mô hình YOLOv11n thực hiện tính toán vật thể.
4.  **Result:** Trả về luồng dữ liệu (Stream) hoặc ảnh nhị phân để hiển thị.

## 📂 Cấu trúc dự án

```text
WEB_TEST_YOLO/
├── web/
│   ├── app/                # Logic xử lý chính
│   │   ├── main.py         # File chạy chính (API endpoints)
│   │   ├── model_loader.py # Tải mô hình AI
│   │   ├── image_processor.py
│   │   └── stream_processor.py
│   ├── models/             # Chứa file trọng số (.pt)
│   ├── static/             # File tĩnh (CSS, JS)
│   └── templates/          # Giao diện HTML
├── requirements.txt        # Thư viện cần thiết
└── README.md

## 🛠️ Chi tiết các module xử lý

Dưới đây là vai trò của từng tệp tin trong hệ thống:

| Module | Chức năng chi tiết |
| :--- | :--- |
| **`main.py`** | Quản lý API Endpoints, định tuyến (Routing), cấu hình thư mục tĩnh (static) và giao diện (template). |
| **`model_loader.py`** | Đảm bảo mô hình YOLOv11n chỉ được tải lên RAM một lần duy nhất khi khởi động để tối ưu hiệu suất. |
| **`image_processor.py`** | Xử lý dữ liệu ảnh, sử dụng OpenCV để vẽ kết quả phát hiện và mã hóa lại ảnh trả về phía giao diện. |
| **`stream_processor.py`** | Xử lý luồng video, trích xuất khung hình và tạo generator cho tính năng `StreamingResponse`. |

## 🔄 Luồng hoạt động của hệ thống (Workflow)

Để hệ thống vận hành mượt mà, dữ liệu được luân chuyển giữa các module theo quy trình sau:

1.  **Khởi tạo (Startup):** Khi server bắt đầu chạy, `model_loader.py` sẽ được gọi để tải mô hình YOLOv11n vào RAM. Việc này giúp tránh việc phải tải lại mô hình mỗi khi có yêu cầu mới, giúp tăng tốc độ xử lý đáng kể.
2.  **Tiếp nhận yêu cầu (Request):** Người dùng gửi ảnh hoặc video qua giao diện Web. `main.py` tiếp nhận dữ liệu và phân loại dựa trên đuôi file.
3.  **Xử lý Ảnh tĩnh:** * `main.py` gửi dữ liệu byte của ảnh sang `image_processor.py`.
    * Tại đây, mô hình AI thực hiện dự đoán, OpenCV vẽ các khung bao (bounding box) và nhãn.
    * Ảnh đã xử lý được trả về dưới dạng luồng dữ liệu (Stream) để hiển thị ngay trên web.
4.  **Xử lý Video (Streaming):**
    * `main.py` gọi `stream_processor.py` để lưu video vào thư mục tạm.
    * Một trình phát trực tuyến (Generator) được thiết lập để đọc từng khung hình, chạy AI và đẩy trực tiếp lên trình duyệt qua giao diện MJPEG.


Hướng dẫn cài đặt

# 1. Tạo và kích hoạt môi trường ảo
python -m venv venv
.\venv\Scripts\activate

# 2. Cài đặt các thư viện
pip install -r requirements.txt

Hướng dẫn sử dụng

cd web
uvicorn app.main:app --reload

Sau đó truy cập địa chỉ: http://127.0.0.1:8000




```
