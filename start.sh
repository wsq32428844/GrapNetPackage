#!/bin/bash

# Chrome网络抓包工具启动脚本

set -e

echo "Chrome网络抓包工具"
echo "============================="

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.7或更高版本"
    echo "下载地址: https://www.python.org/downloads/"
    read -p "按Enter键退出..."
    exit 1
fi

# 检查依赖是否安装
echo "检查依赖安装情况..."
missing=()
for package in selenium selenium-wire PyQt5 chromedriver-autoinstaller; do
    if ! python3 -c "import $package" 2>/dev/null; then
        missing+=("$package")
    fi
done

if [ ${#missing[@]} -ne 0 ]; then
    echo "正在安装缺失的依赖库: ${missing[*]}"
    pip3 install -r requirements.txt
fi

# 运行主程序
echo "启动抓包工具..."
python3 main_improved.py
