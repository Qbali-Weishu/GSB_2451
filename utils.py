#!/usr/bin/env python3
"""
工具模块 - 包含中文字体配置、数据验证等通用功能
"""

import platform
import os
import warnings
from typing import Dict, Optional


def configure_chinese_font():
    """
    配置matplotlib中文字体支持
    
    根据不同操作系统自动选择合适的中文字体：
    - macOS: 华文细黑 / 黑体-简 / Arial Unicode MS
    - Windows: 微软雅黑 / 宋体
    - Linux: 文泉驿微米黑 / Noto Sans CJK SC
    """
    import matplotlib.pyplot as plt
    from matplotlib import rcParams
    
    system_name = platform.system()
    
    font_candidates = {
        'Darwin': [
            'Heiti TC',
            'Heiti SC',
            'Arial Unicode MS',
            'STHeiti',
            'STSong',
            'PingFang SC',
            'PingFang TC'
        ],
        'Windows': [
            'Microsoft YaHei',
            'SimHei',
            'SimSun',
            'KaiTi',
            'FangSong'
        ],
        'Linux': [
            'WenQuanYi Micro Hei',
            'WenQuanYi Zen Hei',
            'Noto Sans CJK SC',
            'Noto Sans CJK TC',
            'AR PL UKai CN',
            'AR PL UMing CN'
        ]
    }
    
    selected_font = None
    
    if system_name in font_candidates:
        for font_name in font_candidates[system_name]:
            try:
                from matplotlib.font_manager import findfont, FontProperties
                font_path = findfont(FontProperties(family=[font_name]))
                if 'DejaVu' not in font_path:
                    selected_font = font_name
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
        rcParams['axes.unicode_minus'] = False
        warnings.warn(
            "未找到合适的中文字体，图表中的中文可能显示为方框。\n"
            "建议安装以下字体之一：\n"
            "  - macOS: 华文细黑、黑体-简、PingFang SC\n"
            "  - Windows: 微软雅黑、黑体\n"
            "  - Linux: 文泉驿微米黑、Noto Sans CJK SC"
        )
        return False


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
    
    calculated_net_profit = (
        data['revenue'] - data['cost'] - data['sales_expense'] 
        - data['admin_expense'] - data['finance_expense']
    )
    
    if abs(calculated_net_profit - data['net_profit']) > 1e-6:
        warnings.warn(
            f"{year_name}净利润数据可能不一致。\n"
            f"  提供值: {data['net_profit']}\n"
            f"  计算值: {calculated_net_profit}\n"
            f"  差值: {abs(calculated_net_profit - data['net_profit'])}"
        )
    
    return None


def format_currency(value: float, decimals: int = 2) -> str:
    """
    格式化货币值
    
    参数:
        value: 数值
        decimals: 小数位数
        
    返回:
        格式化后的字符串（如：1,234,567.89）
    """
    return f"{value:,.{decimals}f}"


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
        result['warnings'].append(f"去年净利率为负数: {year1_margin * 100:.2f}%")
    
    if year2_margin < 0:
        result['warnings'].append(f"今年净利率为负数: {year2_margin * 100:.2f}%")
    
    return result
