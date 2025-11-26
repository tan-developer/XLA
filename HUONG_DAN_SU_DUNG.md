# 📸 HƯỚNG DẪN SỬ DỤNG PHẦN MỀM CHUYỂN ẢNH THÀNH TRANH VẼ

## 📋 Tổng quan

Phần mềm **Chuyển ảnh thành tranh vẽ** là ứng dụng xử lý ảnh sử dụng các kỹ thuật tiên tiến để chuyển đổi ảnh thông thường thành các tác phẩm nghệ thuật giống như tranh vẽ tay. Ứng dụng được phát triển bằng Python với giao diện đồ họa Tkinter và sử dụng thư viện OpenCV cho xử lý ảnh.

### 🎯 Mục tiêu của phần mềm
- Chuyển đổi ảnh (ảnh y tế, tự nhiên, công nghiệp) thành tranh vẽ
- Áp dụng kỹ thuật phát hiện biên + chuyển đổi mức xám + làm mịn
- Hỗ trợ nhiều phương pháp xử lý khác nhau
- Cho phép điều chỉnh tham số thời gian thực
- Hiển thị histogram và so sánh trực quan

---

## 🚀 Cài đặt và Chạy Ứng dụng

### Yêu cầu hệ thống
- Python 3.7+
- Các thư viện cần thiết:
  ```
  opencv-python
  numpy
  pillow
  tkinter (thường có sẵn với Python)
  ```

### Cài đặt thư viện
```bash
pip install opencv-python numpy pillow
```

### Chạy ứng dụng
```bash
cd image_to_sketch/
python main.py
```

---

## 🎮 Giao diện và Cách sử dụng

### 1. Khởi động ứng dụng
- Mở terminal/command prompt
- Chạy lệnh `python main.py`
- Giao diện chính sẽ xuất hiện với kích thước 1400x800 pixels

### 2. Tải ảnh
- Nhấn nút **"📂 Tải ảnh"** ở phía bên trái
- Chọn file ảnh từ máy tính (định dạng hỗ trợ: JPG, JPEG, PNG, BMP, TIFF)
- Ảnh sẽ hiển thị ở khung **"📷 Ảnh gốc"**
- Thanh trạng thái sẽ hiển thị đường dẫn file đã tải

### 3. Chọn phương pháp xử lý
Ứng dụng cung cấp **7 phương pháp** chuyển đổi khác nhau:

#### 🖊️ **Sketch Cơ bản (Canny Edge)**
- Phương pháp đơn giản nhất
- Sử dụng phát hiện biên Canny
- Tạo hiệu ứng nét vẽ đen trên nền trắng
- **Tham số liên quan**: Blur Kernel, Edge Threshold 1/2

#### ✨ **Sketch Nâng cao (Bilateral Filter)**
- Phương pháp cải tiến với Bilateral Filter
- Giữ được chi tiết tốt hơn, hiệu ứng tự nhiên hơn
- **Tham số liên quan**: Bilateral Diameter, Sigma Color, Sigma Space

#### 🎨 **Sketch Màu**
- Giữ màu sắc gốc của ảnh
- Kết hợp làm mịn màu với phát hiện biên
- **Không có tham số điều chỉnh** (sử dụng giá trị mặc định)

#### ✏️ **Bút chì**
- Sử dụng hàm `pencilSketch` có sẵn của OpenCV
- Tạo hiệu ứng vẽ bút chì rất chân thực
- **Không có tham số điều chỉnh** (sử dụng giá trị mặc định)

#### 🔍 **Edge Preserving**
- Sử dụng Edge Preserving Filter
- Giữ được cấu trúc cạnh của ảnh
- **Không có tham số điều chỉnh** (sử dụng giá trị mặc định)

#### 🌟 **Non-local Means**
- Áp dụng thuật toán Non-local Means Denoising
- Làm mịn nhiễu hiệu quả, giữ chi tiết
- **Tham số liên quan**: Filter Strength, Window Size

#### 🎯 **Guided Filter**
- Sử dụng Guided Filter để làm mịn
- Kết hợp Bilateral và Mean filter
- **Tham số liên quan**: Radius, Epsilon

### 4. Điều chỉnh tham số
Ứng dụng cung cấp các thanh trượt để tinh chỉnh kết quả:

#### 🎚️ **Canny Edge Parameters**
- **Blur Kernel**: Kích thước kernel Gaussian blur (3-25, số lẻ)
  - Giá trị nhỏ: Giữ nhiều chi tiết, ít làm mịn
  - Giá trị lớn: Làm mịn mạnh, giảm nhiễu nhưng mất chi tiết
- **Edge Threshold 1**: Ngưỡng thấp cho Canny (0-255)
  - Giá trị nhỏ: Phát hiện nhiều biên hơn (có thể nhiễu)
  - Giá trị lớn: Phát hiện ít biên hơn (mất chi tiết)
- **Edge Threshold 2**: Ngưỡng cao cho Canny (0-255)
  - Luôn lớn hơn Threshold 1
  - Xác định biên mạnh

#### 🎚️ **Bilateral Filter Parameters**
- **Diameter**: Đường kính vùng lân cận (5-15)
  - Giá trị nhỏ: Làm mịn ít, giữ chi tiết
  - Giá trị lớn: Làm mịn mạnh
- **Sigma Color**: Độ nhạy với màu sắc (10-150)
  - Giá trị nhỏ: Giữ độ tương phản màu
  - Giá trị lớn: Làm mịn màu mạnh
- **Sigma Space**: Độ nhạy với không gian (10-150)
  - Giá trị nhỏ: Chỉ làm mịn vùng gần
  - Giá trị lớn: Làm mịn vùng rộng

#### 🎚️ **Non-local Means Parameters**
- **Filter Strength**: Độ mạnh của lọc (1-30)
  - Giá trị nhỏ: Làm mịn ít
  - Giá trị lớn: Làm mịn mạnh, giảm nhiễu tốt
- **Window Size**: Kích thước cửa sổ (3-21, số lẻ)
  - Giá trị nhỏ: Xử lý nhanh, ít làm mịn
  - Giá trị lớn: Xử lý chậm, làm mịn tốt

#### 🎚️ **Guided Filter Parameters**
- **Radius**: Bán kính cửa sổ lọc (1-20)
  - Giá trị nhỏ: Giữ chi tiết, ít làm mịn
  - Giá trị lớn: Làm mịn mạnh
- **Epsilon**: Tham số regularization (10-300)
  - Giá trị nhỏ: Giữ cấu trúc cạnh
  - Giá trị lớn: Làm mịn mạnh hơn

### 5. Xem kết quả
- Kết quả xử lý hiển thị ở khung **"🎨 Kết quả"**
- Ảnh được tự động resize để vừa với khung hiển thị
- Thanh trạng thái hiển thị tiến trình xử lý

### 6. So sánh với ảnh gốc
- Sử dụng thanh trượt **"🔄 So sánh với ảnh gốc"**
- Kéo thanh từ 0-100% để hòa trộn giữa ảnh gốc và kết quả
- 0%: Chỉ hiển thị ảnh gốc
- 100%: Chỉ hiển thị kết quả xử lý
- 50%: Hòa trộn đều

### 7. Xem Histogram
- Khung **"📊 Histogram"** hiển thị biểu đồ phân bố mức xám
- Trục ngang: Mức xám (0-255)
- Trục dọc: Tần suất xuất hiện
- Histogram cập nhật tự động khi hiển thị ảnh mới
- Giúp đánh giá chất lượng ảnh và hiệu ứng xử lý

### 8. Lưu kết quả
- Nhấn nút **"💾 Lưu kết quả"**
- Chọn vị trí và tên file lưu
- Định dạng hỗ trợ: JPG, PNG, BMP
- Nếu không chọn, tự động lưu vào thư mục `results/` với tên có timestamp

---

## 🔧 Giải thích tại sao một số chức năng hiện, một số không

### Các chức năng luôn hiển thị:
1. **Nút tải ảnh**: Cần thiết cho mọi thao tác
2. **Tất cả 7 phương pháp xử lý**: Cho phép người dùng chọn phương pháp phù hợp
3. **Tất cả thanh trượt tham số**: Mặc dù mỗi phương pháp chỉ sử dụng một số tham số nhất định, nhưng hiển thị tất cả để:
   - Cho phép tinh chỉnh chéo giữa các phương pháp
   - Người dùng có thể thử nghiệm kết hợp tham số
   - Giao diện thống nhất, không thay đổi layout
4. **Thanh so sánh**: Cần thiết để đánh giá hiệu ứng
5. **Histogram**: Công cụ phân tích quan trọng
6. **Nút lưu**: Cần thiết để xuất kết quả

### Các chức năng có điều kiện:
- **Kết quả xử lý**: Chỉ hiển thị sau khi áp dụng phương pháp
- **Ảnh gốc**: Chỉ hiển thị sau khi tải ảnh
- **Histogram**: Cập nhật khi có ảnh hiển thị

### Lý do hiển thị tất cả thanh tham số:
1. **Tính linh hoạt**: Người dùng có thể tinh chỉnh tham số trước khi áp dụng phương pháp
2. **Tương tác thời gian thực**: Thay đổi tham số tự động áp dụng lại phương pháp hiện tại
3. **Đơn giản hóa giao diện**: Không cần ẩn/hiện các control, tránh gây nhầm lẫn
4. **Giáo dục**: Giúp người dùng hiểu mối quan hệ giữa tham số và kết quả

---

## 📚 Lý thuyết nền tảng

### Phát hiện biên Canny
- Thuật toán 5 bước: Làm mịn → Gradient → Non-maximum suppression → Double threshold → Edge tracking
- Phát hiện biên chính xác, ít nhiễu

### Bilateral Filter
- Lọc Gaussian theo không gian + lọc Gaussian theo màu sắc
- Giữ được cạnh sắc nét trong khi làm mịn vùng đồng nhất

### Non-local Means
- Tìm các patch tương tự trong ảnh để làm mịn
- Hiệu quả cao trong việc giảm nhiễu Gaussian

### Guided Filter
- Sử dụng ảnh gốc làm "hướng dẫn" để lọc
- Giữ cấu trúc cạnh tốt, làm mịn hiệu quả

### Histogram
- Biểu diễn phân bố tần suất mức xám
- Giúp đánh giá độ tương phản, độ sáng của ảnh
- Trong sketch: Histogram thường có 2 đỉnh (nền và nét vẽ)

---

## 🐛 Xử lý sự cố

### Lỗi thường gặp:
1. **"Không thể tải ảnh"**: Kiểm tra định dạng file và đường dẫn
2. **"Chưa tải ảnh"**: Phải tải ảnh trước khi xử lý
3. **"Chưa có ảnh đã xử lý"**: Phải áp dụng phương pháp trước khi lưu
4. **Ứng dụng chạy chậm**: Giảm kích thước ảnh hoặc tăng tham số làm mịn

### Mẹo tối ưu:
- Sử dụng ảnh có độ phân giải vừa phải (không quá 2000x2000)
- Bắt đầu với tham số mặc định, sau đó tinh chỉnh dần
- Với ảnh có nhiều nhiễu: Tăng giá trị blur kernel
- Với ảnh chi tiết: Giảm edge threshold

---

## 📞 Hỗ trợ

Nếu gặp vấn đề, kiểm tra:
1. Python version >= 3.7
2. Đã cài đặt đầy đủ thư viện
3. File ảnh không bị hỏng
4. Đủ quyền ghi file khi lưu kết quả

**Phiên bản**: 1.0
**Ngày cập nhật**: 2024
**Tác giả**: Sinh viên Xử lý ảnh
