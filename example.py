#!/usr/bin/env python3
"""
示例脚本：使用Chrome网络抓包工具捕获百度首页的网络请求
"""

import subprocess
import time
import os

def main():
    print("Chrome网络抓包工具示例")
    print("=" * 50)
    
    # 检查主程序是否存在
    if not os.path.exists("main.py"):
        print("错误：main.py不存在，请确保在正确的目录下运行")
        return
    
    # 检查依赖是否安装
    try:
        import seleniumwire
        import PyQt5
        import chromedriver_autoinstaller
        print("依赖检查通过")
    except ImportError as e:
        print(f"依赖缺失：{e}")
        print("请先运行：pip install -r requirements.txt")
        return
    
    print("\n使用说明：")
    print("1. 在打开的窗口中输入URL：https://www.baidu.com")
    print("2. 点击'开始抓包'按钮")
    print("3. 等待浏览器打开并加载页面")
    print("4. 抓包完成后，点击请求列表中的任意项查看响应内容")
    print("5. 点击'停止抓包'按钮停止捕获")
    print("\n按Enter键启动工具...")
    input()
    
    # 启动主程序
    try:
        subprocess.run(["python", "main.py"])
    except KeyboardInterrupt:
        print("\n工具已退出")
    except Exception as e:
        print(f"启动失败：{e}")

if __name__ == "__main__":
    main()
