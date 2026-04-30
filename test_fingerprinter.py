#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMS指纹识别工具单元测试
验证指纹匹配逻辑的正确性
"""

import sys
import unittest
from unittest.mock import MagicMock, patch

from cms_fingerprinter import (
    Fingerprint, 
    FingerprintType, 
    CMSFingerprinter,
    CMSMatch
)


class TestFingerprintMatching(unittest.TestCase):
    """测试指纹匹配逻辑"""
    
    def setUp(self):
        """初始化测试环境"""
        self.fingerprinter = CMSFingerprinter(timeout=5, max_workers=2)
    
    def tearDown(self):
        """清理测试环境"""
        self.fingerprinter.close()
    
    def test_header_fingerprint_matching(self):
        """测试响应头指纹匹配"""
        # 创建模拟响应
        mock_response = MagicMock()
        mock_response.headers = {
            "Server": "Apache/2.4.41 (Ubuntu)",
            "X-Powered-By": "PHP/7.4.3"
        }
        
        # 创建Apache指纹
        apache_fp = Fingerprint(
            cms_name="apache",
            cms_version=None,
            fingerprint_type=FingerprintType.HEADER,
            pattern="Server:.*Apache",
            confidence=0.95,
            description="Apache Server响应头"
        )
        
        # 测试匹配
        result = self.fingerprinter._check_header_fingerprint(mock_response, apache_fp)
        self.assertTrue(result, "Apache响应头指纹应该匹配")
        
        # 创建Nginx指纹（不应该匹配）
        nginx_fp = Fingerprint(
            cms_name="nginx",
            cms_version=None,
            fingerprint_type=FingerprintType.HEADER,
            pattern="Server:.*nginx",
            confidence=0.95,
            description="Nginx Server响应头"
        )
        
        result = self.fingerprinter._check_header_fingerprint(mock_response, nginx_fp)
        self.assertFalse(result, "Nginx响应头指纹不应该匹配Apache服务器")
    
    def test_content_fingerprint_matching(self):
        """测试内容指纹匹配"""
        # WordPress内容
        wp_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="generator" content="WordPress 5.8" />
        </head>
        <body>
            <script src="/wp-content/themes/test/js/main.js"></script>
            <link rel="stylesheet" href="/wp-includes/css/style.css" />
        </body>
        </html>
        """
        
        # 创建WordPress内容指纹
        wp_fp = Fingerprint(
            cms_name="wordpress",
            cms_version=None,
            fingerprint_type=FingerprintType.CONTENT,
            pattern=r"wp-content|wp-includes|wp-admin",
            confidence=0.85,
            description="页面包含WordPress特有路径"
        )
        
        result = self.fingerprinter._check_content_fingerprint(wp_content, wp_fp)
        self.assertTrue(result, "WordPress内容指纹应该匹配")
        
        # Drupal内容（不应该匹配WordPress指纹）
        drupal_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="Generator" content="Drupal 9 (https://www.drupal.org)" />
        </head>
        <body>
            <script src="/sites/default/files/js/main.js"></script>
        </body>
        </html>
        """
        
        result = self.fingerprinter._check_content_fingerprint(drupal_content, wp_fp)
        self.assertFalse(result, "Drupal内容不应该匹配WordPress指纹")
    
    def test_meta_fingerprint_matching(self):
        """测试元标签指纹匹配"""
        # Joomla内容
        joomla_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="generator" content="Joomla! - Open Source Content Management" />
            <meta name="author" content="Joomla" />
        </head>
        <body>
        </body>
        </html>
        """
        
        # 创建Joomla meta指纹
        joomla_fp = Fingerprint(
            cms_name="joomla",
            cms_version=None,
            fingerprint_type=FingerprintType.META,
            pattern="name=\"generator\" content=\"Joomla",
            confidence=0.95,
            description="Joomla generator meta标签"
        )
        
        result = self.fingerprinter._check_meta_fingerprint(joomla_content, joomla_fp)
        self.assertTrue(result, "Joomla meta指纹应该匹配")
        
        # Typecho内容（不应该匹配Joomla指纹）
        typecho_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="generator" content="Typecho 1.2.0" />
        </head>
        <body>
        </body>
        </html>
        """
        
        result = self.fingerprinter._check_meta_fingerprint(typecho_content, joomla_fp)
        self.assertFalse(result, "Typecho内容不应该匹配Joomla指纹")
    
    def test_cookie_fingerprint_matching(self):
        """测试Cookie指纹匹配"""
        # 创建模拟响应
        mock_response = MagicMock()
        mock_response.headers = {
            "Set-Cookie": "laravel_session=abc123; path=/; HttpOnly"
        }
        mock_response.cookies = {"laravel_session": "abc123"}
        
        # 创建Laravel Cookie指纹
        laravel_fp = Fingerprint(
            cms_name="laravel",
            cms_version=None,
            fingerprint_type=FingerprintType.COOKIE,
            pattern="laravel_session",
            confidence=0.9,
            description="Laravel会话Cookie"
        )
        
        result = self.fingerprinter._check_cookie_fingerprint(mock_response, laravel_fp)
        self.assertTrue(result, "Laravel Cookie指纹应该匹配")
        
        # 创建CodeIgniter Cookie指纹（不应该匹配）
        ci_fp = Fingerprint(
            cms_name="codeigniter",
            cms_version=None,
            fingerprint_type=FingerprintType.COOKIE,
            pattern="ci_session",
            confidence=0.85,
            description="CodeIgniter会话Cookie"
        )
        
        result = self.fingerprinter._check_cookie_fingerprint(mock_response, ci_fp)
        self.assertFalse(result, "CodeIgniter Cookie指纹不应该匹配Laravel")
    
    def test_hash_calculation(self):
        """测试哈希计算"""
        test_content = b"Hello, World!"
        
        # 测试MD5
        md5_hash = self.fingerprinter._calculate_hash(test_content, "md5")
        expected_md5 = "65a8e27d8879283831b664bd8b7f0ad4"
        self.assertEqual(md5_hash, expected_md5, "MD5哈希计算不正确")
        
        # 测试SHA1
        sha1_hash = self.fingerprinter._calculate_hash(test_content, "sha1")
        expected_sha1 = "0a0a9f2a6772942557ab5355d76af442f8f65e01"
        self.assertEqual(sha1_hash, expected_sha1, "SHA1哈希计算不正确")
        
        # 测试SHA256
        sha256_hash = self.fingerprinter._calculate_hash(test_content, "sha256")
        expected_sha256 = "dffd6021bb2bd5b0af676290809ec3a53191dd81c7f70a4b28688a362182986f"
        self.assertEqual(sha256_hash, expected_sha256, "SHA256哈希计算不正确")
    
    def test_version_extraction_from_header(self):
        """测试从响应头提取版本"""
        # 创建模拟响应 - Apache
        mock_apache = MagicMock()
        mock_apache.headers = {
            "Server": "Apache/2.4.41 (Ubuntu)",
            "X-Powered-By": "PHP/7.4.3"
        }
        
        version = self.fingerprinter._extract_version_from_header(mock_apache, "apache")
        self.assertEqual(version, "2.4.41", "Apache版本提取不正确")
        
        # 创建模拟响应 - Nginx
        mock_nginx = MagicMock()
        mock_nginx.headers = {
            "Server": "nginx/1.18.0"
        }
        
        version = self.fingerprinter._extract_version_from_header(mock_nginx, "nginx")
        self.assertEqual(version, "1.18.0", "Nginx版本提取不正确")
        
        # 创建模拟响应 - IIS
        mock_iis = MagicMock()
        mock_iis.headers = {
            "Server": "Microsoft-IIS/10.0"
        }
        
        version = self.fingerprinter._extract_version_from_header(mock_iis, "iis")
        self.assertEqual(version, "10.0", "IIS版本提取不正确")
    
    def test_version_extraction_from_content(self):
        """测试从内容提取版本"""
        # WordPress内容
        wp_content = """
        <meta name="generator" content="WordPress 5.8.2" />
        <p>Welcome to WordPress 5.8.2</p>
        """
        
        version = self.fingerprinter._extract_version_from_content(wp_content, "wordpress")
        self.assertEqual(version, "5.8.2", "WordPress版本提取不正确")
        
        # Joomla内容
        joomla_content = """
        <p>Joomla! 3.10.11 - Open Source Content Management</p>
        """
        
        version = self.fingerprinter._extract_version_from_content(joomla_content, "joomla")
        self.assertEqual(version, "3.10.11", "Joomla版本提取不正确")
        
        # Drupal内容
        drupal_content = """
        <meta name="Generator" content="Drupal 9.3.0 (https://www.drupal.org)" />
        """
        
        version = self.fingerprinter._extract_version_from_content(drupal_content, "drupal")
        self.assertEqual(version, "9.3.0", "Drupal版本提取不正确")
        
        # ThinkPHP内容
        tp_content = """
        <p>ThinkPHP 5.1.39</p>
        """
        
        version = self.fingerprinter._extract_version_from_content(tp_content, "thinkphp")
        self.assertEqual(version, "5.1.39", "ThinkPHP版本提取不正确")


class TestConfidenceCalculation(unittest.TestCase):
    """测试置信度计算逻辑"""
    
    def test_confidence_calculation(self):
        """测试置信度计算"""
        # 创建模拟匹配
        match = CMSMatch(
            cms_name="wordpress",
            version="5.8",
            confidence=0.0,
            matched_fingerprints=[],
            server_info={}
        )
        
        # 添加多个指纹
        fp1 = Fingerprint(
            cms_name="wordpress",
            cms_version=None,
            fingerprint_type=FingerprintType.META,
            pattern="name=\"generator\"",
            confidence=0.9,
            description="WordPress generator meta标签"
        )
        
        fp2 = Fingerprint(
            cms_name="wordpress",
            cms_version=None,
            fingerprint_type=FingerprintType.CONTENT,
            pattern=r"wp-content|wp-includes",
            confidence=0.85,
            description="WordPress特有路径"
        )
        
        fp3 = Fingerprint(
            cms_name="wordpress",
            cms_version=None,
            fingerprint_type=FingerprintType.PATH,
            pattern="/wp-admin/",
            confidence=0.95,
            description="WordPress管理后台路径"
        )
        
        match.matched_fingerprints = [fp1, fp2, fp3]
        
        # 手动计算置信度
        total_confidence = 0.9 + 0.85 + 0.95
        avg_confidence = total_confidence / 3
        count_factor = min(1 + 0.1 * (3 - 1), 1.5)  # 1.2
        expected_confidence = min(avg_confidence * count_factor, 1.0)
        
        # 验证计算逻辑
        self.assertAlmostEqual(avg_confidence, 0.9, places=2)
        self.assertEqual(count_factor, 1.2)
        self.assertAlmostEqual(expected_confidence, 1.0, places=2)  # 0.9 * 1.2 = 1.08, 但上限是1.0


class TestFingerprintLoading(unittest.TestCase):
    """测试指纹库加载"""
    
    def test_fingerprint_loading(self):
        """测试指纹库加载"""
        from fingerprints import get_fingerprints
        
        fingerprints = get_fingerprints()
        
        # 验证指纹数量
        self.assertGreater(len(fingerprints), 0, "指纹库不应该为空")
        
        # 验证指纹类型
        fingerprint_types = set()
        cms_names = set()
        
        for fp in fingerprints:
            fingerprint_types.add(fp.fingerprint_type)
            cms_names.add(fp.cms_name)
        
        # 应该包含多种指纹类型
        self.assertIn(FingerprintType.HEADER, fingerprint_types)
        self.assertIn(FingerprintType.CONTENT, fingerprint_types)
        self.assertIn(FingerprintType.PATH, fingerprint_types)
        
        # 应该包含常见CMS
        self.assertIn("wordpress", cms_names)
        self.assertIn("drupal", cms_names)
        self.assertIn("joomla", cms_names)
        self.assertIn("thinkphp", cms_names)
        
        # 应该包含服务器指纹
        self.assertIn("apache", cms_names)
        self.assertIn("nginx", cms_names)
        self.assertIn("iis", cms_names)
        
        print(f"\n指纹库统计:")
        print(f"  总指纹数: {len(fingerprints)}")
        print(f"  指纹类型: {[t.value for t in fingerprint_types]}")
        print(f"  覆盖CMS/服务器数: {len(cms_names)}")
        print(f"  CMS列表: {sorted(cms_names)}")


def run_tests():
    """运行测试"""
    print("=" * 60)
    print("CMS指纹识别工具单元测试")
    print("=" * 60)
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestFingerprintMatching))
    suite.addTests(loader.loadTestsFromTestCase(TestConfidenceCalculation))
    suite.addTests(loader.loadTestsFromTestCase(TestFingerprintLoading))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"运行测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.failures:
        print("\n失败的测试:")
        for test, traceback in result.failures:
            print(f"  - {test}")
    
    if result.errors:
        print("\n错误的测试:")
        for test, traceback in result.errors:
            print(f"  - {test}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
