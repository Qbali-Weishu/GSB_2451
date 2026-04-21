#!/usr/bin/env python3
"""
利润分析器主程序
执行完整的利润结构变化分析流程

使用方式：
1. 直接运行：使用默认场景数据
2. 自定义数据：调用run_analysis()传入自定义数据
3. 从文件加载：调用run_analysis_from_json()
"""

import json
import os
import sys
from typing import Dict, Optional, Tuple

from profit_analyzer import ProfitAnalyzer
from generate_data import generate_scenario_data, print_data_summary, save_data_to_json


def load_data_from_json(json_path: str) -> Optional[Tuple[Dict[str, float], Dict[str, float]]]:
    """
    从JSON文件加载利润表数据
    
    参数:
        json_path: JSON文件路径
        
    返回:
        (year1_data, year2_data) 元组，如果加载失败返回None
        
    JSON文件格式示例：
    {
        "year1": {
            "revenue": 10000000.0,
            "cost": 6500000.0,
            "sales_expense": 800000.0,
            "admin_expense": 500000.0,
            "finance_expense": 200000.0,
            "net_profit": 2000000.0
        },
        "year2": {
            "revenue": 11000000.0,
            ...
        }
    }
    """
    if not os.path.exists(json_path):
        print(f"文件不存在: {json_path}")
        return None
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        year1_data = data.get('year1')
        year2_data = data.get('year2')
        
        if year1_data and year2_data:
            return year1_data, year2_data
        else:
            print("JSON文件格式错误：缺少year1或year2数据")
            return None
            
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
        return None
    except Exception as e:
        print(f"读取文件失败: {e}")
        return None


def run_analysis(year1_data: Dict[str, float], 
                 year2_data: Dict[str, float],
                 output_chart: bool = True,
                 chart_path: str = 'profit_waterfall_chart.png',
                 show_chart: bool = False,
                 print_summary: bool = True) -> Dict:
    """
    执行利润分析（核心分析逻辑）
    
    这是一个独立的函数，不依赖于任何特定的数据生成逻辑，
    完全解耦，用户可以传入任何符合格式的利润表数据。
    
    参数:
        year1_data: 去年利润表数据（必须包含revenue, cost, sales_expense, 
                                    admin_expense, finance_expense, net_profit）
        year2_data: 今年利润表数据（格式同上）
        output_chart: 是否输出瀑布图文件
        chart_path: 瀑布图保存路径
        show_chart: 是否在屏幕上显示图表（需要GUI环境）
        print_summary: 是否打印分析摘要
        
    返回:
        分析结果字典
        
    示例:
        >>> year1 = {
        ...     'revenue': 10000000.0,
        ...     'cost': 6500000.0,
        ...     'sales_expense': 800000.0,
        ...     'admin_expense': 500000.0,
        ...     'finance_expense': 200000.0,
        ...     'net_profit': 2000000.0
        ... }
        >>> year2 = {...}
        >>> results = run_analysis(year1, year2)
    """
    if print_summary:
        print("=" * 70)
        print("利润结构变化分析")
        print("=" * 70)
        print()
    
    analyzer = ProfitAnalyzer()
    
    try:
        analyzer.load_data(year1_data, year2_data)
    except ValueError as e:
        print(f"数据验证失败: {e}")
        raise
    
    if print_summary:
        print_data_summary(year1_data, year2_data)
        print()
        print("正在执行分析计算...")
        print()
    
    analysis_results = analyzer.analyze()
    
    if print_summary:
        report = analyzer.generate_summary_report()
        print(report)
    
    if output_chart:
        if print_summary:
            print()
            print("正在生成瀑布图...")
        
        analyzer.generate_waterfall_chart(
            output_path=chart_path,
            show=show_chart
        )
        
        if print_summary:
            abs_path = os.path.abspath(chart_path)
            print(f"瀑布图已保存至: {abs_path}")
    
    return analysis_results


def run_analysis_from_json(json_path: str,
                           output_chart: bool = True,
                           chart_path: str = 'profit_waterfall_chart.png',
                           show_chart: bool = False,
                           print_summary: bool = True) -> Optional[Dict]:
    """
    从JSON文件加载数据并执行分析
    
    参数:
        json_path: JSON文件路径
        其他参数同 run_analysis()
        
    返回:
        分析结果字典，如果加载失败返回None
    """
    data = load_data_from_json(json_path)
    
    if not data:
        return None
    
    year1_data, year2_data = data
    
    return run_analysis(
        year1_data=year1_data,
        year2_data=year2_data,
        output_chart=output_chart,
        chart_path=chart_path,
        show_chart=show_chart,
        print_summary=print_summary
    )


def run_with_scenario_data(output_chart: bool = True,
                           chart_path: str = 'profit_waterfall_chart.png',
                           save_json: bool = True,
                           json_path: str = 'profit_data.json',
                           show_chart: bool = False,
                           print_summary: bool = True) -> Dict:
    """
    使用预设的场景数据执行分析
    
    场景：成本率下降 + 费用率上升
    
    参数:
        output_chart: 是否输出瀑布图
        chart_path: 瀑布图路径
        save_json: 是否保存数据到JSON文件
        json_path: JSON文件路径
        show_chart: 是否显示图表
        print_summary: 是否打印摘要
        
    返回:
        分析结果字典
    """
    if print_summary:
        print("=" * 70)
        print("财务利润分析器 v2.0")
        print("=" * 70)
        print()
        print("使用预设场景数据：")
        print("  - 成本率下降（正向影响）")
        print("  - 费用率上升（负向影响）")
        print()
    
    year1_data, year2_data = generate_scenario_data()
    
    if save_json:
        save_data_to_json(year1_data, year2_data, json_path)
        if print_summary:
            print()
    
    return run_analysis(
        year1_data=year1_data,
        year2_data=year2_data,
        output_chart=output_chart,
        chart_path=chart_path,
        show_chart=show_chart,
        print_summary=print_summary
    )


def main():
    """
    主函数 - 命令行入口
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description='财务利润分析器 - 分析连续两年利润表的结构变化',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python3 main.py                    # 使用默认场景数据
  python3 main.py --data mydata.json # 从JSON文件加载数据
  python3 main.py --no-chart         # 不生成瀑布图
        '''
    )
    
    parser.add_argument(
        '--data', '-d',
        type=str,
        help='从指定JSON文件加载数据'
    )
    
    parser.add_argument(
        '--no-chart',
        action='store_true',
        help='不生成瀑布图'
    )
    
    parser.add_argument(
        '--chart-path',
        type=str,
        default='profit_waterfall_chart.png',
        help='瀑布图保存路径（默认：profit_waterfall_chart.png）'
    )
    
    parser.add_argument(
        '--no-save-json',
        action='store_true',
        help='不保存数据到JSON文件'
    )
    
    parser.add_argument(
        '--json-path',
        type=str,
        default='profit_data.json',
        help='JSON数据文件路径（默认：profit_data.json）'
    )
    
    args = parser.parse_args()
    
    try:
        if args.data:
            results = run_analysis_from_json(
                json_path=args.data,
                output_chart=not args.no_chart,
                chart_path=args.chart_path
            )
            if results is None:
                sys.exit(1)
        else:
            results = run_with_scenario_data(
                output_chart=not args.no_chart,
                chart_path=args.chart_path,
                save_json=not args.no_save_json,
                json_path=args.json_path
            )
        
        print()
        print("=" * 70)
        print("分析完成！")
        print("=" * 70)
        print()
        
        output_files = []
        if not args.no_chart:
            output_files.append(f"  - 瀑布图: {os.path.abspath(args.chart_path)}")
        if not args.no_save_json and not args.data:
            output_files.append(f"  - 数据文件: {os.path.abspath(args.json_path)}")
        
        if output_files:
            print("输出文件：")
            for f in output_files:
                print(f)
        
        return results
        
    except Exception as e:
        print(f"执行失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
