#!/usr/bin/env python3
"""
简单的GUI演示：展示Chrome网络抓包工具的基本功能
"""

import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QListWidget, QTextEdit,
                             QLineEdit, QLabel, QProgressBar, QMessageBox)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
import chromedriver_autoinstaller

# 自动安装ChromeDriver
chromedriver_autoinstaller.install()

class CaptureThread(QThread):
    """抓包线程"""
    update_requests = pyqtSignal(list)
    update_status = pyqtSignal(str)
    capture_finished = pyqtSignal()
    
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.running = False
        
    def run(self):
        """线程运行"""
        self.running = True
        self.update_status.emit("正在初始化浏览器...")
        
        driver = None
        try:
            # 设置Chrome选项
            chrome_options = Options()
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--headless')  # 无头模式
            chrome_options.add_argument('--ignore-certificate-errors')
            chrome_options.add_argument('--ignore-ssl-errors')
            
            # 创建WebDriver实例
            driver = webdriver.Chrome(options=chrome_options)
            self.update_status.emit("浏览器已初始化，正在访问URL...")
            
            # 访问目标URL
            driver.get(self.url)
            
            # 等待页面加载
            time.sleep(3)
            
            # 捕获请求
            self.update_status.emit("正在捕获网络请求...")
            requests = driver.requests
            
            # 过滤有响应的请求
            valid_requests = []
            for req in requests:
                if req.response:
                    valid_requests.append(req)
            
            # 发送请求列表
            self.update_requests.emit(valid_requests)
            self.update_status.emit(f"捕获完成，共 {len(valid_requests)} 个请求")
            
        except Exception as e:
            self.update_status.emit(f"错误: {str(e)}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(None, "错误", f"抓包过程中出现错误: {str(e)}")
        finally:
            # 确保浏览器关闭
            if driver:
                try:
                    driver.quit()
                except Exception as e:
                    print(f"关闭浏览器时出错: {str(e)}")
        
        self.running = False
        self.capture_finished.emit()

class SimpleCaptureGUI(QMainWindow):
    """简单的抓包GUI"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.capture_thread = None
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("Chrome网络抓包工具 - 简单演示")
        self.setGeometry(100, 100, 1000, 700)
        
        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout()
        
        # URL输入区域
        url_layout = QHBoxLayout()
        url_label = QLabel("目标URL:")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("请输入要访问的URL，例如: https://httpbin.org/get")
        self.url_input.setText("https://httpbin.org/get")
        self.start_button = QPushButton("开始抓包")
        self.start_button.clicked.connect(self.start_capture)
        
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)
        url_layout.addWidget(self.start_button)
        
        # 状态区域
        status_layout = QHBoxLayout()
        status_label = QLabel("状态:")
        self.status_text = QLabel("准备就绪")
        self.status_text.setStyleSheet("color: blue;")
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(0)
        self.progress_bar.setVisible(False)
        
        status_layout.addWidget(status_label)
        status_layout.addWidget(self.status_text)
        status_layout.addWidget(self.progress_bar)
        
        # 抓包数据区域
        data_layout = QHBoxLayout()
        
        # 请求列表
        left_layout = QVBoxLayout()
        self.request_list = QListWidget()
        self.request_list.itemClicked.connect(self.show_request_details)
        left_layout.addWidget(QLabel("抓包请求列表:"))
        left_layout.addWidget(self.request_list)
        
        # 响应内容
        right_layout = QVBoxLayout()
        self.response_text = QTextEdit()
        self.response_text.setReadOnly(True)
        right_layout.addWidget(QLabel("响应内容:"))
        right_layout.addWidget(self.response_text)
        
        data_layout.addLayout(left_layout, 1)
        data_layout.addLayout(right_layout, 2)
        
        # 添加到主布局
        main_layout.addLayout(url_layout)
        main_layout.addLayout(status_layout)
        main_layout.addLayout(data_layout)
        
        central_widget.setLayout(main_layout)
        
    def start_capture(self):
        """开始抓包"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "警告", "请输入目标URL")
            return
        
        # 检查是否正在抓包
        if self.capture_thread and self.capture_thread.running:
            QMessageBox.warning(self, "警告", "正在抓包中，请稍候...")
            return
        
        # 初始化
        self.request_list.clear()
        self.response_text.clear()
        self.start_button.setEnabled(False)
        self.start_button.setText("抓包中...")
        self.status_text.setText("正在初始化...")
        self.status_text.setStyleSheet("color: orange;")
        self.progress_bar.setVisible(True)
        
        # 创建并启动抓包线程
        self.capture_thread = CaptureThread(url)
        self.capture_thread.update_requests.connect(self.update_request_list)
        self.capture_thread.update_status.connect(self.update_status)
        self.capture_thread.capture_finished.connect(self.capture_finished)
        self.capture_thread.start()
        
    def update_request_list(self, requests):
        """更新请求列表"""
        self.request_list.clear()
        for i, req in enumerate(requests):
            item_text = f"{i+1}. {req.method} {req.url[:50]}... (状态: {req.response.status_code})"
            self.request_list.addItem(item_text)
            # 存储请求对象
            self.request_list.item(i).setData(Qt.UserRole, req)
            
        # 更新状态
        self.status_text.setText(f"已捕获 {len(requests)} 个请求")
        self.status_text.setStyleSheet("color: green;")
        
    def show_request_details(self, item):
        """显示请求详情"""
        req = item.data(Qt.UserRole)
        if not req or not req.response:
            return
        
        # 构建响应内容
        details = []
        details.append("=" * 60)
        details.append(f"请求URL: {req.url}")
        details.append(f"请求方法: {req.method}")
        details.append(f"状态码: {req.response.status_code}")
        details.append("-" * 60)
        details.append("请求头:")
        for key, value in req.headers.items():
            details.append(f"  {key}: {value}")
        details.append("-" * 60)
        details.append("响应头:")
        for key, value in req.response.headers.items():
            details.append(f"  {key}: {value}")
        details.append("-" * 60)
        
        # 添加响应内容
        try:
            content = req.response.body.decode('utf-8')
            details.append("响应内容:")
            details.append(content)
        except Exception as e:
            details.append(f"响应内容: 无法解码 ({str(e)})")
        
        details.append("=" * 60)
        
        # 显示到文本框
        self.response_text.setPlainText('\n'.join(details))
        
    def update_status(self, status):
        """更新状态"""
        self.status_text.setText(status)
        
    def capture_finished(self):
        """抓包完成"""
        self.start_button.setEnabled(True)
        self.start_button.setText("开始抓包")
        self.progress_bar.setVisible(False)
        
        # 如果没有捕获到请求
        if self.request_list.count() == 0:
            self.status_text.setText("未捕获到任何请求")
            self.status_text.setStyleSheet("color: red;")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用程序图标
    # app.setWindowIcon(QIcon('icon.png'))
    
    # 创建主窗口
    window = SimpleCaptureGUI()
    window.show()
    
    sys.exit(app.exec_())
