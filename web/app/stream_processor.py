import cv2
import tempfile
import uuid
import os
from ultralytics import YOLO
from typing import Union, Dict, Iterator
from pathlib import Path

# Sử dụng dict để lưu đường dẫn tệp tạm thời
video_registry: Dict[str, str] = {}


def save_temp_video(file_bytes: bytes) -> str:
    """
    Lưu video đã upload vào tệp tạm thời và đăng ký với một UUID.
    
    Returns:
        str: UUID (uid) của video đã đăng ký.
    """
    uid = str(uuid.uuid4())
    # Sử dụng NamedTemporaryFile để tạo tệp an toàn
    temp_file = tempfile.NamedTemporaryFile(
        delete=False, suffix=".mp4", prefix=f"yolo_vid_{uid}_"
    )
    temp_file.write(file_bytes)
    temp_file.close()
    
    # Lưu đường dẫn tệp vào registry
    video_registry[uid] = temp_file.name
    print(f"✔️ Đã lưu video tạm thời với UID: {uid} tại {temp_file.name}")
    return uid


def get_video_path(uid: str) -> Union[Path, None]:
    """
    Trả về đối tượng Path của tệp video đã đăng ký bằng UUID.
    """
    path_str = video_registry.get(uid)
    if path_str and os.path.exists(path_str):
        return Path(path_str)
    return None


def cleanup_video(uid: str):
    """
    Xóa tệp tạm thời và xóa khỏi registry.
    """
    path_str = video_registry.pop(uid, None)
    if path_str:
        try:
            os.remove(path_str)
            print(f"🗑️ Đã xóa tệp video tạm thời: {path_str}")
        except OSError as e:
            print(f"❌ Lỗi khi xóa tệp {path_str}: {e}")


def generate_stream(video_path: Path, model: YOLO) -> Iterator[bytes]:
    """
    Generator tạo ra các khung hình đã chú thích từ video dưới dạng MJPEG stream.
    
    Args:
        video_path (Path): Đường dẫn tới tệp video.
        model (YOLO): Mô hình YOLO đã được load.
        
    Yields:
        bytes: Dữ liệu khung hình MJPEG.
    """
    uid = video_path.name.split('_')[1] # Trích xuất UID từ tên tệp (dựa vào prefix đã định nghĩa)
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        print(f"❌ KHÔNG THỂ MỞ VIDEO: {video_path}")
        return

    print(f"▶️ Bắt đầu streaming video cho UID: {uid}")
    
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break # Kết thúc video

            # Chạy dự đoán (Thêm verbose=False để giảm thiểu log ra console)
            results = model(frame, verbose=False)
            
            # Lấy khung hình đã chú thích (numpy array)
            # Dùng results[0].plot() để tự động vẽ bounding box
            annotated_frame = results[0].plot()

            # Mã hóa khung hình đã chú thích thành JPEG
            ret, buffer = cv2.imencode(".jpg", annotated_frame)
            if not ret:
                continue # Bỏ qua khung hình không mã hóa được

            # Trả về dữ liệu MJPEG stream
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
            )
    
    finally:
        # Đảm bảo giải phóng tài nguyên sau khi stream kết thúc (thành công hay thất bại)
        cap.release()
        cleanup_video(uid) # Xóa tệp tạm thời sau khi stream xong
        print(f"⏹️ Kết thúc streaming và đã xóa tệp tạm thời cho UID: {uid}")