#!/usr/bin/env python3
"""
演示脚本：展示Chrome网络抓包工具的基本功能
"""

import time
import sys
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
import chromedriver_autoinstaller

# 自动安装ChromeDriver
chromedriver_autoinstaller.install()

def demo_capture():
    """演示抓包功能"""
    print("Chrome网络抓包工具演示")
    print("=" * 60)
    
    # 设置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--headless')  # 无头模式
    
    # 创建WebDriver实例
    print("1. 创建Chrome浏览器实例...")
    driver = webdriver.Chrome(options=chrome_options)
    
    # 访问目标URL
    url = "https://httpbin.org/get"
    print(f"2. 访问URL: {url}")
    driver.get(url)
    
    # 等待页面加载
    print("3. 等待页面加载...")
    time.sleep(2)
    
    # 捕获请求
    print("4. 捕获网络请求...")
    requests = driver.requests
    
    print(f"5. 共捕获 {len(requests)} 个请求")
    
    # 显示请求详情
    print("\n6. 请求详情:")
    print("-" * 60)
    
    for i, req in enumerate(requests):
        if req.response:
            print(f"\n请求 {i+1}:")
            print(f"  方法: {req.method}")
            print(f"  URL: {req.url}")
            print(f"  状态码: {req.response.status_code}")
            # 检查是否有响应时间属性
            if hasattr(req.response, 'elapsed'):
                print(f"  响应时间: {req.response.elapsed.total_seconds()}s")
            else:
                print(f"  响应时间: 无法获取")
            
            # 显示响应内容
            if i == 0:  # 只显示第一个请求的响应内容
                print(f"\n  响应内容:")
                try:
                    content = req.response.body.decode('utf-8')
                    print(f"  {content}")
                except:
                    print("  无法解码响应内容")
    
    # 关闭浏览器
    print("\n7. 关闭浏览器...")
    driver.quit()
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("\n要使用图形界面版本，请运行:")
    print("  python main.py")
    print("  python main_improved.py")

if __name__ == "__main__":
    try:
        demo_capture()
    except Exception as e:
        print(f"演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
