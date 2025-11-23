#!/usr/bin/env python3
"""
测试脚本：验证抓包工具的基本功能
"""

import subprocess
import time
import os
import sys
import json

def test_requirements():
    """测试依赖是否安装"""
    print("测试依赖安装情况...")
    
    required_packages = [
        'selenium',
        'seleniumwire',
        'PyQt5',
        'chromedriver_autoinstaller',
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"✗ {package} 未安装")
    
    return missing_packages

def test_chromedriver():
    """测试ChromeDriver是否可用"""
    print("\n测试ChromeDriver...")
    
    try:
        import chromedriver_autoinstaller
        chromedriver_path = chromedriver_autoinstaller.install()
        print(f"✓ ChromeDriver 已安装到: {chromedriver_path}")
        return True
    except Exception as e:
        print(f"✗ ChromeDriver 安装失败: {e}")
        return False

def test_selenium():
    """测试Selenium是否可用"""
    print("\n测试Selenium...")
    
    try:
        from seleniumwire import webdriver
        from selenium.webdriver.chrome.options import Options
        
        # 设置无头模式
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        # 创建浏览器实例
        driver = webdriver.Chrome(options=chrome_options)
        
        # 访问测试页面
        driver.get('https://httpbin.org/get')
        
        # 检查标题
        if 'httpbin.org' in driver.title:
            print("✓ Selenium 可以正常访问网页")
        else:
            print("✗ Selenium 无法正常访问网页")
            return False
        
        # 检查请求捕获
        if driver.requests:
            print(f"✓ Selenium Wire 可以捕获请求，共捕获 {len(driver.requests)} 个请求")
        else:
            print("✗ Selenium Wire 无法捕获请求")
            return False
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"✗ Selenium 测试失败: {e}")
        return False

def test_pyqt():
    """测试PyQt是否可用"""
    print("\n测试PyQt5...")
    
    try:
        from PyQt5.QtWidgets import QApplication, QWidget
        from PyQt5.QtCore import Qt
        
        # 创建应用实例
        app = QApplication(sys.argv)
        
        # 创建窗口
        window = QWidget()
        window.setWindowTitle("测试窗口")
        window.setGeometry(100, 100, 200, 100)
        
        # 显示窗口
        window.show()
        
        # 立即关闭
        window.close()
        
        print("✓ PyQt5 可以正常创建窗口")
        return True
        
    except Exception as e:
        print(f"✗ PyQt5 测试失败: {e}")
        return False

def test_utils():
    """测试工具模块"""
    print("\n测试工具模块...")
    
    try:
        from utils import validate_url, format_response, get_request_summary
        
        # 测试URL验证
        test_urls = [
            'https://www.baidu.com',
            'http://example.com',
            'ftp://invalid.com',
            'not a url',
        ]
        
        print("  URL验证测试:")
        for url in test_urls:
            result = validate_url(url)
            status = "✓" if result else "✗"
            print(f"    {status} {url}")
        
        # 测试JSON格式化
        json_data = b'{"name": "test", "value": 123}'
        formatted = format_response(json_data, 'application/json')
        if 'name' in formatted and 'test' in formatted:
            print("  ✓ JSON格式化正常")
        else:
            print("  ✗ JSON格式化失败")
        
        print("✓ 工具模块测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 工具模块测试失败: {e}")
        return False

def test_config():
    """测试配置文件"""
    print("\n测试配置文件...")
    
    try:
        from config import CHROME_OPTIONS, CAPTURE_PARAMS, UI_CONFIG
        
        # 检查配置是否存在
        if CHROME_OPTIONS and isinstance(CHROME_OPTIONS, list):
            print(f"  ✓ Chrome选项配置正常，共 {len(CHROME_OPTIONS)} 个选项")
        else:
            print("  ✗ Chrome选项配置异常")
            return False
        
        if CAPTURE_PARAMS and isinstance(CAPTURE_PARAMS, dict):
            print(f"  ✓ 抓包参数配置正常，包含 {len(CAPTURE_PARAMS)} 个参数")
        else:
            print("  ✗ 抓包参数配置异常")
            return False
        
        if UI_CONFIG and isinstance(UI_CONFIG, dict):
            print(f"  ✓ UI配置正常，包含 {len(UI_CONFIG)} 个配置项")
        else:
            print("  ✗ UI配置异常")
            return False
        
        print("✓ 配置文件测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 配置文件测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("Chrome网络抓包工具 功能测试")
    print("=" * 60)
    
    # 运行所有测试
    tests = [
        ("依赖检查", test_requirements),
        ("ChromeDriver测试", test_chromedriver),
        ("Selenium测试", test_selenium),
        ("PyQt测试", test_pyqt),
        ("工具模块测试", test_utils),
        ("配置文件测试", test_config),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"测试: {test_name}")
        print('-'*60)
        
        if test_name == "依赖检查":
            missing = test_func()
            results.append((test_name, len(missing) == 0, missing))
        else:
            result = test_func()
            results.append((test_name, result, None))
    
    # 显示测试结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result, details in results:
        status = "通过" if result else "失败"
        print(f"{test_name}: {status}")
        
        if not result and details:
            print(f"  详细信息: {details}")
        
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"总计: {passed} 通过, {failed} 失败")
    
    if failed == 0:
        print("✓ 所有测试通过！可以正常使用工具。")
        print("\n使用方法:")
        print("  python main.py          # 基础版")
        print("  python main_improved.py # 改进版")
        print("  python example.py       # 示例脚本")
        return 0
    else:
        print("✗ 部分测试失败，请修复后再使用工具。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
