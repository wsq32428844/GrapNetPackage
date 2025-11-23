@echo off
chcp 65001 >nul
echo Chrome网络抓包工具
 echo =============================

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python 3.7或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检查依赖是否安装
echo 检查依赖安装情况...
pip list | findstr "selenium selenium-wire PyQt5 chromedriver-autoinstaller" >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装依赖库...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo 错误: 依赖安装失败
        pause
        exit /b 1
    )
)

REM 运行主程序
echo 启动抓包工具...
python main_improved.py

pause
