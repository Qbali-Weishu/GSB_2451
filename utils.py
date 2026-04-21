#!/usr/bin/env python3
"""
工具模块 - 包含中文字体配置、数据验证等通用功能
"""

import platform
import os
import warnings
import sys
from typing import Dict, Optional, List, Tuple


def configure_chinese_font() -> bool:
    """
    配置matplotlib中文字体支持
    
    只检查 Noto Sans CJK SC 字体，如果找不到就报错退出。
    
    返回:
        True: 配置成功
        False: 配置失败（但不会抛出异常）
    
    异常:
        SystemExit: 如果找不到字体，会直接退出程序
    """
    import matplotlib.pyplot as plt
    from matplotlib import rcParams
    from matplotlib.font_manager import findfont, FontProperties
    
    noto_fonts = [
        'Noto Sans CJK SC',
        'Noto Sans SC',
        'Noto Sans CJK TC',
        'Noto Sans TC',
    ]
    
    selected_font = None
    
    for font_name in noto_fonts:
        try:
            font_path = findfont(FontProperties(family=[font_name]))
            if 'DejaVu' not in font_path:
                selected_font = font_name
                print(f"✓ 找到中文字体: {font_name}")
                break
        except Exception:
            continue
    
    if selected_font:
        rcParams['font.family'] = 'sans-serif'
        rcParams['font.sans-serif'] = [selected_font] + rcParams['font.sans-serif']
        rcParams['axes.unicode_minus'] = False
        rcParams['font.size'] = 11
        return True
    else:
        print("\n" + "=" * 60)
        print("错误：未找到中文字体！")
        print("=" * 60)
        print("\n请安装 Noto Sans CJK SC 字体：")
        print("")
        print("macOS:")
        print("  brew install --cask font-noto-sans-cjk-sc")
        print("  或从 Google Fonts 下载安装 Noto Sans SC")
        print("")
        print("Ubuntu/Debian:")
        print("  sudo apt install fonts-noto-cjk")
        print("")
        print("CentOS/RHEL:")
        print("  sudo yum install google-noto-sans-cjk-fonts")
        print("")
        print("Windows:")
        print("  从 Google Fonts 下载 Noto Sans SC 并安装")
        print("=" * 60 + "\n")
        sys.exit(1)


def validate_profit_data(data: Dict[str, float], year_name: str = "数据") -> Optional[str]:
    """
    验证利润表数据的有效性
    
    参数:
        data: 利润表数据字典
        year_name: 数据年份/名称，用于错误提示
        
    返回:
        如果验证通过返回None，否则返回错误信息
    """
    required_fields = ['revenue', 'cost', 'sales_expense', 
                      'admin_expense', 'finance_expense', 'net_profit']
    
    for field in required_fields:
        if field not in data:
            return f"{year_name}缺少必要字段: {field}"
        if not isinstance(data[field], (int, float)):
            return f"{year_name}字段 '{field}' 必须是数字类型"
    
    if data['revenue'] <= 0:
        return f"{year_name}收入必须大于0（当前值: {data['revenue']}）"
    
    if data['cost'] < 0:
        return f"{year_name}成本不能为负数（当前值: {data['cost']}）"
    
    if data['sales_expense'] < 0:
        return f"{year_name}销售费用不能为负数（当前值: {data['sales_expense']}）"
    
    if data['admin_expense'] < 0:
        return f"{year_name}管理费用不能为负数（当前值: {data['admin_expense']}）"
    
    if data['finance_expense'] < 0:
        return f"{year_name}财务费用不能为负数（当前值: {data['finance_expense']}）"
    
    return None


def format_percentage(value: float, decimals: int = 2, include_sign: bool = True) -> str:
    """
    格式化百分比值
    
    参数:
        value: 小数值（如0.05表示5%）
        decimals: 小数位数
        include_sign: 是否包含正负号
        
    返回:
        格式化后的百分比字符串
    """
    if include_sign:
        return f"{value * 100:+.{decimals}f}%"
    else:
        return f"{value * 100:.{decimals}f}%"


def check_negative_net_margin(year1_data: Dict[str, float], 
                              year2_data: Dict[str, float]) -> Dict:
    """
    检查负净利率场景
    
    参数:
        year1_data: 去年数据
        year2_data: 今年数据
        
    返回:
        包含检查结果的字典
    """
    year1_margin = year1_data['net_profit'] / year1_data['revenue'] if year1_data['revenue'] > 0 else 0
    year2_margin = year2_data['net_profit'] / year2_data['revenue'] if year2_data['revenue'] > 0 else 0
    
    result = {
        'year1_negative': year1_margin < 0,
        'year2_negative': year2_margin < 0,
        'year1_margin': year1_margin,
        'year2_margin': year2_margin,
        'warnings': []
    }
    
    if year1_margin < 0:
        result['warnings'].append(f"⚠️ 去年净利率为负数: {year1_margin * 100:.2f}%")
    
    if year2_margin < 0:
        result['warnings'].append(f"⚠️ 今年净利率为负数: {year2_margin * 100:.2f}%")
    
    return result
