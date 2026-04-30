#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMS模拟服务器
用于模拟不同CMS的HTTP响应，方便测试指纹识别工具
"""

import hashlib
import json
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs


class CMSMockHandler(BaseHTTPRequestHandler):
    """CMS模拟请求处理器基类"""
    
    cms_name = "Unknown"
    cms_version = "1.0.0"
    server_header = "Apache/2.4.41 (Ubuntu)"
    x_powered_by = None
    
    # 默认文件内容
    default_files = {}
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{self.cms_name}] {args[0]}")
    
    def send_json_response(self, data, status=200):
        """发送JSON响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def send_html_response(self, html, status=200):
        """发送HTML响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def send_text_response(self, text, status=200):
        """发送文本响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.end_headers()
        self.wfile.write(text.encode('utf-8'))
    
    def send_file_not_found(self):
        """发送404响应"""
        self.send_response(404)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write(b"<html><body><h1>404 Not Found</h1></body></html>")
    
    def send_default_headers(self):
        """发送默认响应头"""
        self.send_header('Server', self.server_header)
        if self.x_powered_by:
            self.send_header('X-Powered-By', self.x_powered_by)
    
    def get_homepage(self):
        """获取首页内容 - 子类应该重写此方法"""
        return f"<html><body><h1>{self.cms_name} {self.cms_version}</h1></body></html>"
    
    def handle_get(self):
        """处理GET请求"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # 检查默认文件
        if path in self.default_files:
            content = self.default_files[path]
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content if isinstance(content, bytes) else content.encode('utf-8'))
            return
        
        # 首页
        if path == '/' or path == '/index.php' or path == '/index.html':
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(self.get_homepage().encode('utf-8'))
            return
        
        # 其他路径 - 子类可以扩展
        self.handle_specific_paths(path)
    
    def handle_specific_paths(self, path):
        """处理特定路径 - 子类可以重写"""
        self.send_file_not_found()
    
    def _get_content_type(self, path):
        """根据文件扩展名获取Content-Type"""
        if path.endswith('.html') or path.endswith('.htm'):
            return 'text/html; charset=utf-8'
        elif path.endswith('.txt'):
            return 'text/plain; charset=utf-8'
        elif path.endswith('.css'):
            return 'text/css'
        elif path.endswith('.js'):
            return 'application/javascript'
        elif path.endswith('.png'):
            return 'image/png'
        elif path.endswith('.jpg') or path.endswith('.jpeg'):
            return 'image/jpeg'
        elif path.endswith('.gif'):
            return 'image/gif'
        elif path.endswith('.xml'):
            return 'application/xml'
        elif path.endswith('.json'):
            return 'application/json'
        else:
            return 'application/octet-stream'
    
    def do_GET(self):
        """处理GET请求"""
        self.handle_get()
    
    def do_POST(self):
        """处理POST请求"""
        self.handle_get()


class WordPressMockHandler(CMSMockHandler):
    """WordPress模拟处理器"""
    
    cms_name = "WordPress"
    cms_version = "6.4.2"
    server_header = "Apache/2.4.58 (Ubuntu)"
    x_powered_by = "PHP/8.2.12"
    
    def __init__(self, *args, **kwargs):
        # 初始化默认文件
        self.default_files = {
            '/license.txt': self._generate_license_txt(),
            '/readme.html': self._generate_readme_html(),
            '/wp-config.php': b"<?php\n// WordPress configuration\n",
        }
        super().__init__(*args, **kwargs)
    
    def _generate_license_txt(self):
        """生成WordPress license.txt内容"""
        return b"""WordPress - Web publishing software

Copyright 2001-2023 by the contributors:
- WordPress Core Contributors

This program is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 2 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA  02110-1301  USA
"""
    
    def _generate_readme_html(self):
        """生成WordPress readme.html内容"""
        return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
    <meta charset="UTF-8" />
    <title>WordPress {self.cms_version}</title>
</head>
<body>
    <h1 id="logo" style="text-align: center">
        <img alt="WordPress" src="wp-includes/images/w-logo-blue-white-bg.png" />
        <br />
        Version {self.cms_version}
    </h1>
    <p style="text-align: center">Semantic Personal Publishing Platform</p>

    <h2>First Things First</h2>
    <p>Welcome. WordPress is a very special project to me. Every developer and contributor adds something unique to the mix, and together we create something beautiful that I'm proud to be a part of. Thousands of hours have gone into WordPress, and we're dedicated to making it better every day. Thank you for making it part of your world.</p>
    <p style="text-align: right">&#8212; Matt Mullenweg</p>

    <h2>Installation: Famous 5-minute install</h2>
    <ol>
        <li>Unzip the package in an empty directory and upload everything.</li>
        <li>Open <span class="file"><a href="wp-admin/install.php">wp-admin/install.php</a></span> in your browser. It will take you through the process to set up a <code>wp-config.php</code> file with your database connection details.</li>
    </ol>
</body>
</html>
""".encode('utf-8')
    
    def get_homepage(self):
        """获取WordPress首页"""
        return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name='robots' content='max-image-preview:large' />
    <meta name="generator" content="WordPress {self.cms_version}" />
    <title>Test WordPress Site</title>
    <link rel='stylesheet' id='wp-block-library-css'  href='/wp-includes/css/dist/block-library/style.min.css' type='text/css' media='all' />
    <link rel='stylesheet' id='twentytwentyfour-style-css'  href='/wp-content/themes/twentytwentyfour/style.css' type='text/css' media='all' />
</head>
<body class="home blog logged-in admin-bar no-customize-support">
    <div id="page" class="site">
        <header id="masthead" class="site-header">
            <div class="site-branding">
                <h1 class="site-title"><a href="http://localhost:8001/" rel="home">Test WordPress</a></h1>
                <p class="site-description">Just another WordPress site</p>
            </div>
        </header>
        <main id="primary" class="site-main">
            <article class="post">
                <header class="entry-header">
                    <h2 class="entry-title">Hello World!</h2>
                </header>
                <div class="entry-content">
                    <p>Welcome to WordPress. This is your first post. Edit or delete it, then start writing!</p>
                </div>
            </article>
        </main>
    </div>
    <script src='/wp-includes/js/jquery/jquery.min.js'></script>
</body>
</html>
"""
    
    def handle_specific_paths(self, path):
        """处理WordPress特定路径"""
        # wp-admin路径
        if path.startswith('/wp-admin/'):
            self.send_response(302)
            self.send_default_headers()
            self.send_header('Location', '/wp-login.php?redirect_to=' + path)
            self.end_headers()
            return
        
        # wp-includes路径
        if path.startswith('/wp-includes/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"// Empty file for testing")
            return
        
        # wp-content路径
        if path.startswith('/wp-content/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"/* Empty file for testing */")
            return
        
        # xmlrpc.php
        if path == '/xmlrpc.php':
            self.send_response(405)
            self.send_default_headers()
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(b"XML-RPC server accepts POST requests only.")
            return
        
        super().handle_specific_paths(path)


class DrupalMockHandler(CMSMockHandler):
    """Drupal模拟处理器"""
    
    cms_name = "Drupal"
    cms_version = "10.1.6"
    server_header = "Apache/2.4.58 (Ubuntu)"
    x_powered_by = "PHP/8.2.12"
    
    def __init__(self, *args, **kwargs):
        self.default_files = {
            '/CHANGELOG.txt': self._generate_changelog_txt(),
            '/README.txt': self._generate_readme_txt(),
            '/LICENSE.txt': self._generate_license_txt(),
        }
        super().__init__(*args, **kwargs)
    
    def _generate_changelog_txt(self):
        """生成Drupal CHANGELOG.txt内容"""
        return f"""Drupal {self.cms_version}, {time.strftime('%Y-%m-%d')}
------------------------
- Fixed security issues.
- Improved performance.
- Bug fixes.

Drupal 10.0.0, 2022-12-14
---------------------------
- Initial release of Drupal 10.
- PHP 8.1 minimum requirement.
- New front-end theme Olivero.
- New admin theme Claro.
""".encode('utf-8')
    
    def _generate_readme_txt(self):
        """生成Drupal README.txt内容"""
        return f"""Drupal {self.cms_version} README
===================

CONTENTS OF THIS FILE
---------------------
 * About Drupal
 * Configuration and features
 * Installation
 * Appearance
 * Developing for Drupal

ABOUT DRUPAL
------------
Drupal is an open source content management platform supporting a
variety of websites ranging from personal weblogs to large
community-driven sites. Drupal is developed and maintained by a
global community.

For more information, see the Drupal website at
https://www.drupal.org.
""".encode('utf-8')
    
    def _generate_license_txt(self):
        """生成Drupal LICENSE.txt内容"""
        return b"""                    GNU GENERAL PUBLIC LICENSE
                       Version 2, June 1991

 Copyright (C) 1989, 1991 Free Software Foundation, Inc.
     51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA
 Everyone is permitted to copy and distribute verbatim copies
 of this license document, but changing it is not allowed.

                            Preamble

  The licenses for most software are designed to take away your
freedom to share and change it.  By contrast, the GNU General Public
License is intended to guarantee your freedom to share and change free
software--to make sure the software is free for all its users.  This
General Public License applies to most of the Free Software
Foundation's software and to any other program whose authors commit to
using it.  (Some other Free Software Foundation software is covered by
the GNU Lesser General Public License instead.)  You can apply it to
your programs, too.
"""
    
    def get_homepage(self):
        """获取Drupal首页"""
        return f"""<!DOCTYPE html>
<html lang="en" dir="ltr" prefix="content: http://purl.org/rss/1.0/modules/content/ dc: http://purl.org/dc/terms/ foaf: http://xmlns.com/foaf/0.1/ og: http://ogp.me/ns# rdfs: http://www.w3.org/2000/01/rdf-schema# sioc: http://rdfs.org/sioc/ns# sioct: http://rdfs.org/sioc/types# skos: http://www.w3.org/2004/02/skos/core# xsd: http://www.w3.org/2001/XMLSchema#">
<head>
    <meta charset="utf-8" />
    <meta name="Generator" content="Drupal {self.cms_version} (https://www.drupal.org)" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Test Drupal Site | Drupal</title>
    <link rel="stylesheet" media="all" href="/sites/default/files/css/css_abc123.css" />
    <link rel="stylesheet" media="all" href="/core/themes/olivero/css/base/base.css" />
</head>
<body class="path-frontpage">
    <div id="page-wrapper">
        <div id="page">
            <header id="header" role="banner">
                <div class="section clearfix">
                    <a href="/" title="Home" rel="home" id="logo">
                        <img src="/core/themes/olivero/logo.svg" alt="Home" />
                    </a>
                    <div id="name-and-slogan">
                        <h1 id="site-name">
                            <a href="/" title="Home" rel="home">Test Drupal</a>
                        </h1>
                    </div>
                </div>
            </header>
            <div id="main-wrapper">
                <div id="main" class="clearfix">
                    <div id="content" class="column">
                        <section>
                            <a id="main-content"></a>
                            <div class="region region-content">
                                <article class="node clearfix">
                                    <h2><a href="/node/1" rel="bookmark">Welcome to Drupal</a></h2>
                                    <div class="content">
                                        <p>Welcome to your new Drupal website!</p>
                                    </div>
                                </article>
                            </div>
                        </section>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="/core/misc/drupal.js"></script>
</body>
</html>
"""
    
    def handle_specific_paths(self, path):
        """处理Drupal特定路径"""
        # X-Drupal-Cache响应头
        if path == '/':
            # 首页已经处理，但添加额外的头
            pass
        
        # sites/default路径
        if path.startswith('/sites/default/'):
            self.send_response(200)
            self.send_header('X-Drupal-Cache', 'HIT')
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"/* Drupal CSS/JS file */")
            return
        
        # core路径
        if path.startswith('/core/'):
            self.send_response(200)
            self.send_header('X-Generator', f'Drupal {self.cms_version} (https://www.drupal.org)')
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"// Drupal core file")
            return
        
        # install.php
        if path == '/install.php':
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(b"<html><body><h1>Drupal Installation</h1></body></html>")
            return
        
        super().handle_specific_paths(path)


class JoomlaMockHandler(CMSMockHandler):
    """Joomla模拟处理器"""
    
    cms_name = "Joomla"
    cms_version = "5.0.1"
    server_header = "Apache/2.4.58 (Ubuntu)"
    x_powered_by = "PHP/8.2.12"
    
    def __init__(self, *args, **kwargs):
        self.default_files = {
            '/README.txt': self._generate_readme_txt(),
            '/LICENSE.txt': self._generate_license_txt(),
            '/administrator/README.txt': self._generate_admin_readme_txt(),
        }
        super().__init__(*args, **kwargs)
    
    def _generate_readme_txt(self):
        """生成Joomla README.txt内容"""
        return f"""Joomla! {self.cms_version} README
================

WHAT IS Joomla?
----------------
Joomla! is a Content Management System (CMS) which enables you to build
Web sites and powerful online applications. It is free and open-source
software distributed under the GNU General Public License version 2 or
later.

Joomla! is written in PHP, uses object-oriented programming (OOP) and
software design patterns, stores data in a database such as MySQL,
and includes features such as page caching, RSS feeds, printable
versions of pages, news flashes, blogs, search, and support for
language internationalization.

For more information about Joomla!, please visit the official Joomla!
website at https://www.joomla.org/.
""".encode('utf-8')
    
    def _generate_license_txt(self):
        """生成Joomla LICENSE.txt内容"""
        return b"""                    GNU GENERAL PUBLIC LICENSE
                       Version 2, June 1991

 Copyright (C) 1989, 1991 Free Software Foundation, Inc.
     51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA
 Everyone is permitted to copy and distribute verbatim copies
 of this license document, but changing it is not allowed.

Joomla! Copyright Notice
-------------------------
Copyright (C) 2005 - 2023 Open Source Matters, Inc. All rights reserved.

Joomla! is free software. You can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 2 of the License, or
(at your option) any later version.

See LICENSE and COPYRIGHT files for details.
"""
    
    def _generate_admin_readme_txt(self):
        """生成Joomla administrator README.txt"""
        return b"""This directory contains the Joomla! Administrator application.

WARNING: Do not remove or rename this directory.
"""
    
    def get_homepage(self):
        """获取Joomla首页"""
        return f"""<!DOCTYPE html>
<html lang="en-gb" dir="ltr">
<head>
    <meta charset="utf-8" />
    <meta name="generator" content="Joomla! - Open Source Content Management" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Test Joomla Site</title>
    <link href="/templates/cassiopeia/css/template.min.css" rel="stylesheet" />
    <link href="/media/system/css/joomla-fontawesome.min.css" rel="stylesheet" />
</head>
<body class="site com_content view-featured no-layout itemid-101 home">
    <div class="site-grid">
        <header class="container-header">
            <div class="header">
                <div class="navbar-brand">
                    <a class="brand-logo" href="/">
                        <img src="/images/joomla_black.png" alt="Test Joomla" />
                    </a>
                </div>
            </div>
        </header>
        <div class="grid-child container-component">
            <main class="content-component">
                <div class="blog-featured">
                    <div class="items-leading">
                        <div class="leading-0 item item__module">
                            <div class="page-header">
                                <h2>Welcome to Joomla!</h2>
                            </div>
                            <div class="item-content">
                                <p>Congratulations! You have a Joomla! site!</p>
                                <p>Joomla! is a free and open source framework for publishing web content.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    </div>
    <script src="/media/system/js/core.min.js"></script>
    <script src="/media/vendor/jquery/js/jquery.min.js"></script>
</body>
</html>
"""
    
    def handle_specific_paths(self, path):
        """处理Joomla特定路径"""
        # administrator路径
        if path.startswith('/administrator/'):
            if path == '/administrator/' or path == '/administrator/index.php':
                self.send_response(200)
                self.send_default_headers()
                self.send_header('Content-Type', 'text/html')
                self.end_headers()
                self.wfile.write(f"""
<!DOCTYPE html>
<html>
<head><title>Joomla! Administrator</title></head>
<body>
<h1>Joomla! {self.cms_version} Administrator Login</h1>
</body>
</html>
""".encode('utf-8'))
                return
            else:
                self.send_response(200)
                self.send_default_headers()
                self.send_header('Content-Type', self._get_content_type(path))
                self.end_headers()
                self.wfile.write(b"/* Joomla admin file */")
                return
        
        # components路径
        if path.startswith('/components/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"/* Joomla component file */")
            return
        
        # templates路径
        if path.startswith('/templates/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"/* Joomla template file */")
            return
        
        # modules路径
        if path.startswith('/modules/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"/* Joomla module file */")
            return
        
        # installation路径
        if path.startswith('/installation/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(b"<html><body><h1>Joomla Installation</h1></body></html>")
            return
        
        super().handle_specific_paths(path)


class ThinkPHPMockHandler(CMSMockHandler):
    """ThinkPHP模拟处理器"""
    
    cms_name = "ThinkPHP"
    cms_version = "6.1.0"
    server_header = "Apache/2.4.58 (Ubuntu)"
    x_powered_by = "ThinkPHP/6.1.0"
    
    def __init__(self, *args, **kwargs):
        self.default_files = {
            '/README.md': self._generate_readme_md(),
            '/LICENSE.txt': self._generate_license_txt(),
        }
        super().__init__(*args, **kwargs)
    
    def _generate_readme_md(self):
        """生成ThinkPHP README.md内容"""
        return f"""# ThinkPHP {self.cms_version}

## 简介

ThinkPHP 是一个免费开源的，快速、简单的面向对象的轻量级PHP开发框架，是为了敏捷WEB应用开发和简化企业应用开发而诞生的。ThinkPHP从诞生以来一直秉承简洁实用的设计原则，在保持出色的性能和至简的代码的同时，也注重易用性。遵循Apache2开源许可协议发布，意味着你可以免费使用ThinkPHP，甚至允许把你基于ThinkPHP开发的应用开源或商业产品发布/销售。

## 安装

使用composer安装：

```bash
composer create-project topthink/think tp
```

## 特性

- 基于MVC和面向对象的开发思想
- 支持多种数据库驱动
- 完善的缓存机制
- 强大的路由功能
- 内置模板引擎
- RESTful支持
- 中间件支持
- 依赖注入容器

## 官方网站

https://www.thinkphp.cn

## 许可证

Apache License Version 2.0, January 2004
""".encode('utf-8')
    
    def _generate_license_txt(self):
        """生成ThinkPHP LICENSE.txt内容"""
        return b"""Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

Copyright 2006-2023 liu21st <liu21st@gmail.com>

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""
    
    def get_homepage(self):
        """获取ThinkPHP首页"""
        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ThinkPHP - 为API开发设计的高性能框架</title>
    <style>
        body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; }}
        h1 {{ color: #6AB43E; }}
        .version {{ color: #999; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="think-container">
        <h1>ThinkPHP {self.cms_version}</h1>
        <p class="version">基于PHP {self._get_php_version()} 的高性能框架</p>
        <div class="think-info">
            <p>为API开发设计的高性能PHP框架</p>
            <p>ThinkPHP - 12年匠心打造</p>
        </div>
        <div class="think-error" style="display: none;">
            <p>SQLSTATE[HY000] [2002] Connection refused</p>
            <p class="file">/app/vendor/topthink/think-orm/src/db/Connection.php</p>
            <p class="line">Line: 588</p>
        </div>
    </div>
    <script src="/static/js/jquery.min.js"></script>
</body>
</html>
"""
    
    def _get_php_version(self):
        """获取模拟的PHP版本"""
        return "8.2.12"
    
    def handle_specific_paths(self, path):
        """处理ThinkPHP特定路径"""
        # 入口文件
        if path == '/index.php' or path == '/index.php?s=':
            self.send_response(200)
            self.send_header('X-Powered-By', f'ThinkPHP/{self.cms_version}')
            self.send_default_headers()
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(self.get_homepage().encode('utf-8'))
            return
        
        # Runtime路径
        if path.startswith('/Runtime/'):
            # 日志路径
            if path.startswith('/Runtime/Logs/'):
                self.send_response(200)
                self.send_default_headers()
                self.send_header('Content-Type', 'text/plain')
                self.end_headers()
                self.wfile.write(f"""
ThinkPHP {self.cms_version} Log
---------------------------
[ INFO ] Router initialized
[ INFO ] Request received
[ DEBUG ] SQL: SELECT * FROM users
[ ERROR ] variable type error
""".encode('utf-8'))
                return
            else:
                self.send_response(200)
                self.send_default_headers()
                self.send_header('Content-Type', 'text/plain')
                self.end_headers()
                self.wfile.write(b"// ThinkPHP runtime file")
                return
        
        # static路径
        if path.startswith('/static/'):
            self.send_response(200)
            self.send_default_headers()
            self.send_header('Content-Type', self._get_content_type(path))
            self.end_headers()
            self.wfile.write(b"/* Static file */")
            return
        
        # app路径
        if path.startswith('/app/'):
            self.send_response(403)
            self.send_default_headers()
            self.end_headers()
            self.wfile.write(b"Forbidden")
            return
        
        super().handle_specific_paths(path)


def create_server(port, handler_class):
    """创建HTTP服务器"""
    server = HTTPServer(('127.0.0.1', port), handler_class)
    return server


def run_servers():
    """运行所有模拟服务器"""
    servers = [
        (8001, WordPressMockHandler, "WordPress"),
        (8002, DrupalMockHandler, "Drupal"),
        (8003, JoomlaMockHandler, "Joomla"),
        (8004, ThinkPHPMockHandler, "ThinkPHP"),
    ]
    
    print("=" * 60)
    print("CMS模拟服务器")
    print("=" * 60)
    
    server_threads = []
    
    for port, handler, name in servers:
        try:
            server = create_server(port, handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            server_threads.append((server, name, port))
            print(f"[OK] {name} 运行在 http://127.0.0.1:{port}")
        except Exception as e:
            print(f"[FAIL] 无法启动 {name}: {e}")
    
    if not server_threads:
        print("\n错误: 没有成功启动任何服务器")
        return
    
    print("\n" + "-" * 60)
    print("提示:")
    print("  - 使用以下命令测试各站点:")
    print(f"    python3 cms_fingerprinter.py -u http://127.0.0.1:8001/ (WordPress)")
    print(f"    python3 cms_fingerprinter.py -u http://127.0.0.1:8002/ (Drupal)")
    print(f"    python3 cms_fingerprinter.py -u http://127.0.0.1:8003/ (Joomla)")
    print(f"    python3 cms_fingerprinter.py -u http://127.0.0.1:8004/ (ThinkPHP)")
    print("  - 按 Ctrl+C 停止所有服务器")
    print("-" * 60)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n正在停止服务器...")
        for server, name, port in server_threads:
            try:
                server.shutdown()
                print(f"[停止] {name} (端口 {port})")
            except:
                pass
        print("所有服务器已停止")


def generate_hash_report():
    """生成哈希报告"""
    print("\n" + "=" * 60)
    print("默认文件哈希报告")
    print("=" * 60)
    
    handlers = [
        WordPressMockHandler,
        DrupalMockHandler,
        JoomlaMockHandler,
        ThinkPHPMockHandler,
    ]
    
    for handler_class in handlers:
        # 创建临时实例以访问default_files
        # 注意：这需要一些技巧，因为handler需要request参数
        # 让我们直接调用生成方法
        
        print(f"\n【{handler_class.cms_name} {handler_class.cms_version}】")
        
        # 创建临时实例来获取文件内容
        try:
            # 创建一个模拟服务器来获取文件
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
                print(f"    可用于指纹库的格式:")
                print(f"      pattern=\"{path}:{md5}\" (MD5)")
                print(f"      pattern=\"{path}:sha1:{sha1}\" (SHA1)")
                
        except Exception as e:
            print(f"  错误: {e}")


if __name__ == "__main__":
    import time
    
    # 首先生成哈希报告
    generate_hash_report()
    
    print("\n" + "=" * 60)
    print("是否启动模拟服务器？(y/n)")
    print("=" * 60)
    
    try:
        choice = input("请选择 (y/n): ").strip().lower()
        if choice == 'y' or choice == 'yes':
            run_servers()
        else:
            print("已取消启动服务器")
    except KeyboardInterrupt:
        print("\n已取消")
