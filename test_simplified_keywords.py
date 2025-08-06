#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试简化后的关键字功能
演示只使用全局关键字的配置方式
"""

import json
import os

def create_simplified_config():
    """创建简化的配置文件示例"""
    
    # 全局关键字库
    global_keywords = ["人工智能", "机器学习", "深度学习", "神经网络", "大数据"]
    
    # 网站配置 - 所有网站都使用全局关键字
    websites = [
        {
            "name": "AI技术博客",
            "url": "https://ai-blog.example.com",
            "check_interval": 60,
            "case_sensitive": False,
            "regex_mode": False,
            "crawl_all_pages": True,
            "max_pages": 50,
            "max_depth": 3,
            "allowed_domains": [],
            "exclude_patterns": ["/admin", "/login", "/logout", ".pdf", ".jpg", ".png", ".gif"],
            "include_patterns": []
        },
        {
            "name": "科技新闻网",
            "url": "https://tech-news.example.com",
            "check_interval": 120,
            "case_sensitive": False,
            "regex_mode": False,
            "crawl_all_pages": False
        },
        {
            "name": "学术论文网站",
            "url": "https://academic.example.com",
            "check_interval": 180,
            "case_sensitive": True,
            "regex_mode": False,
            "crawl_all_pages": True,
            "max_pages": 100,
            "max_depth": 2,
            "allowed_domains": [],
            "exclude_patterns": ["/admin", "/login", "/logout"],
            "include_patterns": []
        }
    ]
    
    # 完整配置
    config = {
        "global_keywords": global_keywords,
        "websites": websites,
        "notifications": {
            "email": {
                "enabled": False
            }
        },
        "request_settings": {
            "timeout": 30,
            "headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        }
    }
    
    return config

def save_config(config, filename="monitor_config.json"):
    """保存配置文件"""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def show_config_summary(config):
    """显示配置摘要"""
    global_keywords = config.get("global_keywords", [])
    websites = config.get("websites", [])
    
    print("📊 简化关键字配置摘要:")
    print(f"📚 全局关键字库 ({len(global_keywords)} 个): {', '.join(global_keywords)}")
    print(f"🌐 配置网站数量: {len(websites)}")
    
    print("\n网站详情:")
    for i, website in enumerate(websites, 1):
        print(f"  {i}. {website['name']}")
        print(f"     URL: {website['url']}")
        print(f"     关键字: 使用全局关键字库 ({', '.join(global_keywords)})")
        print(f"     检查间隔: {website['check_interval']} 分钟")
        print(f"     ✓ 使用全局关键字库")
        print()

def test_keyword_management():
    """测试关键字管理功能"""
    print("=== 简化关键字功能测试 ===\n")
    
    # 创建配置
    config = create_simplified_config()
    
    # 显示配置摘要
    show_config_summary(config)
    
    # 保存配置
    save_config(config)
    print("✓ 配置已保存到 monitor_config.json")
    
    # 演示关键字修改
    print("\n=== 演示全局关键字修改 ===")
    print("原全局关键字:", config["global_keywords"])
    
    # 添加新关键字
    new_keyword = "自然语言处理"
    config["global_keywords"].append(new_keyword)
    print(f"添加关键字 '{new_keyword}' 后:", config["global_keywords"])
    
    print("\n✓ 所有网站将自动使用更新后的全局关键字")
    
    # 保存更新后的配置
    save_config(config)
    print("✓ 更新后的配置已保存")
    
    # 显示最终配置
    print("\n=== 最终配置 ===")
    show_config_summary(config)

def demonstrate_advantages():
    """演示简化方案的优势"""
    print("\n=== 简化关键字方案的优势 ===")
    
    advantages = [
        "🎯 统一管理：所有网站使用相同的关键字，便于统一管理",
        "⚡ 配置简单：无需为每个网站单独选择关键字",
        "🔄 同步更新：修改全局关键字后，所有网站自动同步",
        "📊 一致性强：确保所有网站的监控标准一致",
        "🛠️ 维护方便：只需维护一个关键字库",
        "📈 扩展容易：添加新网站时直接使用全局关键字"
    ]
    
    for advantage in advantages:
        print(f"  {advantage}")
    
    print("\n=== 适用场景 ===")
    scenarios = [
        "🏢 企业品牌监控：所有网站监控相同的品牌关键字",
        "🔬 行业研究：监控特定行业的技术关键词",
        "📰 新闻监控：关注特定主题的新闻报道",
        "🎓 学术研究：跟踪特定领域的研究进展"
    ]
    
    for scenario in scenarios:
        print(f"  {scenario}")

if __name__ == "__main__":
    test_keyword_management()
    demonstrate_advantages()