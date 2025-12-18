from fastapi import FastAPI, UploadFile, File, Query, HTTPException, Request, Depends
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path 
import os

import io
from typing import Dict

# Import các module tùy chỉnh
from .model_loader import load_models
from .image_processor import process_image
from .stream_processor import generate_stream, save_temp_video, get_video_path

# Load tất cả các mô hình YOLO một lần khi khởi động
MODELS: Dict[str, object] = load_models() 

# Tạo FastAPI app
app = FastAPI(
    title="YOLO Defect Detection API (Nano)",
    description="Phát hiện khuyết tật trong ảnh và video bằng YOLO Nano.",
    version="1.0.0",
)

# --- Cấu hình Đường dẫn TĨNH và TEMPLATE ---
# Lấy đường dẫn thư mục hiện tại của file main.py
BASE_DIR = Path(__file__).resolve().parent.parent

# Đường dẫn tới thư mục static và templates
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

# Tạo thư mục static nếu chưa tồn tại
STATIC_DIR.mkdir(parents=True, exist_ok=True)

# Mount static files
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
else:
    print(f"⚠️ Cảnh báo: Thư mục static không tồn tại tại {STATIC_DIR}")

# Mount templates
if TEMPLATES_DIR.exists():
    templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
else:
    print(f"⚠️ Cảnh báo: Thư mục templates không tồn tại tại {TEMPLATES_DIR}")
    templates = None


# --- Hàm Dependency để lấy Model (Chỉ Nano) ---
def get_model(model_type: str = Query("n", enum=["n"])):
    """Lấy mô hình YOLO Nano."""
    # Kiểm tra model 'n'
    model = MODELS.get('n') 
    if model is None:
        raise HTTPException(
            status_code=500, 
            detail="Mô hình YOLO Nano (n) chưa được tải hoặc không khả dụng. Vui lòng kiểm tra model_loader.py và đường dẫn file .pt."
        )
    return model


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Render trang upload chính (index.html).
    """
    if templates is None:
        raise HTTPException(
            status_code=500,
            detail="Templates directory not found. Please check your project structure."
        )
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/detect/")
async def detect(
    file: UploadFile = File(...), 
    model: object = Depends(get_model) 
):
    """
    Phát hiện đối tượng trong ảnh hoặc video đã upload.
    """
    file_bytes = await file.read()
    filename = file.filename.lower() if file.filename else ""

    if not file_bytes:
        raise HTTPException(status_code=400, detail="Tệp nội dung trống.")

    if filename.endswith((".jpg", ".jpeg", ".png")):
        # Xử lý Ảnh
        try:
            result_bytes = process_image(file_bytes, model)
            if result_bytes is None:
                raise HTTPException(
                    status_code=500, 
                    detail="Lỗi xử lý ảnh: Kết quả không thể mã hóa thành JPEG."
                )
                
        except Exception as e:
            # Ghi log lỗi chi tiết
            print(f"❌ Lỗi xử lý ảnh: {e}")
            raise HTTPException(
                status_code=400, 
                detail=f"Tệp ảnh không hợp lệ hoặc lỗi trong quá trình xử lý: {str(e)}"
            )
            
        return StreamingResponse(io.BytesIO(result_bytes), media_type="image/jpeg")

    elif filename.endswith((".mp4", ".avi", ".mov")):
        # Xử lý Video (Lưu và trả về URL stream)
        try:
            uid = save_temp_video(file_bytes)
        except Exception as e:
            print(f"❌ Lỗi lưu video: {e}")
            raise HTTPException(
                status_code=500, 
                detail=f"Lỗi khi lưu tệp video tạm thời: {str(e)}"
            )
            
        # model_type luôn là 'n'
        model_type = 'n' 

        return JSONResponse(
            content={"stream_url": f"/video_stream/{uid}?model_type={model_type}"}
        )

    raise HTTPException(
        status_code=400,
        detail="Định dạng tệp không được hỗ trợ. Vui lòng tải lên ảnh (.jpg, .png) hoặc video (.mp4, .avi, .mov).",
    )


@app.get("/video_stream/{uid}")
async def video_stream(uid: str, model: object = Depends(get_model)):
    """
    Stream video frame đã chú thích dưới dạng MJPEG.
    """
    path = get_video_path(uid) 

    if not path or not path.exists():
        raise HTTPException(
            status_code=404, 
            detail="Video không tìm thấy hoặc đã bị xóa."
        )

    return StreamingResponse(
        generate_stream(path, model),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@app.get("/health")
async def health_check():
    """
    Endpoint kiểm tra trạng thái server.
    """
    return {
        "status": "healthy",
        "models_loaded": list(MODELS.keys()),
        "static_dir": str(STATIC_DIR),
        "templates_dir": str(TEMPLATES_DIR)
    }