from ultralytics import YOLO
from typing import Dict, Union

# Tiền tố cho đường dẫn file mô hình YOLO (điều chỉnh theo cấu trúc thư mục của bạn)
# Nếu file load_models() nằm trong web/app/ và models/ nằm trong web/, thì đường dẫn là:
YOLO_MODEL_PREFIX = "../models/yolov11n_defect_best" 

# Chỉ định rõ ràng đường dẫn cho mô hình Nano
MODEL_PATH = f"{YOLO_MODEL_PREFIX}.pt"


def load_models() -> Dict[str, YOLO]:
    """
    Load duy nhất mô hình YOLO Nano (n) từ đĩa.

    Returns:
        dict[str, YOLO]: Dictionary chứa mô hình Nano, key là "n".
    """
    models = {}
    try:
        # Tải mô hình Nano
        nano_model = YOLO(MODEL_PATH)
        models["n"] = nano_model
        print(f"✔️ Đã tải mô hình YOLO Nano từ {MODEL_PATH}")
    except Exception as e:
        print(f"❌ LỖI: Không thể tải mô hình Nano từ {MODEL_PATH}. Lỗi: {e}")
        # Nếu không tải được, vẫn trả về dictionary rỗng (hoặc raise Exception nếu bạn muốn API dừng lại)
        
    return models

# Lưu ý: 
# - Bạn cần đảm bảo file model đã train (ví dụ: yolov11n_defect_best.pt) nằm trong thư mục 'web/models/'.
# - Đường dẫn trong YOLO_MODEL_PREFIX phải chính xác so với vị trí của file load_models.py.