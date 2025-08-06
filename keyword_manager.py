#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
关键字管理工具
用于管理全局关键字库和网站关键字配置
"""

import json
import os
import sys

def load_config():
    """加载配置文件"""
    if not os.path.exists("monitor_config.json"):
        print("❌ 配置文件不存在，请先运行 python quick_start.py setup")
        return None
    
    with open("monitor_config.json", "r", encoding="utf-8") as f:
        return json.load(f)

def save_config(config):
    """保存配置文件"""
    with open("monitor_config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def show_global_keywords():
    """显示全局关键字库"""
    config = load_config()
    if not config:
        return
    
    global_keywords = config.get("global_keywords", [])
    if not global_keywords:
        print("📚 全局关键字库为空")
        return
    
    print("📚 全局关键字库:")
    for i, keyword in enumerate(global_keywords, 1):
        print(f"  {i}. {keyword}")

def add_global_keyword():
    """添加全局关键字"""
    config = load_config()
    if not config:
        return
    
    global_keywords = config.get("global_keywords", [])
    
    keyword = input("请输入要添加的关键字: ").strip()
    if not keyword:
        print("❌ 关键字不能为空")
        return
    
    if keyword in global_keywords:
        print(f"❌ 关键字 '{keyword}' 已存在")
        return
    
    global_keywords.append(keyword)
    config["global_keywords"] = global_keywords
    save_config(config)
    
    print(f"✓ 已添加关键字: {keyword}")

def remove_global_keyword():
    """删除全局关键字"""
    config = load_config()
    if not config:
        return
    
    global_keywords = config.get("global_keywords", [])
    if not global_keywords:
        print("📚 全局关键字库为空")
        return
    
    show_global_keywords()
    
    try:
        index = int(input("请输入要删除的关键字序号: ")) - 1
        if 0 <= index < len(global_keywords):
            removed_keyword = global_keywords.pop(index)
            config["global_keywords"] = global_keywords
            
            # 提示影响范围
            websites = config.get("websites", [])
            if websites:
                print(f"⚠️  警告: 删除关键字 '{removed_keyword}' 将影响所有 {len(websites)} 个网站")
                confirm = input("是否继续删除? (y/N): ").strip().lower()
                if confirm != 'y':
                    global_keywords.insert(index, removed_keyword)  # 恢复
                    print("❌ 已取消删除")
                    return
            
            save_config(config)
            print(f"✓ 已删除关键字: {removed_keyword}")
        else:
            print("❌ 无效的序号")
    except ValueError:
        print("❌ 请输入有效的数字")

def update_website_keywords():
    """更新网站关键字 - 简化版（现在所有网站都使用全局关键字）"""
    config = load_config()
    if not config:
        return
    
    websites = config.get("websites", [])
    if not websites:
        print("❌ 没有配置的网站")
        return
    
    global_keywords = config.get("global_keywords", [])
    
    if not global_keywords:
        print("❌ 全局关键字库为空，请先添加全局关键字")
        return
    
    print("📊 当前配置:")
    print(f"全局关键字库: {', '.join(global_keywords)}")
    print(f"所有网站都将使用这些关键字")
    
    print("\n📊 当前网站列表:")
    for i, website in enumerate(websites, 1):
        print(f"  {i}. {website['name']} - {website['url']}")
    
    print("\n✓ 所有网站已配置为使用全局关键字库")
    print("如需修改关键字，请使用以下命令:")
    print("  python keyword_manager.py add     - 添加关键字")
    print("  python keyword_manager.py remove  - 删除关键字")

def show_keyword_usage():
    """显示关键字使用情况 - 简化版"""
    config = load_config()
    if not config:
        return
    
    global_keywords = config.get("global_keywords", [])
    websites = config.get("websites", [])
    
    print("📊 关键字使用分析:")
    
    if not global_keywords:
        print("❌ 未设置全局关键字库")
        return
    
    print(f"全局关键字库: {', '.join(global_keywords)}")
    
    print(f"\n✓ 配置的网站 ({len(websites)} 个):")
    if websites:
        for website in websites:
            print(f"  - {website['name']} ({website['url']})")
    else:
        print("  (无)")
    
    print(f"\n📈 统计:")
    print(f"  全局关键字数量: {len(global_keywords)}")
    print(f"  配置的网站数量: {len(websites)}")
    print(f"  所有网站都使用全局关键字库")

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("=== 关键字管理工具 ===\n")
        print("使用方法:")
        print("  python keyword_manager.py show      - 显示全局关键字库")
        print("  python keyword_manager.py add       - 添加全局关键字")
        print("  python keyword_manager.py remove    - 删除全局关键字")
        print("  python keyword_manager.py update    - 更新网站关键字")
        print("  python keyword_manager.py usage     - 显示关键字使用情况")
        return
    
    command = sys.argv[1].lower()
    
    if command == "show":
        show_global_keywords()
    elif command == "add":
        add_global_keyword()
    elif command == "remove":
        remove_global_keyword()
    elif command == "update":
        update_website_keywords()
    elif command == "usage":
        show_keyword_usage()
    else:
        print(f"❌ 未知命令: {command}")
        print("可用命令: show, add, remove, update, usage")

if __name__ == "__main__":
    main()