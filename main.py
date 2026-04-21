#!/usr/bin/env python3
"""
利润分析器主程序
执行完整的利润结构变化分析流程：
1. 生成/读取利润表数据
2. 执行分析计算
3. 生成分析报告
4. 绘制瀑布图
"""

import json
import os
from typing import Dict, Optional

from profit_analyzer import ProfitAnalyzer
from generate_data import generate_scenario_data, print_data_summary


def load_data_from_json(json_path: str) -> Optional[tuple]:
    """
    从JSON文件加载数据
    
    参数:
        json_path: JSON文件路径
        
    返回:
        (year1_data, year2_data) 或 None
    """
    if not os.path.exists(json_path):
        return None
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        year1_data = data.get('year1')
        year2_data = data.get('year2')
        
        if year1_data and year2_data:
            return year1_data, year2_data
    except Exception as e:
        print(f"读取JSON文件失败: {e}")
    
    return None


def main():
    """
    主函数
    """
    print("=" * 70)
    print("财务利润分析器 v1.0")
    print("=" * 70)
    print()
    
    json_path = 'profit_data.json'
    
    print("正在加载数据...")
    data = load_data_from_json(json_path)
    
    if data:
        print(f"从文件加载数据: {os.path.abspath(json_path)}")
        year1_data, year2_data = data
    else:
        print("未找到现有数据文件，正在生成新的场景数据...")
        year1_data, year2_data = generate_scenario_data()
    
    print()
    print_data_summary(year1_data, year2_data)
    
    print()
    print("=" * 70)
    print("正在执行利润结构变化分析...")
    print("=" * 70)
    print()
    
    analyzer = ProfitAnalyzer()
    analyzer.load_data(year1_data, year2_data)
    analysis_results = analyzer.analyze()
    
    report = analyzer.generate_summary_report()
    print(report)
    
    print()
    print("=" * 70)
    print("正在生成瀑布图...")
    print("=" * 70)
    print()
    
    output_path = 'profit_waterfall_chart.png'
    fig, ax = analyzer.generate_waterfall_chart(
        output_path=output_path,
        show=False
    )
    
    print(f"瀑布图已保存至: {os.path.abspath(output_path)}")
    
    print()
    print("=" * 70)
    print("分析完成！")
    print("=" * 70)
    print()
    print("输出文件汇总：")
    if os.path.exists(json_path):
        print(f"  - 数据文件: {os.path.abspath(json_path)}")
    print(f"  - 瀑布图: {os.path.abspath(output_path)}")
    print()
    print("使用说明：")
    print("  1. 查看 'profit_waterfall_chart.png' 了解各因素对净利率的影响")
    print("  2. 绿色柱子表示该因素提升了净利率")
    print("  3. 橙色柱子表示该因素降低了净利率")
    print("  4. 柱子越高，影响越大")
    
    return analysis_results


if __name__ == '__main__':
    main()
