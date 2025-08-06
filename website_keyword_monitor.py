#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网站关键字监控工具
自动检查指定网站是否包含特定关键字
"""

import requests
import time
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional, Set
from urllib.parse import urljoin, urlparse, urlunparse
import re
from bs4 import BeautifulSoup
import schedule
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from collections import deque
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

class WebsiteKeywordMonitor:
    def __init__(self, config_file: str = "monitor_config.json"):
        """
        初始化监控器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = self.load_config()
        self.setup_logging()
        
    def setup_logging(self):
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('website_monitor.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def load_config(self) -> Dict:
        """加载配置文件"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # 创建默认配置
            default_config = {
                "websites": [
                    {
                        "name": "示例网站",
                        "url": "https://example.com",
                        "keywords": ["关键字1", "关键字2"],
                        "check_interval": 60,  # 检查间隔（分钟）
                        "case_sensitive": False,
                        "regex_mode": False,
                        "crawl_all_pages": True,  # 是否爬取所有页面
                        "max_pages": 50,  # 最大爬取页面数
                        "max_depth": 3,  # 最大爬取深度
                        "allowed_domains": [],  # 允许的域名（空表示仅当前域名）
                        "exclude_patterns": ["/admin", "/login", "logout", ".pdf", ".jpg", ".png"],  # 排除的URL模式
                        "include_patterns": []  # 包含的URL模式（空表示所有）
                    }
                ],
                "notifications": {
                    "email": {
                        "enabled": False,
                        "smtp_server": "smtp.gmail.com",
                        "smtp_port": 587,
                        "username": "your_email@gmail.com",
                        "password": "your_password",
                        "to_emails": ["recipient@example.com"]
                    }
                },
                "request_settings": {
                    "timeout": 30,
                    "headers": {
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    }
                }
            }
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config: Dict):
        """保存配置文件"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def normalize_url(self, url: str, base_url: str) -> str:
        """
        标准化URL
        
        Args:
            url: 原始URL
            base_url: 基础URL
            
        Returns:
            标准化后的URL
        """
        # 处理相对URL
        full_url = urljoin(base_url, url)
        
        # 解析URL并移除fragment
        parsed = urlparse(full_url)
        normalized = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            parsed.query,
            ''  # 移除fragment
        ))
        
        return normalized
    
    def is_valid_url(self, url: str, base_domain: str, allowed_domains: List[str], 
                     exclude_patterns: List[str], include_patterns: List[str]) -> bool:
        """
        检查URL是否有效且应该被爬取
        
        Args:
            url: 要检查的URL
            base_domain: 基础域名
            allowed_domains: 允许的域名列表
            exclude_patterns: 排除的URL模式
            include_patterns: 包含的URL模式
            
        Returns:
            是否应该爬取此URL
        """
        try:
            parsed = urlparse(url)
            
            # 检查协议
            if parsed.scheme not in ['http', 'https']:
                return False
            
            # 检查域名
            if not allowed_domains:
                # 如果没有指定允许的域名，只允许基础域名
                if parsed.netloc != base_domain:
                    return False
            else:
                # 检查是否在允许的域名列表中
                if parsed.netloc not in allowed_domains and base_domain not in allowed_domains:
                    return False
            
            # 检查排除模式
            for pattern in exclude_patterns:
                if pattern.lower() in url.lower():
                    return False
            
            # 检查包含模式
            if include_patterns:
                found_include = False
                for pattern in include_patterns:
                    if pattern.lower() in url.lower():
                        found_include = True
                        break
                if not found_include:
                    return False
            
            return True
            
        except Exception:
            return False
    
    def extract_links(self, html_content: str, base_url: str) -> Set[str]:
        """
        从HTML内容中提取链接
        
        Args:
            html_content: HTML内容
            base_url: 基础URL
            
        Returns:
            链接集合
        """
        links = set()
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 提取所有链接
            for link in soup.find_all('a', href=True):
                href = link['href'].strip()
                if href and not href.startswith('#') and not href.startswith('mailto:') and not href.startswith('tel:'):
                    full_url = self.normalize_url(href, base_url)
                    links.add(full_url)
            
        except Exception as e:
            self.logger.error(f"提取链接失败: {e}")
        
        return links
    
    def crawl_website(self, start_url: str, max_pages: int = 50, max_depth: int = 3,
                     allowed_domains: List[str] = None, exclude_patterns: List[str] = None,
                     include_patterns: List[str] = None) -> Dict[str, str]:
        """
        爬取网站的所有页面
        
        Args:
            start_url: 起始URL
            max_pages: 最大爬取页面数
            max_depth: 最大爬取深度
            allowed_domains: 允许的域名列表
            exclude_patterns: 排除的URL模式
            include_patterns: 包含的URL模式
            
        Returns:
            URL到内容的映射字典
        """
        if allowed_domains is None:
            allowed_domains = []
        if exclude_patterns is None:
            exclude_patterns = []
        if include_patterns is None:
            include_patterns = []
        
        base_domain = urlparse(start_url).netloc
        visited_urls = set()
        url_contents = {}
        
        # 使用队列进行广度优先搜索
        url_queue = deque([(start_url, 0)])  # (url, depth)
        
        self.logger.info(f"开始爬取网站: {start_url}")
        self.logger.info(f"最大页面数: {max_pages}, 最大深度: {max_depth}")
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            while url_queue and len(visited_urls) < max_pages:
                # 批量处理URL
                batch_size = min(5, len(url_queue), max_pages - len(visited_urls))
                current_batch = []
                
                for _ in range(batch_size):
                    if url_queue:
                        current_batch.append(url_queue.popleft())
                
                # 提交任务
                future_to_url = {}
                for url, depth in current_batch:
                    if url not in visited_urls and depth <= max_depth:
                        if self.is_valid_url(url, base_domain, allowed_domains, exclude_patterns, include_patterns):
                            visited_urls.add(url)
                            future = executor.submit(self.fetch_website_content, url)
                            future_to_url[future] = (url, depth)
                
                # 处理结果
                for future in as_completed(future_to_url):
                    url, depth = future_to_url[future]
                    try:
                        content = future.result()
                        if content:
                            url_contents[url] = content
                            self.logger.info(f"已爬取: {url} (深度: {depth})")
                            
                            # 如果还没达到最大深度，提取新链接
                            if depth < max_depth:
                                try:
                                    response = requests.get(url, 
                                                          headers=self.config.get("request_settings", {}).get("headers", {}),
                                                          timeout=self.config.get("request_settings", {}).get("timeout", 30))
                                    if response.status_code == 200:
                                        new_links = self.extract_links(response.text, url)
                                        for link in new_links:
                                            if link not in visited_urls and len(visited_urls) < max_pages:
                                                url_queue.append((link, depth + 1))
                                except Exception as e:
                                    self.logger.error(f"提取链接失败 {url}: {e}")
                        else:
                            self.logger.warning(f"无法获取内容: {url}")
                    except Exception as e:
                        self.logger.error(f"处理URL失败 {url}: {e}")
        
        self.logger.info(f"爬取完成，共获取 {len(url_contents)} 个页面")
        return url_contents

    def fetch_website_content(self, url: str) -> Optional[str]:
        """
        获取网站内容
        
        Args:
            url: 网站URL
            
        Returns:
            网站文本内容，失败返回None
        """
        try:
            headers = self.config.get("request_settings", {}).get("headers", {})
            timeout = self.config.get("request_settings", {}).get("timeout", 30)
            
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            
            # 使用BeautifulSoup解析HTML并提取文本
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 移除脚本和样式元素
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 获取文本内容
            text = soup.get_text()
            
            # 清理文本
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except requests.RequestException as e:
            self.logger.error(f"获取网站内容失败 {url}: {e}")
            return None
        except Exception as e:
            self.logger.error(f"解析网站内容失败 {url}: {e}")
            return None
    
    def check_keywords(self, content: str, keywords: List[str], 
                      case_sensitive: bool = False, regex_mode: bool = False) -> List[str]:
        """
        检查内容中是否包含关键字
        
        Args:
            content: 网站内容
            keywords: 关键字列表
            case_sensitive: 是否区分大小写
            regex_mode: 是否使用正则表达式模式
            
        Returns:
            找到的关键字列表
        """
        found_keywords = []
        
        if not case_sensitive:
            content = content.lower()
        
        for keyword in keywords:
            search_keyword = keyword if case_sensitive else keyword.lower()
            
            if regex_mode:
                try:
                    if re.search(search_keyword, content):
                        found_keywords.append(keyword)
                except re.error as e:
                    self.logger.error(f"正则表达式错误 '{keyword}': {e}")
            else:
                if search_keyword in content:
                    found_keywords.append(keyword)
        
        return found_keywords
    
    def send_notification(self, website_name: str, url: str, found_keywords: List[str]):
        """发送通知"""
        message = f"在网站 '{website_name}' ({url}) 中发现关键字: {', '.join(found_keywords)}"
        self.logger.info(f"通知: {message}")
        
        # 发送邮件通知
        if self.config.get("notifications", {}).get("email", {}).get("enabled", False):
            self.send_email_notification(website_name, url, found_keywords)
    
    def send_notification_multi_page(self, website_name: str, base_url: str, 
                                   all_found_keywords: Dict[str, List[str]], total_matches: int):
        """发送多页面检测结果通知"""
        message = f"在网站 '{website_name}' 的 {len(all_found_keywords)} 个页面中发现 {total_matches} 个关键字匹配"
        self.logger.info(f"通知: {message}")
        
        # 发送邮件通知
        if self.config.get("notifications", {}).get("email", {}).get("enabled", False):
            self.send_email_notification_multi_page(website_name, base_url, all_found_keywords, total_matches)
    
    def send_email_notification(self, website_name: str, url: str, found_keywords: List[str]):
        """发送邮件通知"""
        try:
            email_config = self.config["notifications"]["email"]
            
            msg = MIMEMultipart()
            msg['From'] = email_config["username"]
            msg['To'] = ", ".join(email_config["to_emails"])
            msg['Subject'] = f"网站关键字监控警报 - {website_name}"
            
            body = f"""
            网站关键字监控检测到匹配项：
            
            网站名称: {website_name}
            网站URL: {url}
            发现的关键字: {', '.join(found_keywords)}
            检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["username"], email_config["password"])
            
            for to_email in email_config["to_emails"]:
                server.send_message(msg, to_addrs=[to_email])
            
            server.quit()
            self.logger.info("邮件通知发送成功")
            
        except Exception as e:
            self.logger.error(f"发送邮件通知失败: {e}")
    
    def send_email_notification_multi_page(self, website_name: str, base_url: str, 
                                         all_found_keywords: Dict[str, List[str]], total_matches: int):
        """发送多页面检测结果的邮件通知"""
        try:
            email_config = self.config["notifications"]["email"]
            
            msg = MIMEMultipart()
            msg['From'] = email_config["username"]
            msg['To'] = ", ".join(email_config["to_emails"])
            msg['Subject'] = f"网站全站关键字监控警报 - {website_name}"
            
            body = f"""
            网站全站关键字监控检测到匹配项：
            
            网站名称: {website_name}
            网站URL: {base_url}
            检测页面数: {len(all_found_keywords)}
            总匹配数: {total_matches}
            检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            详细结果:
            """
            
            for page_url, keywords in all_found_keywords.items():
                body += f"\n页面: {page_url}\n"
                body += f"发现关键字: {', '.join(keywords)}\n"
                body += "-" * 50 + "\n"
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            server = smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"])
            server.starttls()
            server.login(email_config["username"], email_config["password"])
            
            for to_email in email_config["to_emails"]:
                server.send_message(msg, to_addrs=[to_email])
            
            server.quit()
            self.logger.info("多页面邮件通知发送成功")
            
        except Exception as e:
            self.logger.error(f"发送多页面邮件通知失败: {e}")
    
    def monitor_website(self, website_config: Dict):
        """
        监控单个网站
        
        Args:
            website_config: 网站配置
        """
        name = website_config["name"]
        url = website_config["url"]
        # 使用全局关键字，如果没有则使用网站配置中的关键字（向后兼容）
        keywords = self.config.get("global_keywords", website_config.get("keywords", []))
        case_sensitive = website_config.get("case_sensitive", False)
        regex_mode = website_config.get("regex_mode", False)
        crawl_all_pages = website_config.get("crawl_all_pages", False)
        
        self.logger.info(f"开始检查网站: {name} ({url})")
        
        if crawl_all_pages:
            # 爬取所有页面
            max_pages = website_config.get("max_pages", 50)
            max_depth = website_config.get("max_depth", 3)
            allowed_domains = website_config.get("allowed_domains", [])
            exclude_patterns = website_config.get("exclude_patterns", [])
            include_patterns = website_config.get("include_patterns", [])
            
            self.logger.info(f"启用全站爬取模式，最大页面数: {max_pages}")
            
            # 爬取网站所有页面
            url_contents = self.crawl_website(
                url, max_pages, max_depth, 
                allowed_domains, exclude_patterns, include_patterns
            )
            
            if not url_contents:
                self.logger.warning(f"未能获取网站 {name} 的任何页面内容")
                return
            
            # 检查所有页面的关键字
            all_found_keywords = {}
            total_matches = 0
            
            for page_url, content in url_contents.items():
                found_keywords = self.check_keywords(content, keywords, case_sensitive, regex_mode)
                if found_keywords:
                    all_found_keywords[page_url] = found_keywords
                    total_matches += len(found_keywords)
                    self.logger.info(f"在页面 {page_url} 中发现关键字: {', '.join(found_keywords)}")
            
            if all_found_keywords:
                self.send_notification_multi_page(name, url, all_found_keywords, total_matches)
            else:
                self.logger.info(f"网站 {name} 的所有页面中均未发现关键字")
        else:
            # 只检查主页
            content = self.fetch_website_content(url)
            if content is None:
                return
            
            # 检查关键字
            found_keywords = self.check_keywords(content, keywords, case_sensitive, regex_mode)
            
            if found_keywords:
                self.send_notification(name, url, found_keywords)
            else:
                self.logger.info(f"网站 {name} 中未发现关键字")
    
    def run_single_check(self):
        """执行一次检查"""
        self.logger.info("开始执行网站关键字检查")
        
        for website in self.config["websites"]:
            try:
                self.monitor_website(website)
            except Exception as e:
                self.logger.error(f"监控网站 {website.get('name', 'Unknown')} 时出错: {e}")
        
        self.logger.info("本次检查完成")
    
    def start_monitoring(self):
        """开始持续监控"""
        self.logger.info("启动网站关键字监控服务")
        
        # 为每个网站设置定时任务
        for website in self.config["websites"]:
            interval = website.get("check_interval", 60)
            schedule.every(interval).minutes.do(self.monitor_website, website)
        
        # 立即执行一次检查
        self.run_single_check()
        
        # 持续运行
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("监控服务已停止")

def main():
    """主函数"""
    import sys
    
    monitor = WebsiteKeywordMonitor()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "--check" or command == "check":
            monitor.run_single_check()
            return
        elif command == "--monitor" or command == "monitor":
            monitor.start_monitoring()
            return
        elif command == "--help" or command == "help":
            print("网站关键字监控工具")
            print("使用方法:")
            print("  python website_keyword_monitor.py --check    执行一次检查")
            print("  python website_keyword_monitor.py --monitor  启动持续监控")
            print("  python website_keyword_monitor.py --help     显示帮助信息")
            return
        else:
            print(f"未知参数: {command}")
            print("使用 --help 查看可用参数")
            return
    
    # 没有参数时显示交互菜单
    print("网站关键字监控工具")
    print("1. 执行一次检查")
    print("2. 启动持续监控")
    print("3. 编辑配置文件")
    
    choice = input("请选择操作 (1-3): ").strip()
    
    if choice == "1":
        monitor.run_single_check()
    elif choice == "2":
        monitor.start_monitoring()
    elif choice == "3":
        print(f"请编辑配置文件: {monitor.config_file}")
        print("配置文件已创建，请根据需要修改后重新运行程序")
    else:
        print("无效选择")

if __name__ == "__main__":
    main()