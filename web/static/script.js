document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const fileInput = document.getElementById("file-input");
    const uploadArea = document.getElementById("upload-area");
    const detectBtn = document.getElementById("detect-btn");
    const resetBtn = document.getElementById("reset-btn");
    // const modelSelect = document.getElementById("model-select"); // Đã bị loại bỏ
    const preview = document.getElementById("preview"); // Dùng cho ảnh tĩnh VÀ video stream (MJPEG)
    const videoPreview = document.getElementById("video-preview"); // Dùng cho xem trước video gốc
    const statusDiv = document.getElementById("status");

    let currentFileUrl = ""; // URL tạm thời cho xem trước

    // ========= Upload Area Interactions =========
    uploadArea.addEventListener("click", () => fileInput.click());

    uploadArea.addEventListener("dragover", (e) => {
        e.preventDefault();
        uploadArea.classList.add("active");
    });

    uploadArea.addEventListener("dragleave", () => {
        uploadArea.classList.remove("active");
    });

    uploadArea.addEventListener("drop", (e) => {
        e.preventDefault();
        uploadArea.classList.remove("active");

        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileChange();
        }
    });

    fileInput.addEventListener("change", handleFileChange);

    function handleFileChange() {
        const file = fileInput.files[0];
        document.getElementById("file-info").textContent = `${
            file.name
        } (${(file.size / 1024).toFixed(2)} KB)`;

        if (!file) return;

        const isVideo = file.type.includes("video");

        // Dọn dẹp hiển thị trước đó
        resetPreviewElements();
        
        // Tạo URL xem trước mới và lưu lại để cleanup
        currentFileUrl = URL.createObjectURL(file);

        if (isVideo) {
            videoPreview.src = currentFileUrl;
            videoPreview.style.display = "block";
            videoPreview.load();
        } else {
            preview.src = currentFileUrl;
            preview.style.display = "block";
        }
    }

    function resetPreviewElements() {
        if (currentFileUrl) URL.revokeObjectURL(currentFileUrl);

        // Đảm bảo không còn hình ảnh stream cũ
        preview.src = "";
        preview.style.display = "none";
        
        // Đảm bảo không còn video preview cũ
        videoPreview.pause();
        videoPreview.src = "";
        videoPreview.style.display = "none";
    }

    // ========= Detect Button Logic =========
    detectBtn.addEventListener("click", async () => {
        if (!fileInput.files.length) {
            return showStatus("Vui lòng chọn một tệp trước", "error");
        }

        // Ẩn khu vực upload khi xử lý
        uploadArea.style.display = "none";
        statusDiv.style.display = "none"; // Ẩn status cũ

        const file = fileInput.files[0];
        const isVideo = file.type.includes("video");
        // Gửi model=n mặc định vì chỉ có Nano được load
        const model = "n"; 

        detectBtn.innerHTML =
            '<i class="fas fa-spinner fa-spin"></i> Đang xử lý...';
        detectBtn.disabled = true;
        showStatus("Đang xử lý, vui lòng chờ...", "loading");

        try {
            const formData = new FormData();
            formData.append("file", file);

            // Gửi yêu cầu đến API
            const response = await fetch(`/detect/?model=${model}`, {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                // Đọc lỗi chi tiết từ server
                const errorText = await response.text();
                throw new Error(errorText || `HTTP Error! Status: ${response.status}`);
            }

            if (isVideo) {
                // Xử lý kết quả VIDEO (trả về JSON có stream_url)
                const data = await response.json();
                if (!data.stream_url) throw new Error("URL stream không tìm thấy trong phản hồi.");

                // Ẩn thẻ <video> và dùng thẻ <img> để hiển thị MJPEG stream
                videoPreview.pause();
                videoPreview.style.display = "none";
                
                // Gán URL stream MJPEG cho thẻ <img> (preview)
                preview.src = data.stream_url; 
                preview.style.display = "block";

                showStatus("Bắt đầu streaming (MJPEG)!", "success");
            } else {
                // Xử lý kết quả ẢNH (trả về BLOB/JPEG)
                const blob = await response.blob();
                
                // Giải phóng URL xem trước cũ và tạo URL mới cho ảnh đã detected
                URL.revokeObjectURL(currentFileUrl); 
                const detectedURL = URL.createObjectURL(blob);
                currentFileUrl = detectedURL; // Lưu URL mới để dọn dẹp

                preview.src = detectedURL;
                preview.style.display = "block";
                
                showStatus("Phát hiện hoàn tất!", "success");
            }
        } catch (error) {
            console.error("Lỗi phát hiện:", error);
            const message = error.message.includes("HTTP Error") ? "Lỗi Server hoặc tệp không hợp lệ." : error.message;
            showStatus(message, "error");
        } finally {
            detectBtn.innerHTML = '<i class="fas fa-search"></i> Phát hiện đối tượng';
            detectBtn.disabled = false;
        }
    });

    // ========= Reset Button Logic =========
    resetBtn.addEventListener("click", () => {
        fileInput.value = "";
        resetPreviewElements(); // Dùng hàm reset để dọn dẹp URL
        statusDiv.style.display = "none";
        uploadArea.style.display = "block"; // Hiển thị khu vực upload lại
        document.getElementById("file-info").textContent = "";
    });

    // ========= Status Display Helper =========
    function showStatus(message, type) {
        statusDiv.textContent = message;
        // Đảm bảo chỉ có class 'status' và class 'type'
        statusDiv.className = `status ${type}`; 
        statusDiv.style.display = "block";
    }

    // ========= Cleanup on Unload =========
    window.addEventListener("beforeunload", () => {
        // Giải phóng URL tạm thời khi đóng tab/trang
        if (currentFileUrl) URL.revokeObjectURL(currentFileUrl);
    });
});