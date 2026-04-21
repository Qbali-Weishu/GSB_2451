#!/usr/bin/env python3
"""
利润分析器主程序

命令行参数：
  --data, -d    数据文件路径（JSON格式），可选
  --output, -o  输出图表路径，默认 profit_waterfall_chart.png

使用方式：
  python3 main.py                          # 使用默认场景数据
  python3 main.py --data mydata.json       # 从JSON文件加载数据
  python3 main.py --output chart.png       # 指定输出路径
"""

import json
import os
import sys
import argparse
from typing import Dict, Optional, Tuple

from profit_analyzer import ProfitAnalyzer
from generate_data import generate_scenario_data


def load_data_from_json(json_path: str) -> Optional[Tuple[Dict[str, float], Dict[str, float]]]:
    """
    从JSON文件加载利润表数据
    
    JSON格式：
    {
        "year1": {
            "revenue": 10000000.0,
            "cost": 6500000.0,
            "sales_expense": 800000.0,
            "admin_expense": 500000.0,
            "finance_expense": 200000.0,
            "net_profit": 2000000.0
        },
        "year2": {...}
    }
    """
    if not os.path.exists(json_path):
        print(f"错误：文件不存在 - {json_path}")
        return None
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        year1 = data.get('year1')
        year2 = data.get('year2')
        
        if year1 and year2:
            return year1, year2
        else:
            print("错误：JSON格式不正确，缺少year1或year2")
            return None
            
    except json.JSONDecodeError as e:
        print(f"错误：JSON解析失败 - {e}")
        return None
    except Exception as e:
        print(f"错误：读取文件失败 - {e}")
        return None


def run_analysis(year1: Dict[str, float], year2: Dict[str, float], 
                output_path: str = 'profit_waterfall_chart.png') -> Dict:
    """
    执行利润分析
    
    参数:
        year1: 去年利润表数据
        year2: 今年利润表数据
        output_path: 输出图表路径
        
    返回:
        分析结果字典
    """
    analyzer = ProfitAnalyzer()
    analyzer.load_data(year1, year2)
    
    results = analyzer.analyze()
    
    report = analyzer.generate_summary_report()
    print(report)
    
    print("正在生成瀑布图...")
    analyzer.generate_waterfall_chart(
        output_path=output_path,
        show=False
    )
    print(f"图表已保存至: {os.path.abspath(output_path)}")
    
    return results


def main():
    """
    命令行入口
    """
    parser = argparse.ArgumentParser(
        description='财务利润分析器 - 分析连续两年利润表的结构变化',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--data', '-d',
        type=str,
        help='数据文件路径（JSON格式），不指定则使用默认场景数据'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='profit_waterfall_chart.png',
        help='输出图表路径（默认：profit_waterfall_chart.png）'
    )
    
    args = parser.parse_args()
    
    print("=" * 65)
    print("财务利润分析器")
    print("=" * 65)
    print()
    
    if args.data:
        print(f"从文件加载数据: {args.data}")
        data = load_data_from_json(args.data)
        if not data:
            sys.exit(1)
        year1, year2 = data
    else:
        print("使用默认场景数据：")
        print("  - 成本率下降（正向影响）")
        print("  - 费用率上升（负向影响）")
        year1, year2 = generate_scenario_data()
    
    print()
    
    try:
        run_analysis(year1, year2, args.output)
        print()
        print("=" * 65)
        print("分析完成！")
        print("=" * 65)
    except Exception as e:
        print(f"错误：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
