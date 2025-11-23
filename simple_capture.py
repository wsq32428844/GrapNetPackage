#!/usr/bin/env python3
"""
简单的网络抓包工具
"""

import sys
import time
import json
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QListWidget, QTextEdit,
                             QLineEdit, QLabel, QProgressBar, QMessageBox, 
                             QSplitter, QMenuBar, QMenu, QAction)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup

class CaptureThread(QThread):
    """抓包线程"""
    update_requests = pyqtSignal(list)
    update_status = pyqtSignal(str)
    capture_finished = pyqtSignal()
    
    def __init__(self, url, max_depth=1):
        super().__init__()
        self.url = url
        self.max_depth = max_depth
        self.running = False
        self.session = None
        self.captured_requests = []
        
    def run(self):
        """线程运行"""
        self.running = True
        self.update_status.emit("正在初始化会话...")
        
        try:
            # 创建会话
            self.session = requests.Session()
            retry = Retry(total=3, backoff_factor=0.5)
            adapter = HTTPAdapter(max_retries=retry)
            self.session.mount('http://', adapter)
            self.session.mount('https://', adapter)
            
            # 设置请求头
            self.session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            })
            
            self.update_status.emit("正在访问目标URL...")
            
            # 开始抓包
            self.capture_requests(self.url, depth=0)
            
            # 发送请求列表
            self.update_requests.emit(self.captured_requests)
            self.update_status.emit(f"捕获完成，共 {len(self.captured_requests)} 个请求")
            
        except Exception as e:
            self.update_status.emit(f"错误: {str(e)}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(None, "错误", f"抓包过程中出现错误: {str(e)}")
        finally:
            # 关闭会话
            if self.session:
                self.session.close()
        
        self.running = False
        self.capture_finished.emit()
        
    def capture_requests(self, url, depth=0):
        """捕获请求"""
        if depth > self.max_depth:
            return
            
        if not self.is_valid_url(url):
            return
            
        # 检查是否已经捕获过该URL
        for req in self.captured_requests:
            if req['url'] == url:
                return
                
        try:
            self.update_status.emit(f"正在访问: {url}")
            
            # 发送请求
            response = self.session.get(url, timeout=10)
            
            # 记录请求
            request_info = {
                'url': url,
                'method': 'GET',
                'status_code': response.status_code,
                'request_headers': dict(response.request.headers),
                'response_headers': dict(response.headers),
                'content': response.text,
                'content_length': len(response.content),
                'content_type': response.headers.get('Content-Type', 'unknown'),
                'elapsed': response.elapsed.total_seconds(),
                'depth': depth
            }
            
            self.captured_requests.append(request_info)
            
            # 如果是HTML页面，提取链接并递归抓包
            if 'text/html' in response.headers.get('Content-Type', '') and depth < self.max_depth:
                self.update_status.emit(f"正在解析页面链接: {url}")
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 提取所有链接
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    full_url = urljoin(url, href)
                    
                    # 只抓取同一域名下的链接
                    if self.is_same_domain(url, full_url):
                        self.capture_requests(full_url, depth + 1)
                        
        except Exception as e:
            self.update_status.emit(f"访问 {url} 失败: {str(e)}")
            
    def is_valid_url(self, url):
        """检查URL是否有效"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
            
    def is_same_domain(self, base_url, target_url):
        """检查是否为同一域名"""
        try:
            base = urlparse(base_url)
            target = urlparse(target_url)
            return base.netloc == target.netloc
        except:
            return False

class SimpleCaptureGUI(QMainWindow):
    """简单的抓包GUI"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.capture_thread = None
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("简单网络抓包工具")
        self.setGeometry(100, 100, 1200, 800)
        
        # 创建菜单栏
        menubar = self.menuBar()
        file_menu = menubar.addMenu("文件")
        help_menu = menubar.addMenu("帮助")
        
        # 文件菜单
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 帮助菜单
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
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
        
        self.depth_label = QLabel("深度:")
        self.depth_input = QLineEdit()
        self.depth_input.setText("1")
        self.depth_input.setFixedWidth(50)
        
        self.start_button = QPushButton("开始抓包")
        self.start_button.clicked.connect(self.start_capture)
        
        self.clear_button = QPushButton("清空")
        self.clear_button.clicked.connect(self.clear_all)
        
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)
        url_layout.addWidget(self.depth_label)
        url_layout.addWidget(self.depth_input)
        url_layout.addWidget(self.start_button)
        url_layout.addWidget(self.clear_button)
        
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
        splitter = QSplitter(Qt.Horizontal)
        
        # 请求列表
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        self.request_list = QListWidget()
        self.request_list.itemClicked.connect(self.show_request_details)
        left_layout.addWidget(QLabel("抓包请求列表:"))
        left_layout.addWidget(self.request_list)
        left_widget.setLayout(left_layout)
        
        # 响应内容
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        # 响应内容标签页
        self.response_text = QTextEdit()
        self.response_text.setReadOnly(True)
        
        right_layout.addWidget(QLabel("响应内容:"))
        right_layout.addWidget(self.response_text)
        right_widget.setLayout(right_layout)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        # 添加到主布局
        main_layout.addLayout(url_layout)
        main_layout.addLayout(status_layout)
        main_layout.addWidget(splitter)
        
        central_widget.setLayout(main_layout)
        
    def start_capture(self):
        """开始抓包"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "警告", "请输入目标URL")
            return
            
        try:
            max_depth = int(self.depth_input.text().strip())
        except ValueError:
            QMessageBox.warning(self, "警告", "深度必须是整数")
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
        self.capture_thread = CaptureThread(url, max_depth)
        self.capture_thread.update_requests.connect(self.update_request_list)
        self.capture_thread.update_status.connect(self.update_status)
        self.capture_thread.capture_finished.connect(self.capture_finished)
        self.capture_thread.start()
        
    def update_request_list(self, requests):
        """更新请求列表"""
        self.request_list.clear()
        for i, req in enumerate(requests):
            item_text = f"{i+1}. {req['method']} {req['url'][:60]}... (状态: {req['status_code']}, 深度: {req['depth']})"
            self.request_list.addItem(item_text)
            # 存储请求对象
            self.request_list.item(i).setData(Qt.UserRole, req)
            
        # 更新状态
        self.status_text.setText(f"已捕获 {len(requests)} 个请求")
        self.status_text.setStyleSheet("color: green;")
        
    def show_request_details(self, item):
        """显示请求详情"""
        req = item.data(Qt.UserRole)
        if not req:
            return
            
        # 构建响应内容
        details = []
        details.append("=" * 80)
        details.append(f"请求URL: {req['url']}")
        details.append(f"请求方法: {req['method']}")
        details.append(f"状态码: {req['status_code']}")
        details.append(f"响应时间: {req['elapsed']:.2f}s")
        details.append(f"内容长度: {req['content_length']} bytes")
        details.append(f"内容类型: {req['content_type']}")
        details.append(f"深度: {req['depth']}")
        details.append("-" * 80)
        details.append("请求头:")
        for key, value in req['request_headers'].items():
            details.append(f"  {key}: {value}")
        details.append("-" * 80)
        details.append("响应头:")
        for key, value in req['response_headers'].items():
            details.append(f"  {key}: {value}")
        details.append("-" * 80)
        
        # 添加响应内容
        details.append("响应内容:")
        details.append("-" * 80)
        
        # 根据内容类型格式化显示
        if 'application/json' in req['content_type']:
            try:
                json_data = json.loads(req['content'])
                formatted_content = json.dumps(json_data, indent=2, ensure_ascii=False)
                details.append(formatted_content)
            except:
                details.append(req['content'])
        elif 'text/html' in req['content_type']:
            # 只显示HTML的前1000个字符
            if len(req['content']) > 1000:
                details.append(req['content'][:1000] + "...")
                details.append("\n(内容过长，只显示前1000个字符)")
            else:
                details.append(req['content'])
        else:
            # 其他类型显示前500个字符
            if len(req['content']) > 500:
                details.append(req['content'][:500] + "...")
                details.append("\n(内容过长，只显示前500个字符)")
            else:
                details.append(req['content'])
        
        details.append("=" * 80)
        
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
            
    def clear_all(self):
        """清空所有内容"""
        self.request_list.clear()
        self.response_text.clear()
        self.status_text.setText("准备就绪")
        self.status_text.setStyleSheet("color: blue;")
        
    def show_about(self):
        """显示关于信息"""
        QMessageBox.about(self, "关于", "简单网络抓包工具\n\n使用Python和PyQt5开发的网络抓包工具，可以捕获指定URL的网络请求和响应。")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = SimpleCaptureGUI()
    window.show()
    
    sys.exit(app.exec_())
