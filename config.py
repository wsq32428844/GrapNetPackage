#!/usr/bin/env python3
"""
配置文件：定义抓包工具的各种参数
"""

# Chrome浏览器选项
CHROME_OPTIONS = [
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--disable-gpu',
    '--window-size=1920,1080',
    # '--headless',  # 无头模式（不显示浏览器窗口）
]

# 抓包参数
CAPTURE_PARAMS = {
    'page_load_timeout': 10,  # 页面加载超时时间（秒）
    'capture_interval': 1,    # 抓包间隔时间（秒）
    'max_requests': 100,      # 最大抓包数量
}

# UI配置
UI_CONFIG = {
    'window_title': 'Chrome网络抓包工具',
    'window_size': (1200, 800),
    'font_family': 'Arial',
    'font_size': 12,
    'monospace_font': 'Courier New',
    'monospace_size': 11,
}

# 日志配置
LOG_CONFIG = {
    'log_level': 'INFO',
    'log_file': 'capture.log',
    'max_log_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5,
}

# 保存配置
SAVE_CONFIG = {
    'save_enabled': False,
    'save_dir': 'captures',
    'save_format': 'json',  # json或txt
}
