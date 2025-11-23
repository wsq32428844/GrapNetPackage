import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
                             QListWidget, QTextEdit, QPushButton, QLineEdit,
                             QLabel, QWidget, QSplitter)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QFont
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
import chromedriver_autoinstaller

# 自动安装chromedriver
chromedriver_autoinstaller.install()

class CaptureThread(QThread):
    """抓包线程类"""
    new_request = pyqtSignal(object)
    capture_stopped = pyqtSignal()
    
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.is_running = True
        self.driver = None
        
    def run(self):
        """线程运行方法"""
        # 设置Chrome选项
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        
        # 创建WebDriver实例
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            
            # 访问目标URL
            self.driver.get(self.url)
            
            # 等待页面加载
            time.sleep(5)
            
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
                        # 发射新请求信号
                        self.new_request.emit(req)
                
                time.sleep(1)
                
        except Exception as e:
            print(f"抓包线程错误: {e}")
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
        self.setWindowTitle("Chrome网络抓包工具")
        self.setGeometry(100, 100, 1200, 800)
        
        # 初始化变量
        self.capture_thread = None
        self.requests = []
        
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
        self.url_input.setFont(QFont("Arial", 12))
        control_layout.addWidget(self.url_input)
        
        # 开始按钮
        self.start_btn = QPushButton("开始抓包")
        self.start_btn.setFont(QFont("Arial", 12))
        self.start_btn.clicked.connect(self.start_capture)
        control_layout.addWidget(self.start_btn)
        
        # 停止按钮
        self.stop_btn = QPushButton("停止抓包")
        self.stop_btn.setFont(QFont("Arial", 12))
        self.stop_btn.clicked.connect(self.stop_capture)
        self.stop_btn.setEnabled(False)
        control_layout.addWidget(self.stop_btn)
        
        # 清空按钮
        self.clear_btn = QPushButton("清空列表")
        self.clear_btn.setFont(QFont("Arial", 12))
        self.clear_btn.clicked.connect(self.clear_list)
        control_layout.addWidget(self.clear_btn)
        
        # 抓包数量标签
        self.count_label = QLabel("抓包数量: 0")
        self.count_label.setFont(QFont("Arial", 12))
        control_layout.addWidget(self.count_label)
        
        main_layout.addLayout(control_layout)
        
        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 创建请求列表
        self.request_list = QListWidget()
        self.request_list.setFont(QFont("Arial", 11))
        self.request_list.itemClicked.connect(self.show_response)
        splitter.addWidget(self.request_list)
        
        # 创建响应显示区域
        self.response_display = QTextEdit()
        self.response_display.setFont(QFont("Courier New", 11))
        self.response_display.setReadOnly(True)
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
        
        # 禁用开始按钮和URL输入框
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.url_input.setEnabled(False)
        
        # 清空之前的请求
        self.clear_list()
        
        # 创建并启动抓包线程
        self.capture_thread = CaptureThread(url)
        self.capture_thread.new_request.connect(self.add_request)
        self.capture_thread.capture_stopped.connect(self.on_capture_stopped)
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
    
    def add_request(self, request):
        """添加请求到列表"""
        self.requests.append(request)
        
        # 创建列表项
        method = request.method
        url = request.url
        status = request.response.status_code if request.response else ""
        
        item_text = f"{method} {url[:80]}... {status}"
        self.request_list.addItem(item_text)
        
        # 更新抓包数量
        self.count_label.setText(f"抓包数量: {len(self.requests)}")
    
    def show_response(self, item):
        """显示选中请求的响应"""
        index = self.request_list.row(item)
        if index >= 0 and index < len(self.requests):
            request = self.requests[index]
            
            # 构建响应信息
            response_info = f"请求URL: {request.url}\n"
            response_info += f"请求方法: {request.method}\n"
            response_info += f"状态码: {request.response.status_code}\n"
            response_info += f"响应头:\n{request.response.headers}\n"
            response_info += f"响应内容:\n{request.response.body.decode('utf-8', 'ignore')}\n"
            
            # 显示响应信息
            self.response_display.setText(response_info)
    
    def clear_list(self):
        """清空请求列表"""
        self.request_list.clear()
        self.response_display.clear()
        self.requests.clear()
        self.count_label.setText("抓包数量: 0")
    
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
