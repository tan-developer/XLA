import numpy as np
from PIL import Image

class ImageProcessor:
    """
    Lớp xử lý ảnh chuyển đổi ảnh thành tranh vẽ
    """
    
    def __init__(self):
        self.original_image = None
        self.processed_image = None
    
    def load_image(self, image_path):
        """Tải ảnh từ đường dẫn sử dụng PIL"""
        try:
            pil_image = Image.open(image_path).convert('RGB')
            self.original_image = np.array(pil_image)
            return self.original_image
        except Exception as e:
            raise ValueError(f"Không thể tải ảnh: {str(e)}")
    
    def save_image(self, output_path):
        """Lưu ảnh đã xử lý sử dụng PIL"""
        if self.processed_image is None:
            raise ValueError("Chưa có ảnh đã xử lý để lưu!")
        
        try:
            # Đảm bảo ảnh là uint8
            img_to_save = self.processed_image.astype(np.uint8)
            Image.fromarray(img_to_save).save(output_path)
            return True
        except Exception as e:
            raise ValueError(f"Không thể lưu ảnh: {str(e)}")

    def get_original_image(self):
        return self.original_image
    
    def get_processed_image(self):
        return self.processed_image

    # --- Các hàm hỗ trợ tùy chỉnh ---

    def _rgb_to_gray(self, image):
        """Chuyển đổi RGB sang Ảnh xám: Y = 0.299R + 0.587G + 0.114B"""
        if len(image.shape) == 2: return image # Đã là ảnh xám
        r, g, b = image[:,:,0], image[:,:,1], image[:,:,2]
        gray = 0.299 * r + 0.587 * g + 0.114 * b
        return gray.astype(np.uint8)

    def _convolve_2d(self, image, kernel):
        """
        Tích chập 2D cơ bản (Cài đặt đơn giản tối ưu hóa với numpy slicing).
        Hỗ trợ kernel kích thước lẻ.
        """
        k_h, k_w = kernel.shape
        pad_h, pad_w = k_h // 2, k_w // 2
        
        # Thêm viền (Padding)
        padded = np.pad(image, ((pad_h, pad_h), (pad_w, pad_w)), mode='reflect')
        
        output = np.zeros_like(image, dtype=np.float32)
        
        # Cài đặt vector hóa cho các kernel nhỏ sử dụng cửa sổ trượt sẽ tốt hơn,
        # nhưng để đơn giản và rõ ràng về "thuật toán thuần", chúng ta lặp qua các phần tử kernel.
        # Cách này nhanh hơn lặp qua từng pixel.
        for i in range(k_h):
            for j in range(k_w):
                # Dịch chuyển vùng ảnh đã pad
                region = padded[i:i+image.shape[0], j:j+image.shape[1]]
                output += region * kernel[i, j]
                
        return output

    def _gaussian_kernel_1d(self, size, sigma):
        """Tạo Gaussian kernel 1D"""
        x = np.linspace(-(size // 2), size // 2, size)
        if sigma <= 0:
            sigma = 0.3 * ((size - 1) * 0.5 - 1) + 0.8
        kernel = np.exp(-0.5 * (x / sigma)**2)
        return kernel / np.sum(kernel)

    def _gaussian_blur(self, image, ksize, sigma):
        """
        Làm mờ Gaussian sử dụng Tích chập Tách biệt (Separable Convolution) (1D x 2 lần) để tối ưu tốc độ.
        """
        kernel_1d = self._gaussian_kernel_1d(ksize, sigma)
        
        # Tích chập theo hàng (Ngang)
        # Reshape kernel thành (1, ksize)
        kernel_h = kernel_1d.reshape(1, ksize)
        
        if len(image.shape) == 3: # RGB
            result = np.zeros_like(image, dtype=np.float32)
            for c in range(3):
                # Làm mờ ngang
                temp = self._convolve_2d(image[:,:,c], kernel_h)
                # Làm mờ dọc (chuyển vị kernel)
                result[:,:,c] = self._convolve_2d(temp, kernel_h.T)
            return np.clip(result, 0, 255).astype(np.uint8)
        else: # Ảnh xám
            # Làm mờ ngang
            temp = self._convolve_2d(image, kernel_h)
            # Làm mờ dọc
            result = self._convolve_2d(temp, kernel_h.T)
            return np.clip(result, 0, 255).astype(np.uint8)

    def _sobel_gradients(self, gray_image):
        """
        Tính toán Gradient Magnitude và Direction sử dụng Sobel.
        Trả về: (magnitude, theta)
        """
        Kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
        Ky = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)
        
        Gx = self._convolve_2d(gray_image, Kx)
        Gy = self._convolve_2d(gray_image, Ky)
        
        magnitude = np.sqrt(Gx**2 + Gy**2)
        magnitude = (magnitude / magnitude.max()) * 255
        theta = np.arctan2(Gy, Gx)
        
        return magnitude, theta

    def _non_max_suppression(self, img, D):
        """
        Loại bỏ các điểm không phải cực đại cục bộ theo hướng gradient.
        """
        M, N = img.shape
        Z = np.zeros((M,N), dtype=np.int32)
        angle = D * 180. / np.pi
        angle[angle < 0] += 180

        for i in range(1, M-1):
            for j in range(1, N-1):
                try:
                    q = 255
                    r = 255
                    
                    # 0 độ (Ngang)
                    if (0 <= angle[i,j] < 22.5) or (157.5 <= angle[i,j] <= 180):
                        q = img[i, j+1]
                        r = img[i, j-1]
                    # 45 độ (Chéo chính)
                    elif (22.5 <= angle[i,j] < 67.5):
                        q = img[i+1, j-1]
                        r = img[i-1, j+1]
                    # 90 độ (Dọc)
                    elif (67.5 <= angle[i,j] < 112.5):
                        q = img[i+1, j]
                        r = img[i-1, j]
                    # 135 độ (Chéo phụ)
                    elif (112.5 <= angle[i,j] < 157.5):
                        q = img[i-1, j-1]
                        r = img[i+1, j+1]

                    if (img[i,j] >= q) and (img[i,j] >= r):
                        Z[i,j] = img[i,j]
                    else:
                        Z[i,j] = 0

                except IndexError as e:
                    pass
        
        return Z

    def _threshold(self, img, lowThresholdRatio=0.05, highThresholdRatio=0.09):
        """
        Phân ngưỡng kép (Double Thresholding)
        """
        highThreshold = img.max() * highThresholdRatio
        lowThreshold = highThreshold * lowThresholdRatio
        
        M, N = img.shape
        res = np.zeros((M,N), dtype=np.int32)
        
        weak = np.int32(25)
        strong = np.int32(255)
        
        strong_i, strong_j = np.where(img >= highThreshold)
        zeros_i, zeros_j = np.where(img < lowThreshold)
        
        weak_i, weak_j = np.where((img <= highThreshold) & (img >= lowThreshold))
        
        res[strong_i, strong_j] = strong
        res[weak_i, weak_j] = weak
        
        return res, weak, strong

    def _hysteresis(self, img, weak, strong=255):
        """
        Nối biên (Hysteresis): Điểm yếu chỉ được giữ lại nếu nối với điểm mạnh.
        """
        M, N = img.shape
        for i in range(1, M-1):
            for j in range(1, N-1):
                if (img[i,j] == weak):
                    try:
                        if ((img[i+1, j-1] == strong) or (img[i+1, j] == strong) or (img[i+1, j+1] == strong)
                            or (img[i, j-1] == strong) or (img[i, j+1] == strong)
                            or (img[i-1, j-1] == strong) or (img[i-1, j] == strong) or (img[i-1, j+1] == strong)):
                            img[i, j] = strong
                        else:
                            img[i, j] = 0
                    except IndexError as e:
                        pass
        return img

    def _canny_edge_detection(self, image, sigma=1.0, low_threshold_ratio=0.05, high_threshold_ratio=0.15):
        """
        Thuật toán Canny đầy đủ từ đầu.
        """
        # 1. Làm mờ Gaussian
        blurred = self._gaussian_blur(image, 5, sigma)
        
        # 2. Tính Gradient
        magnitude, theta = self._sobel_gradients(blurred)
        
        # 3. Non-Maximum Suppression
        suppressed = self._non_max_suppression(magnitude, theta)
        
        # 4. Double Thresholding
        thresholded, weak, strong = self._threshold(suppressed, low_threshold_ratio, high_threshold_ratio)
        
        # 5. Hysteresis
        final_edges = self._hysteresis(thresholded, weak, strong)
        
        return final_edges.astype(np.uint8)

    def _sobel_edges(self, gray_image):
        """Phát hiện biên bằng toán tử Sobel (Giữ lại cho các phương pháp khác nếu cần)"""
        # Các Kernel Sobel
        Kx = np.array([[-1, 0, 1], 
                       [-2, 0, 2], 
                       [-1, 0, 1]], dtype=np.float32)
        Ky = np.array([[-1, -2, -1], 
                       [ 0,  0,  0], 
                       [ 1,  2,  1]], dtype=np.float32)
        
        # Tích chập
        Gx = self._convolve_2d(gray_image, Kx)
        Gy = self._convolve_2d(gray_image, Ky)
        
        # Độ lớn (Magnitude)
        magnitude = np.sqrt(Gx**2 + Gy**2)
    def _convolve_2d(self, image, kernel):
        """
        Tích chập 2D cơ bản (Cài đặt đơn giản tối ưu hóa với numpy slicing).
        Hỗ trợ kernel kích thước lẻ.
        """
        k_h, k_w = kernel.shape
        pad_h, pad_w = k_h // 2, k_w // 2
        
        # Thêm viền (Padding)
        padded = np.pad(image, ((pad_h, pad_h), (pad_w, pad_w)), mode='reflect')
        
        output = np.zeros_like(image, dtype=np.float32)
        
        # Cài đặt vector hóa cho các kernel nhỏ sử dụng cửa sổ trượt sẽ tốt hơn,
        # nhưng để đơn giản và rõ ràng về "thuật toán thuần", chúng ta lặp qua các phần tử kernel.
        # Cách này nhanh hơn lặp qua từng pixel.
        for i in range(k_h):
            for j in range(k_w):
                # Dịch chuyển vùng ảnh đã pad
                region = padded[i:i+image.shape[0], j:j+image.shape[1]]
                output += region * kernel[i, j]
                
        return output

    def _gaussian_kernel_1d(self, size, sigma):
        """Tạo Gaussian kernel 1D"""
        x = np.linspace(-(size // 2), size // 2, size)
        if sigma <= 0:
            sigma = 0.3 * ((size - 1) * 0.5 - 1) + 0.8
        kernel = np.exp(-0.5 * (x / sigma)**2)
        return kernel / np.sum(kernel)

    def _gaussian_blur(self, image, ksize, sigma):
        """
        Làm mờ Gaussian sử dụng Tích chập Tách biệt (Separable Convolution) (1D x 2 lần) để tối ưu tốc độ.
        """
        kernel_1d = self._gaussian_kernel_1d(ksize, sigma)
        
        # Tích chập theo hàng (Ngang)
        # Reshape kernel thành (1, ksize)
        kernel_h = kernel_1d.reshape(1, ksize)
        
        if len(image.shape) == 3: # RGB
            result = np.zeros_like(image, dtype=np.float32)
            for c in range(3):
                # Làm mờ ngang
                temp = self._convolve_2d(image[:,:,c], kernel_h)
                # Làm mờ dọc (chuyển vị kernel)
                result[:,:,c] = self._convolve_2d(temp, kernel_h.T)
            return np.clip(result, 0, 255).astype(np.uint8)
        else: # Ảnh xám
            # Làm mờ ngang
            temp = self._convolve_2d(image, kernel_h)
            # Làm mờ dọc
            result = self._convolve_2d(temp, kernel_h.T)
            return np.clip(result, 0, 255).astype(np.uint8)

    def _sobel_gradients(self, gray_image):
        """
        Tính toán Gradient Magnitude và Direction sử dụng Sobel.
        Trả về: (magnitude, theta)
        """
        Kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
        Ky = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)
        
        Gx = self._convolve_2d(gray_image, Kx)
        Gy = self._convolve_2d(gray_image, Ky)
        
        magnitude = np.sqrt(Gx**2 + Gy**2)
        magnitude = (magnitude / magnitude.max()) * 255
        theta = np.arctan2(Gy, Gx)
        
        return magnitude, theta

    def _non_max_suppression(self, img, D):
        """
        Loại bỏ các điểm không phải cực đại cục bộ theo hướng gradient.
        """
        M, N = img.shape
        Z = np.zeros((M,N), dtype=np.int32)
        angle = D * 180. / np.pi
        angle[angle < 0] += 180

        for i in range(1, M-1):
            for j in range(1, N-1):
                try:
                    q = 255
                    r = 255
                    
                    # 0 độ (Ngang)
                    if (0 <= angle[i,j] < 22.5) or (157.5 <= angle[i,j] <= 180):
                        q = img[i, j+1]
                        r = img[i, j-1]
                    # 45 độ (Chéo chính)
                    elif (22.5 <= angle[i,j] < 67.5):
                        q = img[i+1, j-1]
                        r = img[i-1, j+1]
                    # 90 độ (Dọc)
                    elif (67.5 <= angle[i,j] < 112.5):
                        q = img[i+1, j]
                        r = img[i-1, j]
                    # 135 độ (Chéo phụ)
                    elif (112.5 <= angle[i,j] < 157.5):
                        q = img[i-1, j-1]
                        r = img[i+1, j+1]

                    if (img[i,j] >= q) and (img[i,j] >= r):
                        Z[i,j] = img[i,j]
                    else:
                        Z[i,j] = 0

                except IndexError as e:
                    pass
        
        return Z

    def _threshold(self, img, lowThresholdRatio=0.05, highThresholdRatio=0.09):
        """
        Phân ngưỡng kép (Double Thresholding)
        """
        highThreshold = img.max() * highThresholdRatio
        lowThreshold = highThreshold * lowThresholdRatio
        
        M, N = img.shape
        res = np.zeros((M,N), dtype=np.int32)
        
        weak = np.int32(25)
        strong = np.int32(255)
        
        strong_i, strong_j = np.where(img >= highThreshold)
        zeros_i, zeros_j = np.where(img < lowThreshold)
        
        weak_i, weak_j = np.where((img <= highThreshold) & (img >= lowThreshold))
        
        res[strong_i, strong_j] = strong
        res[weak_i, weak_j] = weak
        
        return res, weak, strong

    def _hysteresis(self, img, weak, strong=255):
        """
        Nối biên (Hysteresis): Điểm yếu chỉ được giữ lại nếu nối với điểm mạnh.
        """
        M, N = img.shape
        for i in range(1, M-1):
            for j in range(1, N-1):
                if (img[i,j] == weak):
                    try:
                        if ((img[i+1, j-1] == strong) or (img[i+1, j] == strong) or (img[i+1, j+1] == strong)
                            or (img[i, j-1] == strong) or (img[i, j+1] == strong)
                            or (img[i-1, j-1] == strong) or (img[i-1, j] == strong) or (img[i-1, j+1] == strong)):
                            img[i, j] = strong
                        else:
                            img[i, j] = 0
                    except IndexError as e:
                        pass
        return img

    def _canny_edge_detection(self, image, sigma=1.0, low_threshold_ratio=0.05, high_threshold_ratio=0.15):
        """
        Thuật toán Canny đầy đủ từ đầu.
        """
        # 1. Làm mờ Gaussian
        blurred = self._gaussian_blur(image, 5, sigma)
        
        # 2. Tính Gradient
        magnitude, theta = self._sobel_gradients(blurred)
        
        # 3. Non-Maximum Suppression
        suppressed = self._non_max_suppression(magnitude, theta)
        
        # 4. Double Thresholding
        thresholded, weak, strong = self._threshold(suppressed, low_threshold_ratio, high_threshold_ratio)
        
        # 5. Hysteresis
        final_edges = self._hysteresis(thresholded, weak, strong)
        
        return final_edges.astype(np.uint8)

    def _sobel_edges(self, gray_image):
        """Phát hiện biên bằng toán tử Sobel (Giữ lại cho các phương pháp khác nếu cần)"""
        # Các Kernel Sobel
        Kx = np.array([[-1, 0, 1], 
                       [-2, 0, 2], 
                       [-1, 0, 1]], dtype=np.float32)
        Ky = np.array([[-1, -2, -1], 
                       [ 0,  0,  0], 
                       [ 1,  2,  1]], dtype=np.float32)
        
        # Tích chập
        Gx = self._convolve_2d(gray_image, Kx)
        Gy = self._convolve_2d(gray_image, Ky)
        
        # Độ lớn (Magnitude)
        magnitude = np.sqrt(Gx**2 + Gy**2)
        
        # Chuẩn hóa về 0-255
        magnitude = (magnitude / np.max(magnitude)) * 255
        return magnitude.astype(np.uint8)

    def _color_dodge(self, front, back):
        """Pha trộn Color Dodge"""
        front_f = front.astype(float)
        back_f = back.astype(float)
        
        denom = 255 - back_f
        denom[denom == 0] = 1
        
        result = front_f * 255 / denom
        return np.clip(result, 0, 255).astype(np.uint8)

    # --- Các Phương Pháp Xử Lý Chính ---

    def convert_to_sketch_basic(self, sigma=1.0, low_threshold=0.05, high_threshold=0.15):
        """
        Phác thảo cơ bản: Sử dụng thuật toán Canny tự cài đặt (Custom Canny).
        Quy trình: Grayscale -> Gaussian Blur -> Gradient -> Non-max Suppression -> Threshold -> Hysteresis -> Invert
        """
        if self.original_image is None: raise ValueError("Chưa tải ảnh!")
        
        # 1. Ảnh xám
        gray = self._rgb_to_gray(self.original_image)
        
        # 2. Canny Edge Detection (Custom Implementation)
        edges = self._canny_edge_detection(gray, sigma=sigma, low_threshold_ratio=low_threshold, high_threshold_ratio=high_threshold)
        
        # 3. Đảo ngược (Nền trắng, nét đen)
        self.processed_image = 255 - edges
        return self.processed_image

    def convert_to_sketch_advanced(self, sigma=5.0):
        """
        Phác thảo nâng cao: Ảnh xám -> Đảo ngược -> Làm mờ Gaussian -> Color Dodge
        """
        if self.original_image is None: raise ValueError("Chưa tải ảnh!")
        
        # 1. Ảnh xám
        gray = self._rgb_to_gray(self.original_image)
        
        # 2. Đảo ngược
        inv_gray = 255 - gray
        
        # 3. Làm mờ Gaussian (Kernel lớn cho hiệu ứng phác thảo)
        # Tự động tính ksize dựa trên sigma để đảm bảo kernel đủ lớn
        ksize = int(2 * 4 * sigma + 1)
        if ksize % 2 == 0: ksize += 1
        
        blurred_inv = self._gaussian_blur(inv_gray, ksize, sigma)
        
        # 4. Color Dodge
        sketch = self._color_dodge(gray, blurred_inv)
        
        self.processed_image = sketch
        return self.processed_image

    def convert_to_color_sketch(self, sigma=1.0):
        """
        Phác thảo màu: Kết hợp ảnh gốc (làm mờ nhẹ) với biên Sobel
        """
        if self.original_image is None: raise ValueError("Chưa tải ảnh!")
        
        # 1. Làm mờ ảnh gốc
        ksize = int(2 * 4 * sigma + 1)
        if ksize % 2 == 0: ksize += 1
        smooth = self._gaussian_blur(self.original_image, ksize, sigma)
        
        # 2. Lấy biên từ ảnh xám
        gray = self._rgb_to_gray(self.original_image)
        edges = self._sobel_edges(gray)
        
        # 3. Tạo mặt nạ biên (đen) trên nền trắng
        edge_mask = 255 - edges
        
        # 4. Chuyển mặt nạ sang RGB
        edge_mask_rgb = np.stack([edge_mask]*3, axis=2)
        
        # 5. Nhân (Multiply)
        result = (smooth.astype(float) * edge_mask_rgb.astype(float) / 255.0)
        
        self.processed_image = result.astype(np.uint8)
        return self.processed_image

    def convert_to_pencil_sketch(self):
        """Giả lập phác thảo bút chì bằng phương pháp Nâng cao"""
        return self.convert_to_sketch_advanced()
    
    def edge_preserving_filter(self, flags=None, sigma_s=None, sigma_r=None):
        """Thay thế bằng Phác thảo Cơ bản (Sobel)"""
        return self.convert_to_sketch_basic()
    
    def non_local_means_sketch(self, h=None, window_size=None, search_size=None):
        """Thay thế bằng Phác thảo Nâng cao"""
        return self.convert_to_sketch_advanced()
        
    def guided_filter_sketch(self, radius=None, eps=None):
        """Thay thế bằng Phác thảo Màu"""
        return self.convert_to_color_sketch()