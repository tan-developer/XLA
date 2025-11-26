import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFrame, 
                             QFileDialog, QMessageBox, QGroupBox, QSlider)

# ... (existing imports)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap, QFont, QPainter, QColor, QPen

from image_processor import ImageProcessor

# --- THAM SỐ TOÀN CỤC ---
# Các tham số được giữ lại để tương thích UI nhưng có thể không được sử dụng hoặc được ánh xạ khác đi
CANNY_BLUR_KERNEL = 5 # Điều chỉnh cho làm mờ tùy chỉnh
CANNY_THRESHOLD1 = 50
CANNY_THRESHOLD2 = 150

BILATERAL_D = 9
BILATERAL_SIGMA_COLOR = 75
BILATERAL_SIGMA_SPACE = 75

NLM_H = 10
NLM_WINDOW_SIZE = 7

GUIDED_RADIUS = 8
GUIDED_EPS = 100

class HistogramWidget(QWidget):
    """Widget tùy chỉnh để vẽ biểu đồ histogram sử dụng Numpy"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.hist_data = None
        self.setMinimumHeight(120)
        self.setStyleSheet("background-color: white; border: 1px solid #bdc3c7;")

    def update_histogram(self, image):
        if image is None:
            return
        
        # Tính toán histogram sử dụng numpy
        if len(image.shape) == 3:
            # Chuyển sang ảnh xám cho histogram: Y = 0.299R + 0.587G + 0.114B
            gray = 0.299 * image[:,:,0] + 0.587 * image[:,:,1] + 0.114 * image[:,:,2]
        else:
            gray = image
            
        hist, bins = np.histogram(gray, bins=256, range=(0, 256))
        
        # Chuẩn hóa về 0-100 để hiển thị
        if hist.max() > 0:
            hist = (hist / hist.max()) * 100
        
        self.hist_data = hist
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Tô nền
        painter.fillRect(self.rect(), Qt.white)
        
        if self.hist_data is None:
            return

        w = self.width()
        h = self.height()
        
        # Vẽ các đường lưới
        pen_grid = QPen(QColor("#ddd"))
        pen_grid.setStyle(Qt.DashLine)
        painter.setPen(pen_grid)
        for i in range(1, 5):
            y = int(h * i / 4)
            painter.drawLine(0, y, w, y)

        # Vẽ histogram
        pen_hist = QPen(Qt.black)
        pen_hist.setWidth(1)
        painter.setPen(pen_hist)
        
        bin_w = w / 256.0
        
        for i in range(256):
            val = self.hist_data[i]
            h_val = int(val * h / 100)
            
            x1 = int(i * bin_w)
            y1 = h
            x2 = int((i + 1) * bin_w)
            y2 = h - h_val
            
            # Vẽ cột
            painter.drawLine(x1, y1, x1, y2)

class ImageToSketchApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Phần mềm chuyển ảnh thành tranh vẽ - Thuật toán thuần")
        self.setGeometry(100, 100, 1400, 850)
        self.setStyleSheet("background-color: #f0f0f0;")
        
        self.processor = ImageProcessor()
        self.image_path = None
        self._original_image = None
        self._processed_image = None
        self._current_method = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Widget chính
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Khung tiêu đề
        title_frame = QFrame()
        title_frame.setStyleSheet("background-color: #2c3e50;")
        title_frame.setFixedHeight(80)
        title_layout = QVBoxLayout(title_frame)
        
        title_label = QLabel("CHUYỂN ẢNH THÀNH TRANH VẼ")
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet("color: white; background-color: transparent;")
        title_label.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(title_label)
        
        main_layout.addWidget(title_frame)
        
        # Layout nội dung
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.addLayout(content_layout)
        
        # --- Bảng điều khiển bên trái ---
        control_panel = QFrame()
        control_panel.setFixedWidth(360)
        control_panel.setStyleSheet("""
            QFrame { background-color: white; border-radius: 5px; }
            QLabel { color: #2c3e50; }
            QGroupBox { font-weight: bold; border: 1px solid #bdc3c7; border-radius: 5px; margin-top: 10px; padding-top: 15px; }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 3px; }
        """)
        control_layout = QVBoxLayout(control_panel)
        
        # Tiêu đề điều khiển
        lbl_control = QLabel("Điều khiển")
        lbl_control.setFont(QFont("Arial", 14, QFont.Bold))
        lbl_control.setStyleSheet("color: black;")
        control_layout.addWidget(lbl_control)
        
        # Nút tải ảnh
        btn_load = QPushButton("Tải ảnh")
        btn_load.setFont(QFont("Arial", 11, QFont.Bold))
        btn_load.setStyleSheet("""
            QPushButton { background-color: #3498db; color: white; border: none; padding: 10px; border-radius: 4px; }
            QPushButton:hover { background-color: #2980b9; }
        """)
        btn_load.setCursor(Qt.PointingHandCursor)
        btn_load.clicked.connect(self.load_image)
        control_layout.addWidget(btn_load)
        
        self.add_separator(control_layout)
        
        # Các phương pháp
        lbl_method = QLabel("Chọn phương pháp xử lý:")
        lbl_method.setFont(QFont("Arial", 10, QFont.Bold))
        lbl_method.setStyleSheet("color: black;")
        control_layout.addWidget(lbl_method)
        
        methods = [
            ("Phác thảo Cơ bản\n(Ảnh xám + Làm mờ Gaussian + Canny)", self.apply_basic_sketch, "#ff6b6b", "#e05656"),
            ("Phác thảo Nâng cao\n(Đảo ngược + Làm mờ Gaussian + Color Dodge)", self.apply_advanced_sketch, "#a55eea", "#8e44ad"),
            ("Phác thảo Bút chì\n(Giả lập: Đảo ngược + Làm mờ + Dodge)", self.apply_pencil_sketch, "#ff9f43", "#e67e22"),
            ("Bảo tồn Biên\n(Ánh xạ về Cơ bản: Sobel)", self.apply_edge_preserving, "#1dd1a1", "#16a085"),
            ("Phác thảo Màu\n(Làm mờ + Sobel + Mask)", self.apply_color_sketch, "#2bcbba", "#0fb9b1"),
        ]
        
        for text, func, color, hover_color in methods:
            btn = QPushButton(text)
            btn.setFont(QFont("Arial", 10, QFont.Bold))
            btn.setStyleSheet(f"""
                QPushButton {{ background-color: {color}; color: white; border: none; padding: 8px; border-radius: 4px; text-align: left; padding-left: 20px; }}
                QPushButton:hover {{ background-color: {hover_color}; }}
            """)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(func)
            control_layout.addWidget(btn)
            
        self.add_separator(control_layout)
        
        # --- THAM SỐ TÙY CHỈNH ---
        param_group = QGroupBox("Tham số tùy chỉnh")
        param_group.setStyleSheet("""
            QGroupBox { font-weight: bold; border: 1px solid #bdc3c7; border-radius: 5px; margin-top: 10px; padding-top: 15px; color: black; }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 3px; color: black; }
        """)
        param_layout = QVBoxLayout(param_group)
        
        # Slider 1: Sigma / Blur
        self.slider_sigma = QSlider(Qt.Horizontal)
        self.slider_sigma.setRange(1, 100) # 0.1 -> 10.0
        self.slider_sigma.setValue(10) # Default 1.0
        self.lbl_sigma_val = QLabel("1.0")
        self.lbl_sigma_val.setStyleSheet("color: black;")
        self.create_slider_row(param_layout, "Độ mịn (Sigma):", self.slider_sigma, self.lbl_sigma_val)
        
        # Slider 2: Low Threshold
        self.slider_low = QSlider(Qt.Horizontal)
        self.slider_low.setRange(0, 100) # 0.0 -> 1.0
        self.slider_low.setValue(5) # Default 0.05
        self.lbl_low_val = QLabel("0.05")
        self.lbl_low_val.setStyleSheet("color: black;")
        self.create_slider_row(param_layout, "Ngưỡng dưới (Canny):", self.slider_low, self.lbl_low_val)
        
        # Slider 3: High Threshold
        self.slider_high = QSlider(Qt.Horizontal)
        self.slider_high.setRange(0, 100) # 0.0 -> 1.0
        self.slider_high.setValue(15) # Default 0.15
        self.lbl_high_val = QLabel("0.15")
        self.lbl_high_val.setStyleSheet("color: black;")
        self.create_slider_row(param_layout, "Ngưỡng trên (Canny):", self.slider_high, self.lbl_high_val)
        
        # Kết nối sự kiện thay đổi giá trị để cập nhật label
        self.slider_sigma.valueChanged.connect(lambda v: self.lbl_sigma_val.setText(f"{v/10.0:.1f}"))
        self.slider_low.valueChanged.connect(lambda v: self.lbl_low_val.setText(f"{v/100.0:.2f}"))
        self.slider_high.valueChanged.connect(lambda v: self.lbl_high_val.setText(f"{v/100.0:.2f}"))
        
        control_layout.addWidget(param_group)
        
        self.add_separator(control_layout)
        
        # Nút lưu
        btn_save = QPushButton("Lưu kết quả")
        btn_save.setFont(QFont("Arial", 11, QFont.Bold))
        btn_save.setStyleSheet("""
            QPushButton { background-color: #2ecc71; color: white; border: none; padding: 10px; border-radius: 4px; }
            QPushButton:hover { background-color: #27ae60; }
        """)
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.clicked.connect(self.save_image)
        control_layout.addWidget(btn_save)
        
        # Khoảng trống để đẩy mọi thứ lên trên
        control_layout.addStretch()
        
        content_layout.addWidget(control_panel)
        
        # --- Bảng hiển thị bên phải ---
        display_panel = QWidget()
        display_layout = QVBoxLayout(display_panel)
        display_layout.setContentsMargins(0, 0, 0, 0)
        
        # Khu vực ảnh
        images_container = QWidget()
        images_layout = QHBoxLayout(images_container)
        images_layout.setSpacing(15)
        
        # Ảnh gốc
        orig_group = QGroupBox("Ảnh gốc")
        orig_group.setStyleSheet("background-color: white;")
        orig_layout = QVBoxLayout(orig_group)
        self.original_label = QLabel("Chưa có ảnh\nNhấn 'Tải ảnh' để bắt đầu")
        self.original_label.setAlignment(Qt.AlignCenter)
        self.original_label.setStyleSheet("color: #95a5a6; font-size: 14px;")
        orig_layout.addWidget(self.original_label)
        images_layout.addWidget(orig_group)
        
        # Ảnh kết quả
        proc_group = QGroupBox("Kết quả")
        proc_group.setStyleSheet("background-color: white;")
        proc_layout = QVBoxLayout(proc_group)
        self.processed_label = QLabel("Kết quả sẽ hiển thị ở đây")
        self.processed_label.setAlignment(Qt.AlignCenter)
        self.processed_label.setStyleSheet("color: #95a5a6; font-size: 14px;")
        proc_layout.addWidget(self.processed_label)
        images_layout.addWidget(proc_group)
        
        display_layout.addWidget(images_container, stretch=2)
        
        # Histogram
        hist_group = QGroupBox("Biểu đồ Histogram")
        hist_group.setStyleSheet("background-color: white;")
        hist_layout = QVBoxLayout(hist_group)
        self.histogram_widget = HistogramWidget()
        hist_layout.addWidget(self.histogram_widget)
        
        display_layout.addWidget(hist_group)
        
        content_layout.addWidget(display_panel)
        
        # Thanh trạng thái
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Sẵn sàng")
        self.status_bar.setStyleSheet("background-color: #34495e; color: white;")

    def add_separator(self, layout):
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #bdc3c7;")
        layout.addWidget(line)

    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Chọn ảnh", "", "Tệp hình ảnh (*.jpg *.jpeg *.png *.bmp *.tiff)")
        if file_path:
            try:
                self.image_path = file_path
                self.processor.load_image(file_path)
                self._original_image = self.processor.get_original_image()
                self.display_image(self._original_image, self.original_label)
                self.status_bar.showMessage(f"Đã tải: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Lỗi", f"Không thể tải ảnh: {str(e)}")

    def display_image(self, image, label):
        if image is None:
            return
            
        h, w = image.shape[:2]
        
        if len(image.shape) == 3:
            # Chuyển đổi RGB sang BGRA cho QImage.Format_RGB32
            # Format_RGB32 mong đợi dữ liệu dạng 0xffRRGGBB. 
            # Trên hệ thống Little Endian (như hầu hết Intel/ARM), nó được lưu trong bộ nhớ là: B G R A
            # PIL/Numpy cung cấp R G B. Vì vậy chúng ta cần hoán đổi R và B và thêm Alpha.
            
            # Tạo mảng BGRA
            bgra = np.zeros((h, w, 4), dtype=np.uint8)
            bgra[..., 0] = image[..., 2] # B
            bgra[..., 1] = image[..., 1] # G
            bgra[..., 2] = image[..., 0] # R
            bgra[..., 3] = 255           # A
            
            # Sử dụng Format_RGB32 (bỏ qua alpha, nhưng mong đợi 4 byte/pixel)
            qt_image = QImage(bgra.data, w, h, w * 4, QImage.Format_RGB32).copy()
        else:
            # Ảnh xám
            bytes_per_line = w
            qt_image = QImage(image.data, w, h, bytes_per_line, QImage.Format_Grayscale8).copy()
        
        # Thay đổi kích thước để vừa với nhãn
        pixmap = QPixmap.fromImage(qt_image)
        
        # Chúng ta muốn ảnh vừa với kích thước hiện tại của nhãn mà không bị méo
        target_size = label.size()
        if target_size.width() < 10 or target_size.height() < 10:
            target_size = self.centralWidget().size() / 2
            
        scaled_pixmap = pixmap.scaled(target_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        
        label.setPixmap(scaled_pixmap)
        label.setText("") # Xóa văn bản
        
        # Cập nhật histogram
        if label == self.processed_label:
            self._processed_image = image
            self.histogram_widget.update_histogram(image)
        elif label == self.original_label:
            self.histogram_widget.update_histogram(image)

    def create_slider_row(self, layout, label_text, slider, value_label):
        row = QHBoxLayout()
        lbl = QLabel(label_text)
        lbl.setStyleSheet("color: black;")
        row.addWidget(lbl)
        row.addWidget(value_label)
        layout.addLayout(row)
        layout.addWidget(slider)

    def apply_basic_sketch(self):
        sigma = self.slider_sigma.value() / 10.0
        low = self.slider_low.value() / 100.0
        high = self.slider_high.value() / 100.0
        
        self.run_method(self.processor.convert_to_sketch_basic, 
                        sigma=sigma, low_threshold=low, high_threshold=high)
        self._current_method = self.apply_basic_sketch

    def apply_advanced_sketch(self):
        sigma = self.slider_sigma.value() / 10.0
        self.run_method(self.processor.convert_to_sketch_advanced, sigma=sigma)
        self._current_method = self.apply_advanced_sketch

    def apply_color_sketch(self):
        sigma = self.slider_sigma.value() / 10.0
        self.run_method(self.processor.convert_to_color_sketch, sigma=sigma)
        self._current_method = self.apply_color_sketch

    def apply_pencil_sketch(self):
        self.apply_advanced_sketch()

    def apply_edge_preserving(self):
        self.apply_basic_sketch()

    def apply_nlm_sketch(self):
        self.apply_advanced_sketch()

    def apply_guided_filter(self):
        self.apply_color_sketch()

    def run_method(self, method, **kwargs):
        if self._original_image is None:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng tải ảnh trước!")
            return
            
        try:
            self.status_bar.showMessage("Đang xử lý...")
            QApplication.processEvents()
            
            result = method(**kwargs)
            self.display_image(result, self.processed_label)
            self.status_bar.showMessage("Hoàn thành")
            
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi xử lý: {str(e)}")
            import traceback
            traceback.print_exc()

    def save_image(self):
        if self._processed_image is None:
            QMessageBox.warning(self, "Cảnh báo", "Chưa có ảnh đã xử lý để lưu!")
            return
            
        file_path, _ = QFileDialog.getSaveFileName(self, "Lưu ảnh", "", "JPEG (*.jpg);;PNG (*.png);;BMP (*.bmp)")
        
        if file_path:
            try:
                self.processor.save_image(file_path)
                self.status_bar.showMessage(f"Đã lưu: {file_path}")
                QMessageBox.information(self, "Thành công", "Đã lưu ảnh thành công!")
            except Exception as e:
                QMessageBox.critical(self, "Lỗi", f"Không thể lưu ảnh: {str(e)}")

    def resizeEvent(self, event):
        # Vẽ lại ảnh khi thay đổi kích thước
        if self._original_image is not None:
            self.display_image(self._original_image, self.original_label)
        if self._processed_image is not None:
            self.display_image(self._processed_image, self.processed_label)
        super().resizeEvent(event)

def main():
    app = QApplication(sys.argv)
    
    # Thiết lập phông chữ ứng dụng
    font = QFont("Arial", 10)
    app.setFont(font)
    
    window = ImageToSketchApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()