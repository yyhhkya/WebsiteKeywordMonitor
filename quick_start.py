#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速启动脚本 - 网站关键字监控工具
提供简单的命令行接口来快速设置和运行监控
"""

import json
import os
import sys
import subprocess
from website_keyword_monitor import WebsiteKeywordMonitor

def setup_global_keywords():
    """设置全局关键字库"""
    print("=== 全局关键字库设置 ===")
    print("先设置全局关键字库，后续可以为每个网站选择使用哪些关键字\n")
    
    keywords_input = input("请输入全局关键字 (用逗号分隔): ").strip()
    global_keywords = [k.strip() for k in keywords_input.split(",") if k.strip()]
    
    if not global_keywords:
        print("未设置全局关键字，将使用传统模式（每个网站单独设置关键字）")
        return []
    
    print(f"✓ 已设置 {len(global_keywords)} 个全局关键字: {', '.join(global_keywords)}")
    return global_keywords

def select_keywords_for_website(global_keywords, website_name):
    """为网站选择关键字 - 简化版：只使用全局关键字"""
    if not global_keywords:
        # 传统模式：直接输入关键字
        keywords_input = input("关键字 (用逗号分隔): ").strip()
        keywords = [k.strip() for k in keywords_input.split(",") if k.strip()]
        return keywords
    
    # 简化模式：直接使用所有全局关键字
    print(f"\n网站 '{website_name}' 将使用所有全局关键字:")
    for i, keyword in enumerate(global_keywords, 1):
        print(f"  {i}. {keyword}")
    
    return global_keywords.copy()

def quick_setup():
    """快速设置向导"""
    print("=== 网站关键字监控工具 - 快速设置 ===\n")
    
    # 设置全局关键字库
    global_keywords = setup_global_keywords()
    
    websites = []
    
    while True:
        print(f"\n配置第 {len(websites) + 1} 个网站:")
        
        name = input("网站名称: ").strip()
        if not name:
            break
            
        url = input("网站URL: ").strip()
        if not url:
            print("URL不能为空，跳过此网站")
            continue
            
        # 检查全局关键字是否存在
        if not global_keywords:
            print("全局关键字库为空，跳过此网站")
            continue
            
        try:
            interval = int(input("检查间隔 (分钟，默认60): ").strip() or "60")
        except ValueError:
            interval = 60
            
        case_sensitive = input("区分大小写? (y/N): ").strip().lower() == 'y'
        regex_mode = input("使用正则表达式? (y/N): ").strip().lower() == 'y'
        
        # 爬取选项
        crawl_all_pages = input("爬取所有页面? (y/N): ").strip().lower() == 'y'
        
        website = {
            "name": name,
            "url": url,
            "check_interval": interval,
            "case_sensitive": case_sensitive,
            "regex_mode": regex_mode,
            "crawl_all_pages": crawl_all_pages
        }
        
        if crawl_all_pages:
            try:
                max_pages = int(input("最大页面数 (默认50): ").strip() or "50")
            except ValueError:
                max_pages = 50
                
            try:
                max_depth = int(input("最大深度 (默认3): ").strip() or "3")
            except ValueError:
                max_depth = 3
            
            allowed_domains_input = input("允许的域名 (用逗号分隔，默认仅当前域名): ").strip()
            allowed_domains = [d.strip() for d in allowed_domains_input.split(",") if d.strip()] if allowed_domains_input else []
            
            exclude_patterns_input = input("排除URL模式 (用逗号分隔，默认常见排除项): ").strip()
            if exclude_patterns_input:
                exclude_patterns = [p.strip() for p in exclude_patterns_input.split(",") if p.strip()]
            else:
                exclude_patterns = ["/admin", "/login", "/logout", ".pdf", ".jpg", ".png", ".gif"]
            
            include_patterns_input = input("包含URL模式 (用逗号分隔，默认所有): ").strip()
            include_patterns = [p.strip() for p in include_patterns_input.split(",") if p.strip()] if include_patterns_input else []
            
            website.update({
                "max_pages": max_pages,
                "max_depth": max_depth,
                "allowed_domains": allowed_domains,
                "exclude_patterns": exclude_patterns,
                "include_patterns": include_patterns
            })
        
        websites.append(website)
        print(f"✓ 已添加网站: {name}\n")
        
        if input("继续添加网站? (y/N): ").strip().lower() != 'y':
            break
    
    if not websites:
        print("未配置任何网站，退出设置")
        return False
    
    # 邮件通知设置
    print("\n=== 邮件通知设置 (可选) ===")
    enable_email = input("启用邮件通知? (y/N): ").strip().lower() == 'y'
    
    email_config = {"enabled": False}
    if enable_email:
        email_config = {
            "enabled": True,
            "smtp_server": input("SMTP服务器 (默认smtp.gmail.com): ").strip() or "smtp.gmail.com",
            "smtp_port": int(input("SMTP端口 (默认587): ").strip() or "587"),
            "username": input("发送邮箱: ").strip(),
            "password": input("邮箱密码/应用密码: ").strip(),
            "to_emails": [email.strip() for email in input("接收邮箱 (用逗号分隔): ").split(",") if email.strip()]
        }
    
    # 生成配置
    config = {
        "global_keywords": global_keywords,
        "websites": websites,
        "notifications": {
            "email": email_config
        },
        "request_settings": {
            "timeout": 30,
            "headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        }
    }
    
    # 保存配置
    with open("monitor_config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ 配置已保存到 monitor_config.json")
    print(f"✓ 共配置了 {len(websites)} 个网站")
    
    return True

def show_status():
    """显示当前配置状态"""
    if not os.path.exists("monitor_config.json"):
        print("❌ 未找到配置文件，请先运行快速设置")
        return
    
    try:
        with open("monitor_config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        # 显示全局关键字库
        global_keywords = config.get("global_keywords", [])
        if global_keywords:
            print(f"📚 全局关键字库: {', '.join(global_keywords)}")
        
        websites = config.get("websites", [])
        print(f"📊 当前配置状态:")
        print(f"   网站数量: {len(websites)}")
        
        for i, website in enumerate(websites, 1):
            print(f"   {i}. {website['name']} - {website['url']}")
            print(f"      检查间隔: {website['check_interval']} 分钟")
            
            # 显示关键字使用情况
            if global_keywords:
                print(f"      ✓ 使用全局关键字库: {', '.join(global_keywords)}")
            else:
                print(f"      ⚠ 未设置全局关键字库")
        
        email_enabled = config.get("notifications", {}).get("email", {}).get("enabled", False)
        print(f"   邮件通知: {'✓ 已启用' if email_enabled else '❌ 未启用'}")
        
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("网站关键字监控工具 - 统一命令入口")
        print("使用方法:")
        print("  快速启动:")
        print("    python quick_start.py setup    - 快速设置向导")
        print("    python quick_start.py status   - 显示配置状态")
        print("  监控功能:")
        print("    python quick_start.py check    - 执行一次检查")
        print("    python quick_start.py monitor  - 启动持续监控")
        print("  关键字管理:")
        print("    python quick_start.py keywords show     - 显示全局关键字")
        print("    python quick_start.py keywords add      - 添加全局关键字")
        print("    python quick_start.py keywords remove   - 删除全局关键字")
        print("    python quick_start.py keywords update   - 更新网站关键字配置")
        print("    python quick_start.py keywords usage    - 显示关键字使用情况")
        print("  测试功能:")
        print("    python quick_start.py test crawl        - 测试网站爬取")
        print("    python quick_start.py test keywords     - 测试关键字简化")
        return
    
    command = sys.argv[1].lower()
    
    if command == "setup":
        quick_setup()
    elif command == "status":
        show_status()
    elif command == "check":
        # 执行一次检查
        from website_keyword_monitor import WebsiteKeywordMonitor
        monitor = WebsiteKeywordMonitor()
        monitor.run_single_check()
    elif command == "monitor":
        # 启动持续监控
        from website_keyword_monitor import WebsiteKeywordMonitor
        monitor = WebsiteKeywordMonitor()
        monitor.start_monitoring()
    elif command == "keywords":
        # 关键字管理功能
        if len(sys.argv) < 3:
            print("关键字管理命令:")
            print("  python quick_start.py keywords show     - 显示全局关键字")
            print("  python quick_start.py keywords add      - 添加全局关键字")
            print("  python quick_start.py keywords remove   - 删除全局关键字")
            print("  python quick_start.py keywords update   - 更新网站关键字配置")
            print("  python quick_start.py keywords usage    - 显示关键字使用情况")
            return
        
        # 调用keyword_manager的功能
        import keyword_manager
        # 修改sys.argv以传递给keyword_manager
        original_argv = sys.argv[:]
        sys.argv = [sys.argv[0]] + sys.argv[2:]  # 移除'keywords'参数
        keyword_manager.main()
        sys.argv = original_argv  # 恢复原始argv
        
    elif command == "test":
        # 测试功能
        if len(sys.argv) < 3:
            print("测试命令:")
            print("  python quick_start.py test crawl        - 测试网站爬取")
            print("  python quick_start.py test keywords     - 测试关键字简化")
            return
        
        test_type = sys.argv[2].lower()
        if test_type == "crawl":
            # 运行爬取测试
            import subprocess
            subprocess.run([sys.executable, "test_crawl.py"])
        elif test_type == "keywords":
            # 运行关键字测试
            import subprocess
            subprocess.run([sys.executable, "test_simplified_keywords.py"])
        else:
            print(f"未知测试类型: {test_type}")
            print("可用测试: crawl, keywords")
    else:
        print(f"❌ 未知命令: {command}")
        print("使用 'python quick_start.py' 查看可用命令")

if __name__ == "__main__":
    main()