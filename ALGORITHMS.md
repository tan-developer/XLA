# Giải Thích Các Thuật Toán Xử Lý Ảnh

Tài liệu này giải thích chi tiết về các thuật toán được sử dụng trong phần mềm "Chuyển Ảnh Thành Tranh Vẽ".

## 1. Sketch Cơ Bản (Canny Edge Detection)
Phương pháp này sử dụng thuật toán phát hiện biên Canny kinh điển.
- **Nguyên lý**: Tìm kiếm các vùng có sự thay đổi cường độ sáng mạnh (gradient lớn) để xác định là biên (cạnh).
- **Quy trình**:
    1.  **Làm mịn (Gaussian Blur)**: Loại bỏ nhiễu để tránh phát hiện sai biên.
    2.  **Tính Gradient**: Tìm hướng và độ lớn của sự thay đổi độ sáng.
    3.  **Non-maximum Suppression**: Làm mỏng các đường biên, chỉ giữ lại điểm cực đại cục bộ.
    4.  **Hysteresis Thresholding**: Sử dụng 2 ngưỡng (Threshold 1 & 2) để lọc biên. Biên mạnh được giữ lại, biên yếu chỉ được giữ nếu nối liền với biên mạnh.

## 2. Sketch Nâng Cao (Bilateral Filter)
Phương pháp này tạo ra hiệu ứng vẽ tay tự nhiên hơn bằng cách giữ lại cấu trúc chính và loại bỏ chi tiết nhỏ.
- **Nguyên lý**: Sử dụng bộ lọc Bilateral để làm mịn ảnh nhưng vẫn giữ sắc nét các cạnh.
- **Quy trình**:
    1.  **Bilateral Filter**: Làm mịn ảnh dựa trên cả khoảng cách không gian và sự khác biệt màu sắc.
    2.  **Tạo ảnh đảo ngược (Inverted Image)**: Đảo ngược màu của ảnh đã làm mịn.
    3.  **Color Dodge Blending**: Trộn ảnh gốc và ảnh đảo ngược đã làm mờ (Gaussian Blur) để tạo hiệu ứng "phác thảo". Công thức: `Sketch = Image / (255 - Inverted_Blurred_Image)`.

## 3. Sketch Màu
Kết hợp giữa việc làm mịn màu và giữ lại các đường nét đen.
- **Quy trình**:
    1.  **Làm mịn màu**: Sử dụng Bilateral Filter để tạo hiệu ứng như tô màu nước.
    2.  **Phát hiện biên**: Sử dụng Adaptive Threshold để tìm các đường nét chính.
    3.  **Kết hợp**: Trộn lớp màu và lớp biên lại với nhau.

## 4. Hiệu ứng Bút Chì (Pencil Sketch)
Sử dụng hàm chuyên dụng `cv2.pencilSketch` của thư viện OpenCV.
- **Đặc điểm**: Tạo ra hiệu ứng giống như vẽ bằng bút chì chì trên giấy, với các đường nét mảnh và bóng đổ tự nhiên.
- **Tham số**:
    -   `sigma_s`: Kích thước vùng lân cận để làm mịn.
    -   `sigma_r`: Mức độ làm mịn màu sắc.
    -   `shade_factor`: Độ đậm nhạt của bóng.

## 5. Edge Preserving Filter
Bộ lọc giúp làm mịn các vùng phẳng (flat areas) trong khi vẫn giữ nguyên độ sắc nét của các cạnh.
- **Ứng dụng**: Thường được dùng để tạo hiệu ứng "hoạt hình" hoặc làm sạch ảnh trước khi trích xuất biên.
- **Thuật toán**: Có thể sử dụng Recursive Filter hoặc Normalized Convolution Filter.

## 6. Non-local Means (NLM)
Một thuật toán khử nhiễu mạnh mẽ.
- **Nguyên lý**: Thay vì chỉ so sánh với các pixel lân cận (như Gaussian/Mean filter), NLM so sánh một pixel với tất cả các pixel khác trong vùng tìm kiếm. Nếu các vùng lân cận giống nhau, pixel đó sẽ được lấy trung bình trọng số.
- **Kết quả**: Loại bỏ nhiễu rất tốt mà không làm mờ các chi tiết quan trọng, giúp bản sketch sạch và rõ ràng hơn.

## 7. Guided Filter
Một kỹ thuật làm mịn biên tiên tiến (Edge-preserving smoothing).
- **Nguyên lý**: Sử dụng một ảnh hướng dẫn (guidance image) - thường là chính ảnh gốc - để điều khiển quá trình lọc.
- **Ưu điểm**:
    -   Giữ cạnh tốt hơn Bilateral Filter.
    -   Không bị hiện tượng "gradient reversal" (đảo ngược gradient).
    -   Tốc độ xử lý nhanh.
- **Trong ứng dụng**: Được dùng để trích xuất các chi tiết cấu trúc (structure) và loại bỏ chi tiết vân bề mặt (texture), tạo ra bản vẽ nét rất "tinh tế".
