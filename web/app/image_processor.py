import numpy as np
import cv2
from ultralytics import YOLO
from typing import Optional

def process_image(file_bytes: bytes, model: YOLO, conf_threshold: float = 0.25) -> Optional[bytes]:
    """
    Run YOLO on an image and return the annotated result as JPEG bytes.

    Args:
        file_bytes: Raw image data (bytes from UploadFile).
        model: YOLO model object.
        conf_threshold: Ngưỡng tin cậy tối thiểu cho dự đoán.

    Returns:
        JPEG-encoded annotated image as bytes, hoặc None nếu quá trình thất bại.
    """
    try:
        # 1. Bytes -> Numpy Array
        img_arr = np.frombuffer(file_bytes, np.uint8)
        
        # 2. Numpy Array -> OpenCV Image
        image = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

        # Kiểm tra xem ảnh có được decode thành công không
        if image is None:
            print("LỖI: Không thể giải mã (decode) dữ liệu ảnh.")
            return None

        # 3. Run Detection (YOLO Model)
        # Bổ sung ngưỡng tin cậy tối thiểu (conf=0.25)
        # verbose=False để giảm thiểu log ra console
        results = model(image, conf=conf_threshold, verbose=False)

        # 4. Draw Boxes on Image
        # .plot() trả về ảnh đã được vẽ bounding box (dạng numpy array)
        annotated = results[0].plot()

        # 5. Convert back to JPEG bytes
        # Nén ảnh đã chú thích thành định dạng JPEG
        success, encoded = cv2.imencode(".jpg", annotated)
        
        if not success:
            print("LỖI: Không thể mã hóa (encode) ảnh kết quả thành JPEG.")
            return None
            
        # 6. Return Bytes
        return encoded.tobytes()

    except Exception as e:
        print(f"LỖI XỬ LÝ ẢNH: {e}")
        return None

# --- Quy Trình ---
# Bytes Image -> Numpy Array -> OpenCV Image -> YOLO Model (với Conf) -> Annotated Image -> JPEG Bytes -> Return Bytes