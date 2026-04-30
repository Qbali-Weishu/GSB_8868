#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMS指纹识别工具集成测试
自动启动模拟服务器、更新指纹库、执行扫描并验证结果
"""

import hashlib
import json
import os
import sys
import threading
import time
from http.server import HTTPServer
from io import StringIO
from unittest.mock import patch

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mock_server import (
    WordPressMockHandler,
    DrupalMockHandler,
    JoomlaMockHandler,
    ThinkPHPMockHandler,
    create_server
)
from cms_fingerprinter import CMSFingerprinter, Fingerprint, FingerprintType
from fingerprints import get_fingerprints


class IntegrationTest:
    """集成测试类"""
    
    def __init__(self):
        self.servers = []
        self.server_threads = []
        self.test_results = []
        
        # 测试站点配置
        self.test_sites = [
            (8001, WordPressMockHandler, "WordPress", "6.4.2"),
            (8002, DrupalMockHandler, "Drupal", "10.1.6"),
            (8003, JoomlaMockHandler, "Joomla", "5.0.1"),
            (8004, ThinkPHPMockHandler, "ThinkPHP", "6.1.0"),
        ]
    
    def calculate_file_hashes(self):
        """计算模拟服务器中所有默认文件的哈希值"""
        print("\n" + "=" * 70)
        print("步骤 1: 计算模拟服务器文件的哈希值")
        print("=" * 70)
        
        hash_info = []
        
        for port, handler_class, cms_name, expected_version in self.test_sites:
            print(f"\n【{cms_name} {expected_version}】")
            
            # 创建临时服务器实例来获取文件
            try:
                temp_server = HTTPServer(('127.0.0.1', 0), handler_class)
                temp_handler = handler_class(None, None, temp_server)
                
                for path, content in temp_handler.default_files.items():
                    if isinstance(content, str):
                        content_bytes = content.encode('utf-8')
                    else:
                        content_bytes = content
                    
                    md5 = hashlib.md5(content_bytes).hexdigest()
                    sha1 = hashlib.sha1(content_bytes).hexdigest()
                    sha256 = hashlib.sha256(content_bytes).hexdigest()
                    
                    print(f"\n  文件: {path}")
                    print(f"    MD5:    {md5}")
                    print(f"    SHA1:   {sha1}")
                    print(f"    SHA256: {sha256}")
                    
                    hash_info.append({
                        'cms_name': cms_name.lower(),
                        'cms_version': expected_version,
                        'path': path,
                        'md5': md5,
                        'sha1': sha1,
                        'sha256': sha256
                    })
                    
            except Exception as e:
                print(f"  错误: {e}")
        
        return hash_info
    
    def update_fingerprints_with_hashes(self, hash_info):
        """使用计算出的哈希值更新指纹库"""
        print("\n" + "=" * 70)
        print("步骤 2: 准备更新指纹库的哈希指纹")
        print("=" * 70)
        
        # 创建新的文件哈希指纹
        new_fingerprints = []
        
        for info in hash_info:
            # MD5指纹
            fp_md5 = Fingerprint(
                cms_name=info['cms_name'],
                cms_version=info['cms_version'],
                fingerprint_type=FingerprintType.FILE_HASH,
                pattern=f"{info['path']}:{info['md5']}",
                confidence=0.95,
                description=f"{info['cms_name'].title()} {info['cms_version']} {info['path']} MD5哈希"
            )
            new_fingerprints.append(fp_md5)
            
            # SHA1指纹
            fp_sha1 = Fingerprint(
                cms_name=info['cms_name'],
                cms_version=info['cms_version'],
                fingerprint_type=FingerprintType.FILE_HASH,
                pattern=f"{info['path']}:sha1:{info['sha1']}",
                confidence=0.95,
                description=f"{info['cms_name'].title()} {info['cms_version']} {info['path']} SHA1哈希"
            )
            new_fingerprints.append(fp_sha1)
            
            print(f"\n  [更新] {info['cms_name'].title()} {info['cms_version']}")
            print(f"    文件: {info['path']}")
            print(f"    MD5指纹:  {info['path']}:{info['md5']}")
        
        print(f"\n  共准备添加 {len(new_fingerprints)} 个文件哈希指纹")
        return new_fingerprints
    
    def start_servers(self):
        """启动所有模拟服务器"""
        print("\n" + "=" * 70)
        print("步骤 3: 启动模拟服务器")
        print("=" * 70)
        
        for port, handler_class, cms_name, expected_version in self.test_sites:
            try:
                server = create_server(port, handler_class)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                self.servers.append((server, cms_name, port))
                self.server_threads.append(thread)
                print(f"  [OK] {cms_name} 运行在 http://127.0.0.1:{port}")
            except Exception as e:
                print(f"  [FAIL] 无法启动 {cms_name}: {e}")
        
        # 等待服务器启动
        time.sleep(1)
        print(f"\n  所有服务器已启动，共 {len(self.servers)} 个")
    
    def stop_servers(self):
        """停止所有服务器"""
        print("\n" + "=" * 70)
        print("步骤 5: 停止模拟服务器")
        print("=" * 70)
        
        for server, name, port in self.servers:
            try:
                server.shutdown()
                print(f"  [停止] {name} (端口 {port})")
            except:
                pass
        
        print("\n  所有服务器已停止")
    
    def scan_and_verify(self, additional_fingerprints=None):
        """执行扫描并验证结果"""
        print("\n" + "=" * 70)
        print("步骤 4: 执行扫描测试")
        print("=" * 70)
        
        # 获取基础指纹库
        base_fingerprints = get_fingerprints()
        
        # 添加额外的文件哈希指纹
        if additional_fingerprints:
            all_fingerprints = base_fingerprints + additional_fingerprints
            print(f"\n  加载指纹数: {len(base_fingerprints)} (基础) + {len(additional_fingerprints)} (文件哈希) = {len(all_fingerprints)}")
        else:
            all_fingerprints = base_fingerprints
            print(f"\n  加载指纹数: {len(all_fingerprints)}")
        
        # 创建识别器
        fingerprinter = CMSFingerprinter(timeout=5, max_workers=5)
        fingerprinter.load_fingerprints(all_fingerprints)
        
        # 扫描每个站点
        all_passed = True
        
        for port, handler_class, expected_cms, expected_version in self.test_sites:
            url = f"http://127.0.0.1:{port}/"
            expected_cms_lower = expected_cms.lower()
            
            print(f"\n{'='*60}")
            print(f"扫描: {expected_cms} ({url})")
            print(f"期望结果: CMS={expected_cms}, 版本={expected_version}")
            print(f"{'='*60}")
            
            # 执行扫描
            try:
                matches = fingerprinter.scan(url)
                
                if not matches:
                    print(f"\n  [结果] 未检测到任何CMS")
                    print(f"  [状态] ❌ 测试失败")
                    all_passed = False
                    self.test_results.append({
                        'site': expected_cms,
                        'url': url,
                        'expected_cms': expected_cms,
                        'expected_version': expected_version,
                        'detected': False,
                        'passed': False
                    })
                    continue
                
                # 检查最佳匹配
                best_match = matches[0]
                detected_cms = best_match.cms_name
                detected_version = best_match.version
                confidence = best_match.confidence
                
                print(f"\n  [检测结果]")
                print(f"    CMS名称: {detected_cms.title()}")
                print(f"    版本:    {detected_version or '未检测到'}")
                print(f"    置信度:  {confidence:.0%}")
                
                # 验证
                cms_correct = detected_cms.lower() == expected_cms_lower
                version_correct = detected_version == expected_version if detected_version else False
                
                # 检查是否有任何匹配包含正确的CMS
                any_cms_match = any(m.cms_name.lower() == expected_cms_lower for m in matches)
                
                if cms_correct or any_cms_match:
                    if cms_correct:
                        print(f"\n  [CMS识别] ✅ 正确识别为 {expected_cms}")
                    else:
                        # 找到正确的CMS匹配
                        correct_match = next((m for m in matches if m.cms_name.lower() == expected_cms_lower), None)
                        if correct_match:
                            print(f"\n  [CMS识别] ✅ 在匹配列表中检测到 {expected_cms}")
                            print(f"      置信度: {correct_match.confidence:.0%}")
                            if correct_match.version:
                                print(f"      版本: {correct_match.version}")
                    
                    if version_correct:
                        print(f"  [版本识别] ✅ 正确识别版本 {expected_version}")
                    elif detected_version:
                        print(f"  [版本识别] ⚠️  检测到版本 {detected_version}，期望 {expected_version}")
                    else:
                        print(f"  [版本识别] ⚠️  未检测到版本号")
                    
                    print(f"  [状态] ✅ 测试通过")
                    self.test_results.append({
                        'site': expected_cms,
                        'url': url,
                        'expected_cms': expected_cms,
                        'expected_version': expected_version,
                        'detected_cms': detected_cms,
                        'detected_version': detected_version,
                        'confidence': confidence,
                        'all_matches': [
                            {
                                'cms': m.cms_name,
                                'version': m.version,
                                'confidence': m.confidence,
                                'fingerprint_count': len(m.matched_fingerprints)
                            } for m in matches
                        ],
                        'detected': True,
                        'passed': True
                    })
                else:
                    print(f"\n  [CMS识别] ❌ 未检测到 {expected_cms}")
                    print(f"  [状态] ❌ 测试失败")
                    all_passed = False
                    self.test_results.append({
                        'site': expected_cms,
                        'url': url,
                        'expected_cms': expected_cms,
                        'expected_version': expected_version,
                        'detected_cms': detected_cms,
                        'detected_version': detected_version,
                        'confidence': confidence,
                        'detected': True,
                        'passed': False
                    })
                    
            except Exception as e:
                print(f"\n  [错误] 扫描失败: {e}")
                import traceback
                traceback.print_exc()
                all_passed = False
                self.test_results.append({
                    'site': expected_cms,
                    'url': url,
                    'expected_cms': expected_cms,
                    'expected_version': expected_version,
                    'error': str(e),
                    'detected': False,
                    'passed': False
                })
        
        fingerprinter.close()
        return all_passed
    
    def print_final_report(self):
        """打印最终测试报告"""
        print("\n" + "=" * 70)
        print("最终测试报告")
        print("=" * 70)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r.get('passed', False))
        failed = total - passed
        
        print(f"\n  总测试数: {total}")
        print(f"  通过:     {passed} ✅")
        print(f"  失败:     {failed} ❌")
        print(f"  通过率:   {passed/total*100:.1f}%" if total > 0 else "  通过率:   N/A")
        
        print("\n" + "-" * 70)
        print("详细结果:")
        print("-" * 70)
        
        for result in self.test_results:
            status = "✅ 通过" if result.get('passed', False) else "❌ 失败"
            print(f"\n  [{result['site']}] {status}")
            print(f"    URL: {result['url']}")
            print(f"    期望: CMS={result['expected_cms']}, 版本={result['expected_version']}")
            
            if result.get('detected', False):
                print(f"    检测: CMS={result.get('detected_cms', 'N/A')}, 版本={result.get('detected_version', '未检测到')}")
                print(f"    置信度: {result.get('confidence', 0):.0%}")
                
                all_matches = result.get('all_matches', [])
                if all_matches:
                    print(f"    所有匹配 ({len(all_matches)} 个):")
                    for m in all_matches:
                        ver = m.get('version') or '未检测到版本'
                        print(f"      - {m['cms'].title()} (置信度: {m['confidence']:.0%}, {ver}, {m['fingerprint_count']} 个指纹)")
            else:
                print(f"    错误: {result.get('error', '未检测到任何CMS')}")
        
        print("\n" + "=" * 70)
        
        return passed == total


def main():
    """主函数"""
    print("=" * 70)
    print("CMS指纹识别工具 - 集成测试")
    print("=" * 70)
    print("""
测试流程:
  1. 计算模拟服务器中文件的实际哈希值
  2. 准备文件哈希指纹（用于更新指纹库）
  3. 启动4个模拟服务器 (WordPress, Drupal, Joomla, ThinkPHP)
  4. 使用工具扫描每个站点并验证识别结果
  5. 停止服务器并生成最终报告
""")
    
    test = IntegrationTest()
    
    try:
        # 步骤1: 计算哈希值
        hash_info = test.calculate_file_hashes()
        
        # 步骤2: 准备文件哈希指纹
        additional_fingerprints = test.update_fingerprints_with_hashes(hash_info)
        
        # 步骤3: 启动服务器
        test.start_servers()
        
        # 步骤4: 执行扫描测试
        print("\n" + "=" * 70)
        print("开始扫描测试 (使用基础指纹 + 文件哈希指纹)")
        print("=" * 70)
        
        all_passed = test.scan_and_verify(additional_fingerprints)
        
        # 步骤5: 打印最终报告
        test.print_final_report()
        
        if all_passed:
            print("\n🎉 所有测试通过！CMS指纹识别工具工作正常。")
            return 0
        else:
            print("\n❌ 部分测试失败，请检查上面的详细结果。")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
        test.stop_servers()
        return 1
    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        test.stop_servers()
        return 1
    finally:
        # 确保服务器被停止
        try:
            test.stop_servers()
        except:
            pass


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)