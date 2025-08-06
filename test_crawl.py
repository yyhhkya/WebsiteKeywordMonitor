#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试全站爬取功能的演示脚本
"""

import json
from website_keyword_monitor import WebsiteKeywordMonitor

def test_crawl_demo():
    """演示全站爬取功能"""
    print("=== 网站全站爬取功能演示 ===\n")
    
    # 创建测试配置
    test_config = {
        "websites": [
            {
                "name": "测试网站 - 单页模式",
                "url": "https://httpbin.org/html",
                "keywords": ["Herman", "Melville"],
                "check_interval": 60,
                "case_sensitive": False,
                "regex_mode": False,
                "crawl_all_pages": False
            },
            {
                "name": "测试网站 - 全站爬取模式",
                "url": "https://httpbin.org",
                "keywords": ["HTTP", "Request", "Response"],
                "check_interval": 60,
                "case_sensitive": False,
                "regex_mode": False,
                "crawl_all_pages": True,
                "max_pages": 5,
                "max_depth": 2,
                "allowed_domains": ["httpbin.org"],
                "exclude_patterns": [".json", ".xml", "/status/"],
                "include_patterns": []
            }
        ],
        "notifications": {
            "email_enabled": False
        },
        "request_settings": {
            "timeout": 10,
            "user_agent": "Website Monitor Bot 1.0"
        }
    }
    
    # 创建监控器实例
    monitor = WebsiteKeywordMonitor()
    monitor.config = test_config
    
    print("🔍 开始测试...")
    
    # 测试单页模式
    print("\n1. 测试单页模式:")
    print("   网站: https://httpbin.org/html")
    print("   关键字: Herman, Melville")
    
    try:
        result = monitor.monitor_website(test_config["websites"][0])
        if result:
            print("   ✅ 单页模式测试成功 - 发现关键字")
        else:
            print("   ❌ 单页模式测试 - 未发现关键字")
    except Exception as e:
        print(f"   ❌ 单页模式测试失败: {e}")
    
    # 测试全站爬取模式
    print("\n2. 测试全站爬取模式:")
    print("   网站: https://httpbin.org")
    print("   关键字: HTTP, Request, Response")
    print("   最大页面数: 5")
    print("   最大深度: 2")
    
    try:
        result = monitor.monitor_website(test_config["websites"][1])
        if result:
            print("   ✅ 全站爬取测试成功 - 发现关键字")
        else:
            print("   ❌ 全站爬取测试 - 未发现关键字")
    except Exception as e:
        print(f"   ❌ 全站爬取测试失败: {e}")
    
    print("\n=== 测试完成 ===")
    print("\n💡 提示:")
    print("   - 单页模式只检查指定URL的内容")
    print("   - 全站爬取模式会递归爬取网站的多个页面")
    print("   - 可以通过配置文件精确控制爬取行为")
    print("   - 建议在实际使用时设置合理的限制参数")

if __name__ == "__main__":
    test_crawl_demo()