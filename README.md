# WebsiteKeywordMonitor

> 网站关键字监控工具

自动监控网站关键字变化，支持全站爬取和邮件通知的Python工具。

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-WebsiteKeywordMonitor-black.svg)](https://github.com/yourusername/WebsiteKeywordMonitor)

## 核心功能

- 🔍 **多网站监控** - 同时监控多个网站
- 🔗 **全局关键字** - 统一管理，所有网站共享
- 🕷️ **全站爬取** - 检查所有页面，不遗漏内容
- 📧 **邮件通知** - 发现关键字时自动通知
- ⏰ **定时检查** - 可配置检查间隔

## 快速开始

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **快速设置**
   ```bash
   python quick_start.py setup
   ```

3. **开始监控**
   ```bash
   python quick_start.py monitor
   ```

## 使用方法

### 统一命令入口

所有功能都通过 `quick_start.py` 统一入口使用：

**快速启动**
- `python quick_start.py setup` - 快速设置向导
- `python quick_start.py status` - 显示配置状态

**监控功能**
- `python quick_start.py check` - 执行一次检查
- `python quick_start.py monitor` - 启动持续监控

**关键字管理**
- `python quick_start.py keywords show` - 显示全局关键字
- `python quick_start.py keywords add` - 添加全局关键字
- `python quick_start.py keywords remove` - 删除全局关键字
- `python quick_start.py keywords update` - 更新网站关键字配置
- `python quick_start.py keywords usage` - 显示关键字使用情况

**测试功能**
- `python quick_start.py test crawl` - 测试网站爬取
- `python quick_start.py test keywords` - 测试关键字简化

## 配置说明

### 基本配置
```json
{
  "global_keywords": ["关键字1", "关键字2"],
  "websites": [
    {
      "name": "网站名称",
      "url": "https://example.com",
      "crawl_all_pages": true,
      "max_pages": 50
    }
  ],
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "username": "your_email@gmail.com",
    "password": "your_password",
    "to_email": "recipient@gmail.com"
  },
  "check_interval": 3600
}
```

### 主要参数
- `crawl_all_pages`: 是否爬取所有页面
- `max_pages`: 最大爬取页面数
- `check_interval`: 检查间隔（秒）

## 应用场景

- **企业监控** - 竞争对手动态、产品发布
- **新闻追踪** - 特定话题的新闻报道
- **招聘监控** - 目标公司招聘信息
- **技术跟踪** - 技术更新和新功能
- **价格监控** - 产品价格变化

## 注意事项

1. **合规使用** - 遵守网站robots.txt和使用条款
2. **频率控制** - 设置合理的检查间隔，避免过于频繁
3. **资源管理** - 大型网站建议限制爬取页面数量
4. **邮件配置** - 使用应用专用密码，不要使用账户密码

## 安装

### 从GitHub安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/WebsiteKeywordMonitor.git
cd WebsiteKeywordMonitor

# 安装依赖
pip install -r requirements.txt

# 复制配置文件模板
cp monitor_config.example.json monitor_config.json

# 快速设置
python quick_start.py setup
```

### 直接下载

1. 下载项目文件到本地
2. 安装依赖：`pip install -r requirements.txt`
3. 运行设置：`python quick_start.py setup`

## 文件说明

- `website_keyword_monitor.py` - 主程序文件
- `quick_start.py` - 快速启动脚本和统一命令入口
- `keyword_manager.py` - 关键字管理工具
- `monitor_config.example.json` - 配置文件模板
- `requirements.txt` - 依赖包列表
- `test_crawl.py` - 网站爬取测试
- `test_simplified_keywords.py` - 关键字简化测试

## 故障排除

1. **检查配置**: `python quick_start.py status`
2. **测试单次检查**: `python quick_start.py check`
3. **测试网站爬取**: `python quick_start.py test crawl`
4. **查看关键字配置**: `python quick_start.py keywords show`
5. **查看日志**: 检查 `website_monitor.log` 文件
6. **重新配置**: `python quick_start.py setup`
7. **无法获取网站内容** - 检查网络连接和URL
8. **邮件发送失败** - 检查SMTP设置和密码
9. **关键字未检测到** - 确认关键字拼写
10. **程序崩溃** - 查看日志文件了解错误