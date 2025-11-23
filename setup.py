#!/usr/bin/env python3
"""
安装脚本：用于安装Chrome网络抓包工具
"""

from setuptools import setup, find_packages
import os

# 读取README文件
with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

# 读取requirements.txt
with open('requirements.txt', 'r', encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='chrome-network-capture',
    version='1.0.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='一个基于Python、Selenium和PyQt5的Chrome网络抓包工具',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/chrome-network-capture',
    packages=find_packages(),
    install_requires=requirements,
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: System Administrators',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Software Development :: Testing',
        'Topic :: System :: Networking :: Monitoring',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Operating System :: OS Independent',
        'Environment :: Win32 (MS Windows)',
        'Environment :: X11 Applications',
        'Environment :: MacOS X',
    ],
    python_requires='>=3.7',
    entry_points={
        'console_scripts': [
            'chrome-capture=main:main',
            'chrome-capture-pro=main_improved:main',
        ],
    },
    include_package_data=True,
    package_data={
        '': ['*.md', '*.txt', '*.py'],
    },
    keywords=['chrome', 'network', 'capture', 'selenium', 'pyqt5', 'web', 'debugging'],
    project_urls={
        'Bug Reports': 'https://github.com/yourusername/chrome-network-capture/issues',
        'Source': 'https://github.com/yourusername/chrome-network-capture/',
    },
)
