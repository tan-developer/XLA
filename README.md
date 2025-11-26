# 📸 PHẦN MỀM CHUYỂN ẢNH THÀNH TRANH VẼ

## 📋 Giới thiệu
Đây là phần mềm xử lý ảnh chuyển đổi ảnh thành tranh vẽ sử dụng các kỹ thuật:
- **Phát hiện biên (Edge Detection)**: Canny, Adaptive Threshold
- **Chuyển đổi mức xám (Grayscale Conversion)**
- **Kỹ thuật làm mịn (Smoothing)**: Gaussian Blur, Bilateral Filter
- **Edge-Preserving Filter**: Giữ nguyên các cạnh quan trọng

## 🎯 Chức năng chính
1. ✅ Tải/lưu ảnh (hỗ trợ nhiều định dạng: JPG, PNG, BMP, TIFF)
2. ✅ Xem kết quả trực quan với giao diện GUI thân thiện
3. ✅ 5 phương pháp xử lý khác nhau:
   - Sketch Cơ bản (Canny Edge Detection)
   - Sketch Nâng cao (Bilateral Filter)
   - Sketch Màu (Giữ màu gốc)
   - Hiệu ứng Bút chì (Pencil Sketch)
   - Edge Preserving Filter

## 🛠️ Cài đặt

### Bước 1: Cài đặt Python
Đảm bảo bạn đã cài Python 3.7 trở lên. Kiểm tra bằng lệnh:
```bash
python --version
```

### Bước 2: Cài đặt thư viện
Mở Terminal/Command Prompt và chạy:
```bash
pip install opencv-python numpy pillow
```

Hoặc sử dụng file requirements.txt:
```bash
pip install -r requirements.txt
```

### Bước 3: Cấu trúc thư mục
```
image_to_sketch/
│
├── main.py                 # File chính chạy chương trình
├── image_processor.py      # Module xử lý ảnh
├── README.md              # File hướng dẫn này
└── requirements.txt       # Danh sách thư viện cần thiết
```

## 🚀 Cách chạy chương trình

### Trên VSCode:
1. Mở thư mục dự án trong VSCode
2. Mở file `main.py`
3. Nhấn `F5` hoặc click nút Run ở góc trên bên phải
4. Hoặc mở Terminal trong VSCode và chạy:
```bash
python main.py
```

### Trên Terminal/CMD:
```bash
cd image_to_sketch
python main.py
```

## 📖 Hướng dẫn sử dụng

### 1. Tải ảnh
- Click nút **"📂 Tải ảnh"**
- Chọn ảnh muốn xử lý (y tế, tự nhiên, công nghiệp...)
- Ảnh gốc sẽ hiển thị ở phần "Ảnh gốc"

### 2. Chọn phương pháp xử lý
Click vào một trong các nút:
- **🖊️ Sketch Cơ bản**: Sử dụng Canny Edge Detection, phù hợp với ảnh có đường nét rõ ràng
- **✨ Sketch Nâng cao**: Sử dụng Bilateral Filter, giữ được chi tiết tốt hơn
- **🎨 Sketch Màu**: Giữ màu sắc gốc của ảnh, tạo tranh vẽ màu
- **✏️ Bút chì**: Tạo hiệu ứng vẽ bút chì tự nhiên nhất
- **🔍 Edge Preserving**: Bảo toàn các cạnh quan trọng trong ảnh

### 3. Xem kết quả
Kết quả sẽ hiển thị ngay ở phần "Kết quả"

### 4. Lưu ảnh
- Click nút **"💾 Lưu kết quả"**
- Chọn vị trí và định dạng file (JPG, PNG, BMP)
- Nhấn Save

## 🔬 Giải thích kỹ thuật

### 1. Sketch Cơ bản (Canny Edge)
```python
Bước 1: Chuyển ảnh sang grayscale
Bước 2: Làm mịn bằng Gaussian Blur
Bước 3: Phát hiện biên bằng Canny Edge Detection
Bước 4: Đảo ngược màu (nền trắng, nét đen)
```

**Ưu điểm**: Nhanh, đơn giản, nét vẽ rõ ràng  
**Nhược điểm**: Có thể mất chi tiết

### 2. Sketch Nâng cao (Bilateral Filter)
```python
Bước 1: Chuyển sang grayscale
Bước 2: Làm mịn bằng Bilateral Filter (giữ được cạnh)
Bước 3: Tạo ảnh đảo ngược và làm mờ
Bước 4: Chia ảnh xám với ảnh đảo để tạo sketch
```

**Ưu điểm**: Giữ chi tiết tốt, hiệu ứng tự nhiên  
**Nhược điểm**: Xử lý chậm hơn

### 3. Sketch Màu
```python
Bước 1: Làm mịn màu bằng Bilateral Filter
Bước 2: Phát hiện biên với Adaptive Threshold
Bước 3: Kết hợp màu đã làm mịn với biên
```

**Ưu điểm**: Giữ được màu sắc gốc  
**Nhược điểm**: Phù hợp với ảnh có màu sắc rõ nét

### 4. Bút chì (Pencil Sketch)
Sử dụng thuật toán `pencilSketch()` của OpenCV - tạo hiệu ứng vẽ bút chì cực kỳ tự nhiên.

### 5. Edge Preserving Filter
Kết hợp Edge Preserving Filter với Canny để bảo toàn các cạnh quan trọng.

## 📊 Test với các loại ảnh

### Ảnh y tế (X-ray, CT scan, MRI)
- **Khuyến nghị**: Sketch Cơ bản hoặc Edge Preserving
- **Lý do**: Cần độ tương phản cao, làm nổi bật các chi tiết y khoa

### Ảnh tự nhiên (phong cảnh, chân dung)
- **Khuyến nghị**: Sketch Nâng cao hoặc Bút chì
- **Lý do**: Giữ được chi tiết mềm mại, tự nhiên

### Ảnh công nghiệp (máy móc, kiến trúc)
- **Khuyến nghị**: Sketch Cơ bản hoặc Edge Preserving
- **Lý do**: Làm nổi bật đường nét, cấu trúc rõ ràng

## 🎨 Tùy chỉnh nâng cao

### Điều chỉnh tham số trong `image_processor.py`

#### Cho Sketch Cơ bản:
```python
# Trong file main.py, sửa hàm apply_basic_sketch()
result = self.processor.convert_to_sketch_basic(
    blur_ksize=21,          # Tăng để làm mịn hơn (phải là số lẻ)
    edge_threshold1=50,     # Ngưỡng thấp Canny
    edge_threshold2=150     # Ngưỡng cao Canny
)
```

#### Cho Bilateral Filter:
```python
# Trong file main.py, sửa hàm apply_advanced_sketch()
result = self.processor.convert_to_sketch_advanced(
    bilateral_d=9,          # Kích thước neighborhood
    sigma_color=75,         # Filter màu sắc
    sigma_space=75          # Filter không gian
)
```

## 🐛 Xử lý lỗi thường gặp

### Lỗi: "No module named 'cv2'"
**Giải pháp**:
```bash
pip install opencv-python
```

### Lỗi: "No module named 'PIL'"
**Giải pháp**:
```bash
pip install pillow
```

### Lỗi: "TclError" hoặc không hiển thị GUI
**Giải pháp**: Đảm bảo đã cài đặt Tkinter:
- Windows/Mac: Tkinter có sẵn với Python
- Linux:
```bash
sudo apt-get install python3-tk
```

### Ảnh hiển thị bị lỗi hoặc không load được
**Giải pháp**:
- Kiểm tra đường dẫn file không có ký tự đặc biệt
- Đảm bảo file ảnh không bị lỗi
- Thử với ảnh khác

## 📝 Báo cáo bài tập lớn

### Nội dung cần trình bày:

#### 1. Giới thiệu
- Mục đích: Chuyển ảnh thành tranh vẽ
- Ứng dụng: Y tế, nghệ thuật, công nghiệp

#### 2. Lý thuyết
- **Chuyển đổi mức xám**: Giảm độ phức tạp từ 3 kênh màu xuống 1 kênh
- **Làm mịn**: 
  - Gaussian Blur: Giảm nhiễu
  - Bilateral Filter: Làm mịn nhưng giữ cạnh
- **Phát hiện biên**:
  - Canny: Phát hiện biên đa hướng
  - Adaptive Threshold: Ngưỡng thích ứng

#### 3. Cài đặt
- Ngôn ngữ: Python 3.x
- Thư viện: OpenCV, NumPy, Tkinter, Pillow
- Kiến trúc: MVC (Model-View-Controller)

#### 4. Kết quả
- Screenshot giao diện
- So sánh các phương pháp
- Đánh giá ưu/nhược điểm

#### 5. Kết luận
- Đã đạt được các yêu cầu đề bài
- Khả năng mở rộng

## 🎓 Điểm nghiệm thu

### ✅ Các tiêu chí đã đạt:
1. ✅ Cho phép tải/lưu ảnh nhiều định dạng
2. ✅ Xem kết quả trực quan với GUI đẹp
3. ✅ Áp dụng phát hiện biên (Canny, Adaptive Threshold)
4. ✅ Chuyển đổi mức xám
5. ✅ Kỹ thuật làm mịn (Gaussian Blur)
6. ✅ Sử dụng Bilateral Filter
7. ✅ Sử dụng Edge-Preserving Filter
8. ✅ Hỗ trợ ảnh y tế, tự nhiên, công nghiệp

## 📚 Tài liệu tham khảo
- OpenCV Documentation: https://docs.opencv.org/
- Image Processing (Chương 5)
- Canny Edge Detection Paper
- Bilateral Filter Theory

## 👨‍💻 Tác giả
Sinh viên: [Tên của bạn]  
Lớp: [Lớp của bạn]  
Môn: Xử lý ảnh

## 📧 Liên hệ
Nếu có thắc mắc, liên hệ qua email: [email của bạn]

---
**Chúc bạn hoàn thành tốt bài tập lớn! 🎉**