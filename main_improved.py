import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
                             QListWidget, QTextEdit, QPushButton, QLineEdit,
                             QLabel, QWidget, QSplitter, QComboBox, QCheckBox,
                             QGroupBox, QFormLayout, QSpinBox, QFileDialog)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QFont
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
import chromedriver_autoinstaller

# 导入配置和工具
from config import CHROME_OPTIONS, CAPTURE_PARAMS, UI_CONFIG
from utils import format_response, filter_requests, save_requests, validate_url, get_request_summary

# 自动安装chromedriver
chromedriver_autoinstaller.install()

class CaptureThread(QThread):
    """抓包线程类"""
    new_request = pyqtSignal(object)
    capture_stopped = pyqtSignal()
    capture_error = pyqtSignal(str)
    
    def __init__(self, url, capture_params):
        super().__init__()
        self.url = url
        self.capture_params = capture_params
        self.is_running = True
        self.driver = None
        self.request_count = 0
        
    def run(self):
        """线程运行方法"""
        # 设置Chrome选项
        chrome_options = Options()
        for option in CHROME_OPTIONS:
            chrome_options.add_argument(option)
        
        # 创建WebDriver实例
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            
            # 访问目标URL
            self.driver.get(self.url)
            
            # 等待页面加载
            time.sleep(self.capture_params.get('page_load_timeout', 10))
            
            # 捕获请求
            while self.is_running:
                # 获取所有请求
                requests = self.driver.requests
                
                # 处理新请求
                for req in requests:
                    if hasattr(req, 'captured') and req.captured:
                        continue
                    
                    if req.response:
                        # 标记为已捕获
                        req.captured = True
                        self.request_count += 1
                        
                        # 发射新请求信号
                        self.new_request.emit(req)
                        
                        # 检查是否达到最大请求数
                        max_requests = self.capture_params.get('max_requests', 100)
                        if self.request_count >= max_requests:
                            self.is_running = False
                            break
                
                time.sleep(self.capture_params.get('capture_interval', 1))
                
        except Exception as e:
            self.capture_error.emit(f"抓包错误: {e}")
        finally:
            if self.driver:
                self.driver.quit()
            self.capture_stopped.emit()
    
    def stop(self):
        """停止抓包"""
        self.is_running = False
        if self.driver:
            self.driver.quit()

class NetworkCaptureTool(QMainWindow):
    """主窗口类"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle(UI_CONFIG.get('window_title', 'Chrome网络抓包工具'))
        self.setGeometry(100, 100, *UI_CONFIG.get('window_size', (1200, 800)))
        
        # 初始化变量
        self.capture_thread = None
        self.all_requests = []  # 保存所有请求
        self.filtered_requests = []  # 保存过滤后的请求
        self.filters = {}  # 过滤条件
        
        # 创建UI
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建顶部控制面板
        control_layout = QHBoxLayout()
        
        # URL输入框
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("请输入要访问的URL")
        self.url_input.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                     UI_CONFIG.get('font_size', 12)))
        self.url_input.returnPressed.connect(self.start_capture)
        control_layout.addWidget(self.url_input)
        
        # 开始按钮
        self.start_btn = QPushButton("开始抓包")
        self.start_btn.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                     UI_CONFIG.get('font_size', 12)))
        self.start_btn.clicked.connect(self.start_capture)
        control_layout.addWidget(self.start_btn)
        
        # 停止按钮
        self.stop_btn = QPushButton("停止抓包")
        self.stop_btn.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                    UI_CONFIG.get('font_size', 12)))
        self.stop_btn.clicked.connect(self.stop_capture)
        self.stop_btn.setEnabled(False)
        control_layout.addWidget(self.stop_btn)
        
        # 清空按钮
        self.clear_btn = QPushButton("清空列表")
        self.clear_btn.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                     UI_CONFIG.get('font_size', 12)))
        self.clear_btn.clicked.connect(self.clear_list)
        control_layout.addWidget(self.clear_btn)
        
        # 保存按钮
        self.save_btn = QPushButton("保存数据")
        self.save_btn.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                    UI_CONFIG.get('font_size', 12)))
        self.save_btn.clicked.connect(self.save_data)
        control_layout.addWidget(self.save_btn)
        
        # 抓包数量标签
        self.count_label = QLabel("抓包数量: 0")
        self.count_label.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                       UI_CONFIG.get('font_size', 12)))
        control_layout.addWidget(self.count_label)
        
        main_layout.addLayout(control_layout)
        
        # 创建过滤面板
        filter_group = QGroupBox("过滤条件")
        filter_layout = QFormLayout(filter_group)
        
        # 方法过滤
        self.method_filter = QComboBox()
        self.method_filter.addItems(['', 'GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
        self.method_filter.currentTextChanged.connect(self.apply_filters)
        filter_layout.addRow("请求方法:", self.method_filter)
        
        # URL过滤
        self.url_filter = QLineEdit()
        self.url_filter.setPlaceholderText("URL包含")
        self.url_filter.textChanged.connect(self.apply_filters)
        filter_layout.addRow("URL过滤:", self.url_filter)
        
        # 状态码过滤
        self.status_filter = QLineEdit()
        self.status_filter.setPlaceholderText("状态码")
        self.status_filter.textChanged.connect(self.apply_filters)
        filter_layout.addRow("状态码:", self.status_filter)
        
        # 内容类型过滤
        self.content_type_filter = QLineEdit()
        self.content_type_filter.setPlaceholderText("内容类型包含")
        self.content_type_filter.textChanged.connect(self.apply_filters)
        filter_layout.addRow("内容类型:", self.content_type_filter)
        
        # 自动滚动复选框
        self.auto_scroll = QCheckBox("自动滚动到最新请求")
        self.auto_scroll.setChecked(True)
        filter_layout.addRow(self.auto_scroll)
        
        main_layout.addWidget(filter_group)
        
        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 创建请求列表
        self.request_list = QListWidget()
        self.request_list.setFont(QFont(UI_CONFIG.get('font_family', 'Arial'), 
                                        UI_CONFIG.get('font_size', 11)))
        self.request_list.itemClicked.connect(self.show_response)
        splitter.addWidget(self.request_list)
        
        # 创建响应显示区域
        self.response_display = QTextEdit()
        self.response_display.setFont(QFont(UI_CONFIG.get('monospace_font', 'Courier New'), 
                                            UI_CONFIG.get('monospace_size', 11)))
        self.response_display.setReadOnly(True)
        self.response_display.setLineWrapMode(QTextEdit.NoWrap)
        splitter.addWidget(self.response_display)
        
        # 设置分割器比例
        splitter.setSizes([400, 800])
        
        main_layout.addWidget(splitter)
    
    def start_capture(self):
        """开始抓包"""
        url = self.url_input.text().strip()
        if not url:
            self.url_input.setPlaceholderText("请先输入URL")
            return
            
        if not validate_url(url):
            self.url_input.setPlaceholderText("请输入有效的URL")
            return
        
        # 禁用开始按钮和URL输入框
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.url_input.setEnabled(False)
        self.save_btn.setEnabled(False)
        
        # 清空之前的请求
        self.clear_list()
        
        # 创建并启动抓包线程
        self.capture_thread = CaptureThread(url, CAPTURE_PARAMS)
        self.capture_thread.new_request.connect(self.add_request)
        self.capture_thread.capture_stopped.connect(self.on_capture_stopped)
        self.capture_thread.capture_error.connect(self.show_error)
        self.capture_thread.start()
    
    def stop_capture(self):
        """停止抓包"""
        if self.capture_thread and self.capture_thread.isRunning():
            self.capture_thread.stop()
    
    def on_capture_stopped(self):
        """抓包停止后的处理"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.url_input.setEnabled(True)
        self.save_btn.setEnabled(len(self.all_requests) > 0)
    
    def show_error(self, error_msg):
        """显示错误信息"""
        self.response_display.setText(f"错误: {error_msg}")
    
    def add_request(self, request):
        """添加请求到列表"""
        self.all_requests.append(request)
        
        # 应用过滤
        self.apply_filters()
        
        # 更新抓包数量
        self.count_label.setText(f"抓包数量: {len(self.all_requests)}")
        
        # 自动滚动
        if self.auto_scroll.isChecked():
            self.request_list.scrollToBottom()
    
    def apply_filters(self):
        """应用过滤条件"""
        # 获取过滤条件
        self.filters = {
            'method': self.method_filter.currentText(),
            'url': self.url_filter.text().strip(),
            'status': self.status_filter.text().strip(),
            'content_type': self.content_type_filter.text().strip(),
        }
        
        # 过滤请求
        self.filtered_requests = filter_requests(self.all_requests, self.filters)
        
        # 更新列表显示
        self.update_request_list()
    
    def update_request_list(self):
        """更新请求列表"""
        self.request_list.clear()
        for req in self.filtered_requests:
            summary = get_request_summary(req)
            self.request_list.addItem(summary)
    
    def show_response(self, item):
        """显示选中请求的响应"""
        index = self.request_list.row(item)
        if index >= 0 and index < len(self.filtered_requests):
            request = self.filtered_requests[index]
            
            # 构建响应信息
            response_info = f"请求URL: {request.url}\n"
            response_info += f"请求方法: {request.method}\n"
            response_info += f"请求时间: {request.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n" if hasattr(request, 'created_at') else ""
            response_info += f"状态码: {request.response.status_code}\n"
            response_info += f"响应时间: {request.response.elapsed.total_seconds()}s\n" if hasattr(request.response, 'elapsed') else ""
            response_info += f"内容类型: {request.response.headers.get('Content-Type', 'unknown')}\n"
            response_info += f"内容长度: {request.response.headers.get('Content-Length', 'unknown')}\n"
            
            response_info += "\n" + "=" * 80 + "\n"
            response_info += "请求头:\n"
            for key, value in request.headers.items():
                response_info += f"  {key}: {value}\n"
            
            if request.body:
                response_info += "\n请求体:\n"
                try:
                    body_text = request.body.decode('utf-8', 'ignore')
                    response_info += body_text + "\n"
                except:
                    response_info += "无法解码请求体\n"
            
            response_info += "\n" + "=" * 80 + "\n"
            response_info += "响应头:\n"
            for key, value in request.response.headers.items():
                response_info += f"  {key}: {value}\n"
            
            response_info += "\n" + "=" * 80 + "\n"
            response_info += "响应内容:\n"
            
            # 格式化响应内容
            content_type = request.response.headers.get('Content-Type', '')
            formatted_body = format_response(request.response.body, content_type)
            response_info += formatted_body
            
            # 显示响应信息
            self.response_display.setText(response_info)
    
    def clear_list(self):
        """清空请求列表"""
        self.request_list.clear()
        self.response_display.clear()
        self.all_requests.clear()
        self.filtered_requests.clear()
        self.count_label.setText("抓包数量: 0")
        self.save_btn.setEnabled(False)
    
    def save_data(self):
        """保存抓包数据"""
        if not self.all_requests:
            self.response_display.setText("没有数据可保存")
            return
        
        # 选择保存目录
        save_dir = QFileDialog.getExistingDirectory(self, "选择保存目录", "./captures")
        if not save_dir:
            return
        
        # 选择保存格式
        from PyQt5.QtWidgets import QMessageBox
        msg_box = QMessageBox()
        msg_box.setWindowTitle("选择保存格式")
        msg_box.setText("请选择保存格式:")
        msg_box.addButton(QMessageBox.Ok)
        msg_box.addButton(QMessageBox.Cancel)
        
        # 创建格式选择组合框
        format_combo = QComboBox()
        format_combo.addItems(['JSON', 'TXT'])
        msg_box.layout().addWidget(format_combo, 1, 1)
        
        if msg_box.exec_() == QMessageBox.Ok:
            format = format_combo.currentText().lower()
            
            try:
                filepath = save_requests(self.all_requests, save_dir, format)
                self.response_display.setText(f"数据已保存到: {filepath}")
            except Exception as e:
                self.response_display.setText(f"保存失败: {e}")
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        if self.capture_thread and self.capture_thread.isRunning():
            self.capture_thread.stop()
            self.capture_thread.wait()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NetworkCaptureTool()
    window.show()
    sys.exit(app.exec_())
