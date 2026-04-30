#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMS指纹识别工具
用于快速识别目标网站使用的CMS、框架、服务器类型及其版本
"""

import argparse
import hashlib
import json
import re
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
from urllib.parse import urljoin, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 抑制SSL警告
warnings.filterwarnings('ignore', message='Unverified HTTPS request')


class FingerprintType(Enum):
    """指纹类型枚举"""
    HEADER = "header"
    META = "meta"
    PATH = "path"
    FILE_HASH = "file_hash"
    CONTENT = "content"
    COOKIE = "cookie"


@dataclass
class Fingerprint:
    """指纹数据类"""
    cms_name: str
    cms_version: Optional[str]
    fingerprint_type: FingerprintType
    pattern: str
    confidence: float = 0.8
    description: str = ""


@dataclass 
class CMSMatch:
    """CMS匹配结果类"""
    cms_name: str
    version: Optional[str]
    confidence: float
    matched_fingerprints: List[Fingerprint] = field(default_factory=list)
    server_info: Dict[str, str] = field(default_factory=dict)


class CMSFingerprinter:
    """CMS指纹识别器核心类"""
    
    def __init__(self, timeout: int = 10, max_workers: int = 10, 
                 headers: Dict[str, str] = None):
        """
        初始化CMS指纹识别器
        
        Args:
            timeout: 请求超时时间（秒）
            max_workers: 并发线程数
            headers: 自定义请求头
        """
        self.timeout = timeout
        self.max_workers = max_workers
        
        # 默认请求头，模拟浏览器
        self.default_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }
        
        if headers:
            self.default_headers.update(headers)
        
        # 初始化会话
        self.session = self._create_session()
        
        # 指纹库
        self.fingerprints: List[Fingerprint] = []
        
    def _create_session(self) -> requests.Session:
        """创建带有重试机制的会话"""
        session = requests.Session()
        
        # 配置重试策略
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def load_fingerprints(self, fingerprints: List[Fingerprint]):
        """加载指纹库"""
        self.fingerprints = fingerprints
        print(f"已加载 {len(fingerprints)} 个指纹规则")
    
    def _make_request(self, url: str, method: str = "GET", 
                      allow_redirects: bool = True) -> Optional[requests.Response]:
        """
        发送HTTP请求
        
        Args:
            url: 目标URL
            method: HTTP方法
            allow_redirects: 是否允许重定向
            
        Returns:
            Response对象或None
        """
        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=self.default_headers,
                timeout=self.timeout,
                allow_redirects=allow_redirects,
                verify=False  # 忽略SSL证书验证
            )
            response.encoding = response.apparent_encoding
            return response
        except requests.exceptions.RequestException as e:
            return None
    
    def _calculate_hash(self, content: bytes, algorithm: str = "md5") -> str:
        """
        计算内容哈希值
        
        Args:
            content: 二进制内容
            algorithm: 哈希算法（md5, sha1, sha256）
            
        Returns:
            哈希字符串
        """
        if algorithm == "md5":
            return hashlib.md5(content).hexdigest()
        elif algorithm == "sha1":
            return hashlib.sha1(content).hexdigest()
        elif algorithm == "sha256":
            return hashlib.sha256(content).hexdigest()
        else:
            return hashlib.md5(content).hexdigest()
    
    def _check_header_fingerprint(self, response: requests.Response, 
                                   fingerprint: Fingerprint) -> bool:
        """检查响应头指纹"""
        header_name, header_pattern = fingerprint.pattern.split(":", 1)
        header_name = header_name.strip()
        
        if header_name not in response.headers:
            return False
        
        header_value = response.headers[header_name]
        return re.search(header_pattern.strip(), header_value, re.IGNORECASE) is not None
    
    def _check_meta_fingerprint(self, html_content: str, 
                                 fingerprint: Fingerprint) -> bool:
        """检查HTML元标签指纹"""
        pattern = fingerprint.pattern
        
        # 解析meta标签
        meta_pattern = r'<meta\s+[^>]*' + re.escape(pattern) + r'[^>]*>'
        return re.search(meta_pattern, html_content, re.IGNORECASE | re.DOTALL) is not None
    
    def _check_content_fingerprint(self, html_content: str, 
                                    fingerprint: Fingerprint) -> bool:
        """检查HTML内容指纹"""
        pattern = fingerprint.pattern
        return re.search(pattern, html_content, re.IGNORECASE | re.DOTALL) is not None
    
    def _check_cookie_fingerprint(self, response: requests.Response,
                                   fingerprint: Fingerprint) -> bool:
        """检查Cookie指纹"""
        pattern = fingerprint.pattern
        
        # 检查Set-Cookie响应头
        if "Set-Cookie" in response.headers:
            set_cookie = response.headers["Set-Cookie"]
            if re.search(pattern, set_cookie, re.IGNORECASE):
                return True
        
        # 检查响应中可能包含的Cookie信息
        cookies = response.cookies
        for cookie_name in cookies.keys():
            if re.search(pattern, cookie_name, re.IGNORECASE):
                return True
        
        return False
    
    def _check_path_fingerprint(self, base_url: str, 
                                 fingerprint: Fingerprint) -> Tuple[bool, Optional[requests.Response]]:
        """
        检查路径指纹（探测特定路径是否存在）
        
        Returns:
            (是否匹配, 响应对象)
        """
        path = fingerprint.pattern
        full_url = urljoin(base_url, path)
        
        response = self._make_request(full_url)
        
        if response and response.status_code == 200:
            return True, response
        
        return False, None
    
    def _check_file_hash_fingerprint(self, base_url: str, 
                                       fingerprint: Fingerprint) -> bool:
        """
        检查文件哈希指纹
        
        指纹格式: "路径:哈希值" 或 "路径:哈希算法:哈希值"
        """
        parts = fingerprint.pattern.split(":")
        
        if len(parts) == 2:
            path, expected_hash = parts
            algorithm = "md5"
        elif len(parts) == 3:
            path, algorithm, expected_hash = parts
        else:
            return False
        
        full_url = urljoin(base_url, path)
        response = self._make_request(full_url)
        
        if not response or response.status_code != 200:
            return False
        
        actual_hash = self._calculate_hash(response.content, algorithm.lower())
        return actual_hash.lower() == expected_hash.lower()
    
    def _extract_server_info(self, response: requests.Response) -> Dict[str, str]:
        """从响应中提取服务器信息"""
        server_info = {}
        
        # 提取Server头
        if "Server" in response.headers:
            server_info["server"] = response.headers["Server"]
        
        # 提取X-Powered-By头
        if "X-Powered-By" in response.headers:
            server_info["x_powered_by"] = response.headers["X-Powered-By"]
        
        # 提取X-AspNet-Version头
        if "X-AspNet-Version" in response.headers:
            server_info["aspnet_version"] = response.headers["X-AspNet-Version"]
        
        return server_info
    
    def _extract_version_from_header(self, response: requests.Response, 
                                      cms_name: str) -> Optional[str]:
        """从响应头中提取版本信息"""
        cms_lower = cms_name.lower()
        
        # 根据CMS类型优先检查特定的版本标识
        if cms_lower == "thinkphp":
            # 优先检查 X-Powered-By 中的 ThinkPHP 版本
            if "X-Powered-By" in response.headers:
                powered_by = response.headers["X-Powered-By"]
                match = re.search(r"ThinkPHP/([\d.]+)", powered_by, re.IGNORECASE)
                if match:
                    return match.group(1)
                
                # 也检查 ThinkPHP X.X 格式
                match = re.search(r"ThinkPHP\s+([\d.]+)", powered_by, re.IGNORECASE)
                if match:
                    return match.group(1)
        
        elif cms_lower == "wordpress":
            # WordPress 通常从内容提取版本，这里检查一些特殊头
            if "X-Powered-By" in response.headers:
                powered_by = response.headers["X-Powered-By"]
                # 有时可能在PHP版本旁边有提示
                pass
        
        elif cms_lower == "joomla":
            # Joomla 通常从内容提取版本
            pass
        
        elif cms_lower == "drupal":
            # Drupal 有 X-Drupal-Cache 头，但版本通常从内容提取
            pass
        
        # 检查X-Powered-By头中的其他框架版本
        if "X-Powered-By" in response.headers:
            powered_by = response.headers["X-Powered-By"]
            
            # Laravel
            if "Laravel" in powered_by:
                match = re.search(r"Laravel\s*([\d.]*)", powered_by, re.IGNORECASE)
                if match and match.group(1):
                    return match.group(1)
            
            # Symfony
            if "Symfony" in powered_by:
                match = re.search(r"Symfony\s*([\d.]*)", powered_by, re.IGNORECASE)
                if match and match.group(1):
                    return match.group(1)
            
            # CodeIgniter
            if "CodeIgniter" in powered_by:
                match = re.search(r"CodeIgniter\s*([\d.]*)", powered_by, re.IGNORECASE)
                if match and match.group(1):
                    return match.group(1)
        
        # 对于服务器类型的CMS，检查Server头
        server_cms = ["apache", "nginx", "iis", "tomcat", "jboss", "weblogic", "websphere", "glassfish"]
        if cms_lower in server_cms:
            if "Server" in response.headers:
                server_header = response.headers["Server"]
                
                # Apache版本
                if cms_lower == "apache" and "Apache" in server_header:
                    match = re.search(r"Apache/([\d.]+)", server_header)
                    if match:
                        return match.group(1)
                
                # Nginx版本
                elif cms_lower == "nginx" and "nginx" in server_header:
                    match = re.search(r"nginx/([\d.]+)", server_header)
                    if match:
                        return match.group(1)
                
                # IIS版本
                elif cms_lower == "iis" and ("IIS" in server_header or "Microsoft-IIS" in server_header):
                    match = re.search(r"IIS/([\d.]+)", server_header, re.IGNORECASE)
                    if match:
                        return match.group(1)
                
                # Tomcat版本
                elif cms_lower == "tomcat" and "Tomcat" in server_header:
                    match = re.search(r"Tomcat/([\d.]+)", server_header, re.IGNORECASE)
                    if match:
                        return match.group(1)
        
        # 对于非服务器类型的CMS，如果上述检查都失败，检查X-Powered-By中的PHP/ASP.NET版本
        # 但只有在CMS是基于PHP/ASP.NET的情况下
        php_cms = ["wordpress", "drupal", "joomla", "thinkphp", "laravel", "codeigniter", "yii", "cakephp", "symfony"]
        
        if cms_lower in php_cms:
            if "X-Powered-By" in response.headers:
                powered_by = response.headers["X-Powered-By"]
                
                # PHP版本（作为后备）
                if "PHP" in powered_by:
                    match = re.search(r"PHP/([\d.]+)", powered_by)
                    if match:
                        return match.group(1)
                
                # ASP.NET版本（作为后备）
                if "ASP.NET" in powered_by:
                    match = re.search(r"ASP\.NET ([\d.]+)", powered_by)
                    if match:
                        return match.group(1)
        
        return None
    
    def _extract_version_from_content(self, html_content: str, 
                                       cms_name: str) -> Optional[str]:
        """从HTML内容中提取版本信息"""
        cms_lower = cms_name.lower()
        
        # WordPress版本
        if cms_lower == "wordpress":
            # 从meta标签提取
            match = re.search(r'<meta\s+name=["\']generator["\']\s+content=["\']WordPress\s+([\d.]+)["\']', 
                             html_content, re.IGNORECASE)
            if match:
                return match.group(1)
            
            # 从readme.html提取
            match = re.search(r"Version\s+([\d.]+)", html_content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Joomla版本
        elif cms_lower == "joomla":
            match = re.search(r'Joomla! ([\d.]+)', html_content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Drupal版本
        elif cms_lower == "drupal":
            match = re.search(r'Drupal ([\d.]+)', html_content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # ThinkPHP版本
        elif cms_lower == "thinkphp":
            match = re.search(r'ThinkPHP[^\d]*([\d.]+)', html_content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def scan(self, target_url: str) -> List[CMSMatch]:
        """
        扫描目标URL，识别CMS
        
        Args:
            target_url: 目标URL
            
        Returns:
            CMS匹配结果列表，按置信度排序
        """
        print(f"\n开始扫描目标: {target_url}")
        print("-" * 50)
        
        # 规范化URL
        if not target_url.startswith("http"):
            target_url = "http://" + target_url
        
        parsed_url = urlparse(target_url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        # 首先获取首页
        print("正在获取首页内容...")
        homepage_response = self._make_request(base_url)
        
        if not homepage_response:
            print(f"错误: 无法访问目标URL: {base_url}")
            return []
        
        homepage_content = homepage_response.text
        
        # 提取服务器信息
        server_info = self._extract_server_info(homepage_response)
        if server_info:
            print(f"检测到服务器信息: {server_info}")
        
        # 匹配结果字典
        matches: Dict[str, CMSMatch] = {}
        
        # 收集需要探测的路径（用于并发探测）
        paths_to_check = []
        
        # 首先检查不需要额外请求的指纹
        print("正在分析响应头和页面内容...")
        for fingerprint in self.fingerprints:
            matched = False
            version = None
            
            # 检查响应头指纹
            if fingerprint.fingerprint_type == FingerprintType.HEADER:
                if self._check_header_fingerprint(homepage_response, fingerprint):
                    matched = True
                    # 尝试从响应头提取版本
                    version = self._extract_version_from_header(homepage_response, 
                                                                 fingerprint.cms_name)
            
            # 检查meta标签指纹
            elif fingerprint.fingerprint_type == FingerprintType.META:
                if self._check_meta_fingerprint(homepage_content, fingerprint):
                    matched = True
            
            # 检查内容指纹
            elif fingerprint.fingerprint_type == FingerprintType.CONTENT:
                if self._check_content_fingerprint(homepage_content, fingerprint):
                    matched = True
                    # 尝试从内容提取版本
                    version = self._extract_version_from_content(homepage_content,
                                                                 fingerprint.cms_name)
            
            # 检查Cookie指纹
            elif fingerprint.fingerprint_type == FingerprintType.COOKIE:
                if self._check_cookie_fingerprint(homepage_response, fingerprint):
                    matched = True
            
            # 路径和文件哈希指纹需要额外请求，先收集起来
            elif fingerprint.fingerprint_type == FingerprintType.PATH:
                paths_to_check.append(fingerprint)
                continue
            
            elif fingerprint.fingerprint_type == FingerprintType.FILE_HASH:
                paths_to_check.append(fingerprint)
                continue
            
            # 如果匹配，更新结果
            if matched:
                if fingerprint.cms_name not in matches:
                    matches[fingerprint.cms_name] = CMSMatch(
                        cms_name=fingerprint.cms_name,
                        version=version or fingerprint.cms_version,
                        confidence=0.0,
                        matched_fingerprints=[],
                        server_info=server_info
                    )
                
                matches[fingerprint.cms_name].matched_fingerprints.append(fingerprint)
                
                # 更新版本（优先使用更具体的版本）
                if version and not matches[fingerprint.cms_name].version:
                    matches[fingerprint.cms_name].version = version
                elif fingerprint.cms_version and not matches[fingerprint.cms_name].version:
                    matches[fingerprint.cms_name].version = fingerprint.cms_version
        
        # 并发探测需要额外请求的路径
        if paths_to_check:
            print(f"正在并发探测 {len(paths_to_check)} 个路径...")
            
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                # 提交所有任务
                future_to_fingerprint = {}
                
                for fingerprint in paths_to_check:
                    if fingerprint.fingerprint_type == FingerprintType.PATH:
                        future = executor.submit(
                            self._check_path_fingerprint,
                            base_url,
                            fingerprint
                        )
                    else:  # FILE_HASH
                        future = executor.submit(
                            self._check_file_hash_fingerprint,
                            base_url,
                            fingerprint
                        )
                    future_to_fingerprint[future] = fingerprint
                
                # 处理结果
                for future in as_completed(future_to_fingerprint):
                    fingerprint = future_to_fingerprint[future]
                    
                    try:
                        result = future.result()
                        
                        # 处理PATH类型的结果
                        if fingerprint.fingerprint_type == FingerprintType.PATH:
                            matched, response = result
                            version = None
                            
                            if matched:
                                # 尝试从响应中提取版本
                                if response:
                                    version = self._extract_version_from_content(
                                        response.text, fingerprint.cms_name
                                    )
                        else:  # FILE_HASH
                            matched = result
                            version = None
                        
                        if matched:
                            if fingerprint.cms_name not in matches:
                                matches[fingerprint.cms_name] = CMSMatch(
                                    cms_name=fingerprint.cms_name,
                                    version=version or fingerprint.cms_version,
                                    confidence=0.0,
                                    matched_fingerprints=[],
                                    server_info=server_info
                                )
                            
                            matches[fingerprint.cms_name].matched_fingerprints.append(
                                fingerprint
                            )
                            
                            # 更新版本
                            if version and not matches[fingerprint.cms_name].version:
                                matches[fingerprint.cms_name].version = version
                            elif fingerprint.cms_version and not matches[fingerprint.cms_name].version:
                                matches[fingerprint.cms_name].version = fingerprint.cms_version
                                
                    except Exception as e:
                        pass
        
        # 计算置信度
        print("正在计算置信度...")
        for cms_name, match in matches.items():
            total_confidence = 0.0
            max_confidence = 0.0
            
            for fingerprint in match.matched_fingerprints:
                total_confidence += fingerprint.confidence
                if fingerprint.confidence > max_confidence:
                    max_confidence = fingerprint.confidence
            
            # 置信度计算：平均置信度 * 匹配数量因子
            # 匹配的指纹越多，置信度越高
            match_count = len(match.matched_fingerprints)
            avg_confidence = total_confidence / match_count if match_count > 0 else 0
            
            # 匹配数量因子：1 + 0.1*(n-1)，最多增加50%
            count_factor = min(1 + 0.1 * (match_count - 1), 1.5)
            
            final_confidence = min(avg_confidence * count_factor, 1.0)
            match.confidence = round(final_confidence, 2)
        
        # 按置信度排序
        sorted_matches = sorted(
            matches.values(),
            key=lambda x: x.confidence,
            reverse=True
        )
        
        print(f"扫描完成，共发现 {len(sorted_matches)} 个可能的CMS")
        return sorted_matches
    
    def close(self):
        """关闭会话"""
        self.session.close()


def print_results(matches: List[CMSMatch]):
    """打印扫描结果"""
    if not matches:
        print("\n未检测到任何CMS")
        return
    
    print("\n" + "=" * 60)
    print("CMS识别结果")
    print("=" * 60)
    
    for i, match in enumerate(matches, 1):
        print(f"\n{i}. CMS名称: {match.cms_name}")
        print(f"   版本: {match.version or '未知'}")
        print(f"   置信度: {match.confidence:.0%}")
        
        # 服务器信息
        if match.server_info:
            print(f"   服务器信息:")
            for key, value in match.server_info.items():
                print(f"      - {key}: {value}")
        
        # 匹配的指纹
        print(f"   匹配的指纹 ({len(match.matched_fingerprints)} 个):")
        for fp in match.matched_fingerprints:
            fp_type = fp.fingerprint_type.value
            print(f"      - [{fp_type}] {fp.description or fp.pattern} (置信度: {fp.confidence:.0%})")
        
        # 置信度解释
        if match.confidence >= 0.9:
            confidence_level = "高"
        elif match.confidence >= 0.7:
            confidence_level = "中"
        else:
            confidence_level = "低"
        print(f"   置信度等级: {confidence_level}")
    
    print("\n" + "=" * 60)
    
    # 输出最可能的结果
    if matches:
        best_match = matches[0]
        print(f"\n最可能的CMS: {best_match.cms_name}")
        if best_match.version:
            print(f"版本: {best_match.version}")
        print(f"置信度: {best_match.confidence:.0%}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="CMS指纹识别工具 - 快速识别目标网站使用的CMS、框架、服务器类型",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python cms_fingerprinter.py -u http://example.com
  python cms_fingerprinter.py -u https://target-site.com -t 15 -w 20
  python cms_fingerprinter.py -u http://test-site.com --list-fingerprints
        """
    )
    
    parser.add_argument("-u", "--url", required=True, help="目标URL（支持http或https）")
    parser.add_argument("-t", "--timeout", type=int, default=10, help="请求超时时间（秒），默认10秒")
    parser.add_argument("-w", "--workers", type=int, default=10, help="并发线程数，默认10")
    parser.add_argument("--list-fingerprints", action="store_true", help="列出所有加载的指纹规则")
    parser.add_argument("--json", action="store_true", help="以JSON格式输出结果")
    
    args = parser.parse_args()
    
    # 导入指纹库
    try:
        from fingerprints import get_fingerprints
        fingerprints = get_fingerprints()
    except ImportError:
        print("错误: 无法导入指纹库模块 (fingerprints.py)")
        print("请确保fingerprints.py文件存在于当前目录")
        sys.exit(1)
    
    # 列出指纹规则
    if args.list_fingerprints:
        print(f"\n共加载 {len(fingerprints)} 个指纹规则")
        print("-" * 60)
        
        # 按CMS分组
        cms_groups = {}
        for fp in fingerprints:
            if fp.cms_name not in cms_groups:
                cms_groups[fp.cms_name] = []
            cms_groups[fp.cms_name].append(fp)
        
        for cms_name, fps in cms_groups.items():
            print(f"\n{CMS_NAME_DISPLAY.get(cms_name, cms_name)} ({len(fps)} 个指纹):")
            for fp in fps:
                fp_type = fp.fingerprint_type.value
                print(f"  - [{fp_type}] {fp.description or fp.pattern}")
        
        print("\n" + "-" * 60)
        return
    
    # 创建识别器
    fingerprinter = CMSFingerprinter(
        timeout=args.timeout,
        max_workers=args.workers
    )
    
    # 加载指纹库
    fingerprinter.load_fingerprints(fingerprints)
    
    try:
        # 执行扫描
        start_time = time.time()
        matches = fingerprinter.scan(args.url)
        end_time = time.time()
        
        print(f"\n扫描耗时: {end_time - start_time:.2f} 秒")
        
        # 输出结果
        if args.json:
            # JSON格式输出
            json_results = []
            for match in matches:
                json_results.append({
                    "cms_name": match.cms_name,
                    "cms_display_name": CMS_NAME_DISPLAY.get(match.cms_name, match.cms_name),
                    "version": match.version,
                    "confidence": match.confidence,
                    "server_info": match.server_info,
                    "matched_fingerprints": [
                        {
                            "type": fp.fingerprint_type.value,
                            "pattern": fp.pattern,
                            "confidence": fp.confidence,
                            "description": fp.description
                        }
                        for fp in match.matched_fingerprints
                    ]
                })
            
            print("\nJSON格式结果:")
            print(json.dumps(json_results, ensure_ascii=False, indent=2))
        else:
            # 普通格式输出
            print_results(matches)
    
    except KeyboardInterrupt:
        print("\n\n用户中断扫描")
    except Exception as e:
        print(f"\n扫描过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        fingerprinter.close()


# CMS名称显示映射
CMS_NAME_DISPLAY = {
    "wordpress": "WordPress",
    "drupal": "Drupal",
    "joomla": "Joomla",
    "typecho": "Typecho",
    "thinkphp": "ThinkPHP",
    "discuz": "Discuz!",
    "phpwind": "PhpWind",
    "dedecms": "DedeCMS (织梦)",
    "ecshop": "ECShop",
    "phpcms": "Phpcms",
    "metinfo": "MetInfo",
    "emlog": "Emlog",
    "zblog": "Z-Blog",
    "pbootcms": "PbootCMS",
    "xiuno": "Xiuno (修罗)",
    "asp.net": "ASP.NET",
    "iis": "Microsoft IIS",
    "apache": "Apache",
    "nginx": "Nginx",
    "tomcat": "Apache Tomcat",
    "jboss": "JBoss",
    "weblogic": "Oracle WebLogic",
    "websphere": "IBM WebSphere",
    "glassfish": "GlassFish",
    "springboot": "Spring Boot",
    "laravel": "Laravel",
    "symfony": "Symfony",
    "codeigniter": "CodeIgniter",
    "yii": "Yii Framework",
    "cakephp": "CakePHP",
    "zend": "Zend Framework",
    "vue": "Vue.js",
    "react": "React",
    "angular": "Angular",
    "jquery": "jQuery",
    "bootstrap": "Bootstrap",
}


if __name__ == "__main__":
    main()
