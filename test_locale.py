#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语言环境测试脚本
"""
import locale
import os
import sys
from datetime import datetime


def test_locale_settings():
    """测试语言环境设置"""
    print("🔍 测试语言环境设置...")
    print("=" * 50)
    
    # 当前环境变量
    print("📋 当前环境变量:")
    env_vars = ['LANG', 'LC_ALL', 'LC_CTYPE', 'LC_TIME', 'LC_NUMERIC', 'LC_MONETARY']
    for var in env_vars:
        value = os.environ.get(var, '未设置')
        print(f"  {var}: {value}")
    
    print("\n📋 当前locale设置:")
    try:
        current_locale = locale.getlocale()
        print(f"  当前locale: {current_locale}")
        
        # 测试各个分类
        categories = [
            ('LC_ALL', locale.LC_ALL),
            ('LC_CTYPE', locale.LC_CTYPE),
            ('LC_TIME', locale.LC_TIME),
            ('LC_NUMERIC', locale.LC_NUMERIC),
            ('LC_MONETARY', locale.LC_MONETARY)
        ]
        
        for name, category in categories:
            try:
                value = locale.getlocale(category)
                print(f"  {name}: {value}")
            except Exception as e:
                print(f"  {name}: 获取失败 - {e}")
                
    except Exception as e:
        print(f"  获取locale失败: {e}")
    
    print("\n📋 可用的中文locale:")
    try:
        available_locales = locale.locale_alias
        chinese_locales = [loc for loc in available_locales.keys() if 'zh' in loc.lower() or 'chinese' in loc.lower()]
        if chinese_locales:
            for loc in sorted(chinese_locales)[:10]:  # 只显示前10个
                print(f"  {loc}")
        else:
            print("  未找到中文locale")
    except Exception as e:
        print(f"  获取可用locale失败: {e}")
    
    print("\n📋 测试日期时间格式:")
    try:
        now = datetime.now()
        print(f"  默认格式: {now}")
        print(f"  年月日: {now.strftime('%Y年%m月%d日')}")
        print(f"  星期: {now.strftime('%A')}")
    except Exception as e:
        print(f"  日期格式化失败: {e}")
    
    print("\n📋 测试字符编码:")
    try:
        test_string = "测试中文字符串：专武干部管理系统"
        print(f"  UTF-8编码测试: {test_string}")
        print(f"  字符串长度: {len(test_string)}")
        print(f"  系统默认编码: {sys.getdefaultencoding()}")
    except Exception as e:
        print(f"  字符编码测试失败: {e}")


if __name__ == "__main__":
    test_locale_settings()
