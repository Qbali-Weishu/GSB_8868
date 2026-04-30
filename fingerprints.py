#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMS指纹库
包含常见CMS、框架、服务器的指纹规则
"""

from cms_fingerprinter import Fingerprint, FingerprintType


def get_fingerprints() -> list:
    """获取所有指纹规则"""
    fingerprints = []
    
    # ==================== WordPress ====================
    # 元标签指纹
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.META,
        pattern="name=\"generator\"",
        confidence=0.9,
        description="WordPress generator meta标签"
    ))
    
    # 内容指纹 - WordPress特有路径
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"wp-content|wp-includes|wp-admin",
        confidence=0.85,
        description="页面包含WordPress特有路径"
    ))
    
    # 内容指纹 - WordPress版本
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"WordPress\s+[\d.]+",
        confidence=0.95,
        description="页面包含WordPress版本信息"
    ))
    
    # 路径指纹 - readme.html
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/readme.html",
        confidence=0.9,
        description="WordPress默认readme.html文件"
    ))
    
    # 路径指纹 - wp-config.php
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/wp-config.php",
        confidence=0.95,
        description="WordPress配置文件"
    ))
    
    # 路径指纹 - wp-admin
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/wp-admin/",
        confidence=0.95,
        description="WordPress管理后台路径"
    ))
    
    # 路径指纹 - xmlrpc.php
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/xmlrpc.php",
        confidence=0.8,
        description="WordPress XML-RPC接口"
    ))
    
    # 文件哈希指纹 - WordPress 5.8 license.txt
    fingerprints.append(Fingerprint(
        cms_name="wordpress",
        cms_version="5.8",
        fingerprint_type=FingerprintType.FILE_HASH,
        pattern="/license.txt:d677e836614e7042022d562ea052257",
        confidence=0.95,
        description="WordPress 5.8 license.txt MD5哈希"
    ))
    
    # ==================== Drupal ====================
    # 元标签指纹
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.META,
        pattern="name=\"Generator\" content=\"Drupal",
        confidence=0.95,
        description="Drupal generator meta标签"
    ))
    
    # 内容指纹 - Drupal特有路径
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"sites/default|modules/|themes/",
        confidence=0.75,
        description="页面包含Drupal特有路径"
    ))
    
    # 内容指纹 - Drupal版本
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Drupal\s+[\d.]+",
        confidence=0.9,
        description="页面包含Drupal版本信息"
    ))
    
    # 响应头指纹 - X-Drupal-Cache
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="X-Drupal-Cache:.*",
        confidence=0.9,
        description="Drupal缓存响应头"
    ))
    
    # 响应头指纹 - X-Generator
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="X-Generator:.*Drupal",
        confidence=0.95,
        description="Drupal X-Generator响应头"
    ))
    
    # 路径指纹 - CHANGELOG.txt
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/CHANGELOG.txt",
        confidence=0.85,
        description="Drupal更新日志文件"
    ))
    
    # 路径指纹 - install.php
    fingerprints.append(Fingerprint(
        cms_name="drupal",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/install.php",
        confidence=0.8,
        description="Drupal安装文件"
    ))
    
    # ==================== Joomla ====================
    # 元标签指纹
    fingerprints.append(Fingerprint(
        cms_name="joomla",
        cms_version=None,
        fingerprint_type=FingerprintType.META,
        pattern="name=\"generator\" content=\"Joomla",
        confidence=0.95,
        description="Joomla generator meta标签"
    ))
    
    # 内容指纹 - Joomla特有路径
    fingerprints.append(Fingerprint(
        cms_name="joomla",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"components/|modules/|templates/|administrator/",
        confidence=0.7,
        description="页面包含Joomla特有路径"
    ))
    
    # 内容指纹 - Joomla版本
    fingerprints.append(Fingerprint(
        cms_name="joomla",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Joomla!\s+[\d.]+",
        confidence=0.9,
        description="页面包含Joomla版本信息"
    ))
    
    # 路径指纹 - administrator
    fingerprints.append(Fingerprint(
        cms_name="joomla",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/administrator/",
        confidence=0.9,
        description="Joomla管理后台路径"
    ))
    
    # 路径指纹 - installation
    fingerprints.append(Fingerprint(
        cms_name="joomla",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/installation/",
        confidence=0.8,
        description="Joomla安装目录"
    ))
    
    # 路径指纹 - README.txt
    fingerprints.append(Fingerprint(
        cms_name="joomla",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/README.txt",
        confidence=0.75,
        description="Joomla README文件"
    ))
    
    # ==================== ThinkPHP ====================
    # 响应头指纹 - ThinkPHP
    fingerprints.append(Fingerprint(
        cms_name="thinkphp",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="X-Powered-By:.*ThinkPHP",
        confidence=0.95,
        description="ThinkPHP X-Powered-By响应头"
    ))
    
    # 内容指纹 - ThinkPHP错误页面
    fingerprints.append(Fingerprint(
        cms_name="thinkphp",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"ThinkPHP|Think\s+PHP|variable\s+type\s+error",
        confidence=0.85,
        description="ThinkPHP错误页面特征"
    ))
    
    # 内容指纹 - ThinkPHP版本
    fingerprints.append(Fingerprint(
        cms_name="thinkphp",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"ThinkPHP[^\d]*([\d.]+)",
        confidence=0.9,
        description="ThinkPHP版本信息"
    ))
    
    # 路径指纹 - ThinkPHP默认路径
    fingerprints.append(Fingerprint(
        cms_name="thinkphp",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/index.php?s=",
        confidence=0.7,
        description="ThinkPHP PATHINFO模式"
    ))
    
    # 路径指纹 - ThinkPHP日志
    fingerprints.append(Fingerprint(
        cms_name="thinkphp",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/Runtime/Logs/",
        confidence=0.8,
        description="ThinkPHP日志目录"
    ))
    
    # ==================== Typecho ====================
    # 元标签指纹
    fingerprints.append(Fingerprint(
        cms_name="typecho",
        cms_version=None,
        fingerprint_type=FingerprintType.META,
        pattern="name=\"generator\" content=\"Typecho",
        confidence=0.95,
        description="Typecho generator meta标签"
    ))
    
    # 内容指纹 - Typecho特有路径
    fingerprints.append(Fingerprint(
        cms_name="typecho",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"usr/|admin/|index\.php/action/",
        confidence=0.75,
        description="页面包含Typecho特有路径"
    ))
    
    # 内容指纹 - Typecho版本
    fingerprints.append(Fingerprint(
        cms_name="typecho",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Typecho\s+[\d.]+",
        confidence=0.9,
        description="页面包含Typecho版本信息"
    ))
    
    # 路径指纹 - admin
    fingerprints.append(Fingerprint(
        cms_name="typecho",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/admin/",
        confidence=0.85,
        description="Typecho管理后台路径"
    ))
    
    # 路径指纹 - install.php
    fingerprints.append(Fingerprint(
        cms_name="typecho",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/install.php",
        confidence=0.8,
        description="Typecho安装文件"
    ))
    
    # ==================== Discuz! ====================
    # 内容指纹 - Discuz特有路径
    fingerprints.append(Fingerprint(
        cms_name="discuz",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"forum\.php|source/|data/|uc_server/",
        confidence=0.8,
        description="页面包含Discuz特有路径"
    ))
    
    # 内容指纹 - Discuz版本
    fingerprints.append(Fingerprint(
        cms_name="discuz",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Discuz[!X]?\s*[\d.]+",
        confidence=0.9,
        description="Discuz版本信息"
    ))
    
    # 元标签指纹
    fingerprints.append(Fingerprint(
        cms_name="discuz",
        cms_version=None,
        fingerprint_type=FingerprintType.META,
        pattern="name=\"author\" content=\"Discuz",
        confidence=0.9,
        description="Discuz author meta标签"
    ))
    
    # 路径指纹 - api
    fingerprints.append(Fingerprint(
        cms_name="discuz",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/api/",
        confidence=0.75,
        description="Discuz API目录"
    ))
    
    # 路径指纹 - config
    fingerprints.append(Fingerprint(
        cms_name="discuz",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/config/",
        confidence=0.8,
        description="Discuz配置目录"
    ))
    
    # ==================== DedeCMS (织梦) ====================
    # 内容指纹 - DedeCMS特有路径
    fingerprints.append(Fingerprint(
        cms_name="dedecms",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"plus/|dede/|templets/|uploads/",
        confidence=0.8,
        description="页面包含DedeCMS特有路径"
    ))
    
    # 内容指纹 - DedeCMS版本
    fingerprints.append(Fingerprint(
        cms_name="dedecms",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"织梦内容管理系统|DedeCMS|Powered by DedeCms",
        confidence=0.9,
        description="DedeCMS版权信息"
    ))
    
    # 路径指纹 - dede
    fingerprints.append(Fingerprint(
        cms_name="dedecms",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/dede/",
        confidence=0.9,
        description="DedeCMS默认管理后台路径"
    ))
    
    # 路径指纹 - install
    fingerprints.append(Fingerprint(
        cms_name="dedecms",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/install/",
        confidence=0.75,
        description="DedeCMS安装目录"
    ))
    
    # ==================== ECShop ====================
    # 内容指纹 - ECShop特有路径
    fingerprints.append(Fingerprint(
        cms_name="ecshop",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"themes/|data/|images/upload/",
        confidence=0.7,
        description="页面包含ECShop特有路径"
    ))
    
    # 内容指纹 - ECShop版本
    fingerprints.append(Fingerprint(
        cms_name="ecshop",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"ECSHOP|Powered by ECShop",
        confidence=0.9,
        description="ECShop版权信息"
    ))
    
    # 路径指纹 - admin
    fingerprints.append(Fingerprint(
        cms_name="ecshop",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/admin/",
        confidence=0.75,
        description="ECShop管理后台路径"
    ))
    
    # ==================== 服务器指纹 ====================
    
    # Apache
    fingerprints.append(Fingerprint(
        cms_name="apache",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*Apache",
        confidence=0.95,
        description="Apache Server响应头"
    ))
    
    # Nginx
    fingerprints.append(Fingerprint(
        cms_name="nginx",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*nginx",
        confidence=0.95,
        description="Nginx Server响应头"
    ))
    
    # IIS
    fingerprints.append(Fingerprint(
        cms_name="iis",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*IIS|Server:.*Microsoft-IIS",
        confidence=0.95,
        description="IIS Server响应头"
    ))
    
    # Tomcat
    fingerprints.append(Fingerprint(
        cms_name="tomcat",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*Tomcat|X-Powered-By:.*Tomcat",
        confidence=0.9,
        description="Tomcat响应头"
    ))
    
    # ==================== 框架指纹 ====================
    
    # Laravel
    fingerprints.append(Fingerprint(
        cms_name="laravel",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="X-Powered-By:.*Laravel",
        confidence=0.95,
        description="Laravel X-Powered-By响应头"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="laravel",
        cms_version=None,
        fingerprint_type=FingerprintType.COOKIE,
        pattern="laravel_session",
        confidence=0.9,
        description="Laravel会话Cookie"
    ))
    
    # Spring Boot
    fingerprints.append(Fingerprint(
        cms_name="springboot",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="X-Application-Context:.*",
        confidence=0.85,
        description="Spring Boot应用上下文响应头"
    ))
    
    # ASP.NET
    fingerprints.append(Fingerprint(
        cms_name="asp.net",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern=r"X-Powered-By:.*ASP\.NET|X-AspNet-Version:.*",
        confidence=0.95,
        description="ASP.NET响应头"
    ))
    
    # ==================== 前端框架指纹 ====================
    
    # Vue.js
    fingerprints.append(Fingerprint(
        cms_name="vue",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"vue\.js|vue\.min\.js|v-app|v-\\w+=",
        confidence=0.7,
        description="Vue.js特征"
    ))
    
    # React
    fingerprints.append(Fingerprint(
        cms_name="react",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"react\.js|react\.min\.js|ReactDOM|data-reactroot",
        confidence=0.75,
        description="React特征"
    ))
    
    # Angular
    fingerprints.append(Fingerprint(
        cms_name="angular",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"angular\.js|ng-app|ng-controller|ng-\\w+",
        confidence=0.7,
        description="AngularJS特征"
    ))
    
    # jQuery
    fingerprints.append(Fingerprint(
        cms_name="jquery",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"jquery\.js|jquery\.min\.js|\$\(|\$\.ajax",
        confidence=0.6,
        description="jQuery特征"
    ))
    
    # Bootstrap
    fingerprints.append(Fingerprint(
        cms_name="bootstrap",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"bootstrap\.css|bootstrap\.js|class=\".*container|class=\".*row|class=\".*col-",
        confidence=0.65,
        description="Bootstrap特征"
    ))
    
    # ==================== 更多CMS指纹 ====================
    
    # Phpcms
    fingerprints.append(Fingerprint(
        cms_name="phpcms",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"phpcms|statics/|index\.php\?m=",
        confidence=0.8,
        description="Phpcms特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="phpcms",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/phpcms/",
        confidence=0.9,
        description="Phpcms系统目录"
    ))
    
    # MetInfo
    fingerprints.append(Fingerprint(
        cms_name="metinfo",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"MetInfo|metinfo|templates/met",
        confidence=0.85,
        description="MetInfo特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="metinfo",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/about/",
        confidence=0.6,
        description="MetInfo关于页面路径"
    ))
    
    # Emlog
    fingerprints.append(Fingerprint(
        cms_name="emlog",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"emlog|content/templates/",
        confidence=0.8,
        description="Emlog特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="emlog",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/admin/",
        confidence=0.7,
        description="Emlog管理后台路径"
    ))
    
    # Z-Blog
    fingerprints.append(Fingerprint(
        cms_name="zblog",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Z-Blog|zb_system/",
        confidence=0.85,
        description="Z-Blog特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="zblog",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/zb_system/",
        confidence=0.9,
        description="Z-Blog系统目录"
    ))
    
    # PbootCMS
    fingerprints.append(Fingerprint(
        cms_name="pbootcms",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"PbootCMS|apps/|template/",
        confidence=0.8,
        description="PbootCMS特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="pbootcms",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="X-Powered-By:.*PbootCMS",
        confidence=0.95,
        description="PbootCMS X-Powered-By响应头"
    ))
    
    # Xiuno (修罗)
    fingerprints.append(Fingerprint(
        cms_name="xiuno",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"xiuno|Xiuno|view/",
        confidence=0.8,
        description="Xiuno特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="xiuno",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/xiuno/",
        confidence=0.85,
        description="Xiuno系统目录"
    ))
    
    # PhpWind
    fingerprints.append(Fingerprint(
        cms_name="phpwind",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"phpwind|read\.php|mode\.php",
        confidence=0.8,
        description="PhpWind特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="phpwind",
        cms_version=None,
        fingerprint_type=FingerprintType.PATH,
        pattern="/attachment/",
        confidence=0.7,
        description="PhpWind附件目录"
    ))
    
    # ==================== Java应用服务器 ====================
    
    # JBoss
    fingerprints.append(Fingerprint(
        cms_name="jboss",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*JBoss|X-Powered-By:.*JBoss",
        confidence=0.9,
        description="JBoss响应头"
    ))
    
    # WebLogic
    fingerprints.append(Fingerprint(
        cms_name="weblogic",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*WebLogic|X-Powered-By:.*WebLogic",
        confidence=0.9,
        description="WebLogic响应头"
    ))
    
    # WebSphere
    fingerprints.append(Fingerprint(
        cms_name="websphere",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*WebSphere|X-Powered-By:.*WebSphere",
        confidence=0.9,
        description="WebSphere响应头"
    ))
    
    # GlassFish
    fingerprints.append(Fingerprint(
        cms_name="glassfish",
        cms_version=None,
        fingerprint_type=FingerprintType.HEADER,
        pattern="Server:.*GlassFish|X-Powered-By:.*GlassFish",
        confidence=0.9,
        description="GlassFish响应头"
    ))
    
    # ==================== PHP框架 ====================
    
    # CodeIgniter
    fingerprints.append(Fingerprint(
        cms_name="codeigniter",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"CodeIgniter|index\.php/",
        confidence=0.7,
        description="CodeIgniter特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="codeigniter",
        cms_version=None,
        fingerprint_type=FingerprintType.COOKIE,
        pattern="ci_session",
        confidence=0.85,
        description="CodeIgniter会话Cookie"
    ))
    
    # Yii
    fingerprints.append(Fingerprint(
        cms_name="yii",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Yii\.php|Yii::",
        confidence=0.75,
        description="Yii特征"
    ))
    
    fingerprints.append(Fingerprint(
        cms_name="yii",
        cms_version=None,
        fingerprint_type=FingerprintType.COOKIE,
        pattern="PHPSESSID.*yii|YII_CSRF_TOKEN",
        confidence=0.8,
        description="Yii会话Cookie"
    ))
    
    # CakePHP
    fingerprints.append(Fingerprint(
        cms_name="cakephp",
        cms_version=None,
        fingerprint_type=FingerprintType.COOKIE,
        pattern="CAKEPHP",
        confidence=0.9,
        description="CakePHP会话Cookie"
    ))
    
    # Symfony
    fingerprints.append(Fingerprint(
        cms_name="symfony",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"symfony|app_dev\.php",
        confidence=0.7,
        description="Symfony特征"
    ))
    
    # Zend Framework
    fingerprints.append(Fingerprint(
        cms_name="zend",
        cms_version=None,
        fingerprint_type=FingerprintType.CONTENT,
        pattern=r"Zend|zendframework",
        confidence=0.65,
        description="Zend Framework特征"
    ))
    
    return fingerprints


if __name__ == "__main__":
    fps = get_fingerprints()
    print(f"共加载 {len(fps)} 个指纹规则")
    
    # 按类型分组统计
    type_stats = {}
    cms_stats = {}
    
    for fp in fps:
        fp_type = fp.fingerprint_type.value
        type_stats[fp_type] = type_stats.get(fp_type, 0) + 1
        
        cms_stats[fp.cms_name] = cms_stats.get(fp.cms_name, 0) + 1
    
    print("\n按指纹类型统计:")
    for fp_type, count in type_stats.items():
        print(f"  - {fp_type}: {count} 个")
    
    print("\n按CMS/框架统计:")
    for cms_name, count in sorted(cms_stats.items()):
        print(f"  - {cms_name}: {count} 个")
