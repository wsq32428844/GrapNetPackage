#!/usr/bin/env python3
"""
工具模块：提供各种辅助功能
"""

import json
import re
import os
from datetime import datetime


def format_response(body, content_type=None):
    """
    格式化响应内容
    :param body: 响应体
    :param content_type: 内容类型
    :return: 格式化后的响应内容
    """
    try:
        if not body:
            return "空响应"
            
        # 尝试解码为字符串
        text = body.decode('utf-8', 'ignore')
        
        # 如果是JSON，尝试格式化
        if content_type and 'json' in content_type.lower():
            try:
                data = json.loads(text)
                return json.dumps(data, indent=2, ensure_ascii=False)
            except (json.JSONDecodeError, ValueError):
                pass
                
        # 如果是HTML，尝试格式化
        if content_type and 'html' in content_type.lower():
            return format_html(text)
            
        # 其他文本类型直接返回
        return text
        
    except Exception as e:
        return f"格式化失败：{e}"


def format_html(html):
    """
    简单格式化HTML
    :param html: HTML文本
    :return: 格式化后的HTML
    """
    # 简单的HTML格式化（仅用于展示）
    html = re.sub(r'\n\s+', '\n', html)
    html = re.sub(r'\s+', ' ', html)
    html = re.sub(r'>\s+<', '><', html)
    return html


def filter_requests(requests, filters):
    """
    过滤请求
    :param requests: 请求列表
    :param filters: 过滤条件
    :return: 过滤后的请求列表
    """
    filtered = []
    
    for req in requests:
        match = True
        
        # 方法过滤
        if 'method' in filters and filters['method']:
            if req.method.upper() != filters['method'].upper():
                match = False
                
        # URL过滤
        if 'url' in filters and filters['url']:
            if filters['url'] not in req.url:
                match = False
                
        # 状态码过滤
        if 'status' in filters and filters['status']:
            if req.response and str(req.response.status_code) != str(filters['status']):
                match = False
                
        # 内容类型过滤
        if 'content_type' in filters and filters['content_type']:
            if req.response and 'Content-Type' in req.response.headers:
                if filters['content_type'] not in req.response.headers['Content-Type']:
                    match = False
                
        if match:
            filtered.append(req)
            
    return filtered


def save_requests(requests, save_dir='captures', format='json'):
    """
    保存请求到文件
    :param requests: 请求列表
    :param save_dir: 保存目录
    :param format: 保存格式
    :return: 保存的文件路径
    """
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        
    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"capture_{timestamp}.{format}"
    filepath = os.path.join(save_dir, filename)
    
    try:
        if format == 'json':
            data = []
            for req in requests:
                req_data = {
                    'url': req.url,
                    'method': req.method,
                    'headers': dict(req.headers),
                    'params': dict(req.params) if hasattr(req, 'params') else {},
                    'body': req.body.decode('utf-8', 'ignore') if req.body else '',
                    'response': {
                        'status_code': req.response.status_code,
                        'headers': dict(req.response.headers),
                        'body': req.response.body.decode('utf-8', 'ignore') if req.response.body else '',
                    } if req.response else None,
                    'timestamp': req.created_at.isoformat() if hasattr(req, 'created_at') else '',
                }
                data.append(req_data)
                
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        elif format == 'txt':
            with open(filepath, 'w', encoding='utf-8') as f:
                for i, req in enumerate(requests):
                    f.write(f"=" * 80 + f"\n")
                    f.write(f"请求 {i+1}: {req.method} {req.url}\n")
                    f.write(f"=" * 80 + f"\n")
                    f.write(f"请求头:\n{req.headers}\n")
                    if req.body:
                        f.write(f"请求体:\n{req.body.decode('utf-8', 'ignore')}\n")
                    if req.response:
                        f.write(f"\n响应状态: {req.response.status_code}\n")
                        f.write(f"响应头:\n{req.response.headers}\n")
                        if req.response.body:
                            f.write(f"响应体:\n{req.response.body.decode('utf-8', 'ignore')}\n")
                        f.write(f"\n" + "=" * 80 + f"\n")
                        
        return filepath
        
    except Exception as e:
        raise Exception(f"保存失败：{e}")


def get_request_summary(request):
    """
    获取请求摘要
    :param request: 请求对象
    :return: 请求摘要字符串
    """
    method = request.method
    url = request.url[:80] + "..." if len(request.url) > 80 else request.url
    status = request.response.status_code if request.response else ""
    
    return f"{method} {url} {status}"


def validate_url(url):
    """
    验证URL格式
    :param url: URL字符串
    :return: 验证结果
    """
    url_pattern = re.compile(
        r'^(?:http|https)://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
    return re.match(url_pattern, url) is not None


def get_content_type(response):
    """
    获取响应内容类型
    :param response: 响应对象
    :return: 内容类型
    """
    if response and 'Content-Type' in response.headers:
        return response.headers['Content-Type']
    return 'unknown'
