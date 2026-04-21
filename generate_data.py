import json
import os
from typing import Dict, Tuple


def generate_scenario_data() -> Tuple[Dict[str, float], Dict[str, float]]:
    """
    生成两年利润表数据，设置特定场景：
    - 成本率下降（对净利率正向影响）
    - 费用率上升（对净利率负向影响）
    
    场景设计：
    去年（Year 1）：
    - 收入：10,000,000 元
    - 成本率：65%（成本=6,500,000）
    - 销售费用率：8%（800,000）
    - 管理费用率：5%（500,000）
    - 财务费用率：2%（200,000）
    - 净利率：20%（2,000,000）
    
    今年（Year 2）：
    - 收入增长10%：11,000,000 元
    - 成本率下降：62%（下降3个百分点，正向影响）
    - 销售费用率上升：10%（上升2个百分点，负向影响）
    - 管理费用率上升：6%（上升1个百分点，负向影响）
    - 财务费用率：2%（不变）
    """
    
    year1_revenue = 10000000.0
    
    year1_cost_ratio = 0.65
    year1_sales_exp_ratio = 0.08
    year1_admin_exp_ratio = 0.05
    year1_finance_exp_ratio = 0.02
    
    year1_cost = year1_revenue * year1_cost_ratio
    year1_sales_expense = year1_revenue * year1_sales_exp_ratio
    year1_admin_expense = year1_revenue * year1_admin_exp_ratio
    year1_finance_expense = year1_revenue * year1_finance_exp_ratio
    
    year1_gross_profit = year1_revenue - year1_cost
    year1_total_expense = year1_sales_expense + year1_admin_expense + year1_finance_expense
    year1_net_profit = year1_gross_profit - year1_total_expense
    
    year1_data = {
        'revenue': year1_revenue,
        'cost': year1_cost,
        'sales_expense': year1_sales_expense,
        'admin_expense': year1_admin_expense,
        'finance_expense': year1_finance_expense,
        'net_profit': year1_net_profit
    }
    
    year2_revenue = year1_revenue * 1.1
    
    year2_cost_ratio = 0.62
    year2_sales_exp_ratio = 0.10
    year2_admin_exp_ratio = 0.06
    year2_finance_exp_ratio = 0.02
    
    year2_cost = year2_revenue * year2_cost_ratio
    year2_sales_expense = year2_revenue * year2_sales_exp_ratio
    year2_admin_expense = year2_revenue * year2_admin_exp_ratio
    year2_finance_expense = year2_revenue * year2_finance_exp_ratio
    
    year2_gross_profit = year2_revenue - year2_cost
    year2_total_expense = year2_sales_expense + year2_admin_expense + year2_finance_expense
    year2_net_profit = year2_gross_profit - year2_total_expense
    
    year2_data = {
        'revenue': year2_revenue,
        'cost': year2_cost,
        'sales_expense': year2_sales_expense,
        'admin_expense': year2_admin_expense,
        'finance_expense': year2_finance_expense,
        'net_profit': year2_net_profit
    }
    
    return year1_data, year2_data


def save_data_to_json(year1_data: Dict[str, float], 
                      year2_data: Dict[str, float], 
                      output_path: str = 'profit_data.json'):
    """
    将数据保存为JSON文件
    """
    data = {
        'year1': year1_data,
        'year2': year2_data,
        'scenario_description': {
            '成本率变化': '从65%下降到62%（下降3个百分点，正向影响净利率）',
            '销售费用率变化': '从8%上升到10%（上升2个百分点，负向影响净利率）',
            '管理费用率变化': '从5%上升到6%（上升1个百分点，负向影响净利率）',
            '财务费用率变化': '保持2%不变',
            '收入变化': '从1000万增长10%到1100万'
        }
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"数据已保存至: {os.path.abspath(output_path)}")
    return output_path


def print_data_summary(year1_data: Dict[str, float], year2_data: Dict[str, float]):
    """
    打印数据摘要
    """
    print("=" * 70)
    print("利润表数据摘要")
    print("=" * 70)
    print()
    
    year1_rev = year1_data['revenue']
    year2_rev = year2_data['revenue']
    
    print(f"{'项目':<20} {'去年（Year 1）':>18} {'今年（Year 2）':>18} {'同比变化':>12}")
    print("-" * 70)
    
    items = [
        ('营业收入', 'revenue', 1),
        ('营业成本', 'cost', 1),
        ('销售费用', 'sales_expense', 1),
        ('管理费用', 'admin_expense', 1),
        ('财务费用', 'finance_expense', 1),
        ('净利润', 'net_profit', 1)
    ]
    
    for display_name, key, scale in items:
        y1 = year1_data[key] / scale
        y2 = year2_data[key] / scale
        if y1 > 0:
            change_pct = (y2 - y1) / y1 * 100
            change_str = f"{change_pct:+.2f}%"
        else:
            change_str = "N/A"
        
        if scale == 1:
            y1_str = f"{y1:,.0f}"
            y2_str = f"{y2:,.0f}"
        else:
            y1_str = f"{y1:.4f}"
            y2_str = f"{y2:.4f}"
        
        print(f"{display_name:<20} {y1_str:>18} {y2_str:>18} {change_str:>12}")
    
    print()
    print("=" * 70)
    print("结构百分比（占收入%）")
    print("=" * 70)
    print()
    
    print(f"{'项目':<20} {'去年':>12} {'今年':>12} {'变化':>12}")
    print("-" * 70)
    
    ratio_items = [
        ('成本率', 'cost'),
        ('销售费用率', 'sales_expense'),
        ('管理费用率', 'admin_expense'),
        ('财务费用率', 'finance_expense'),
        ('净利率', 'net_profit')
    ]
    
    for display_name, key in ratio_items:
        y1_ratio = year1_data[key] / year1_rev * 100
        y2_ratio = year2_data[key] / year2_rev * 100
        change = y2_ratio - y1_ratio
        
        change_str = f"{change:+.2f} 个点"
        print(f"{display_name:<20} {y1_ratio:>10.2f}% {y2_ratio:>10.2f}% {change_str:>12}")
    
    print()
    print("=" * 70)
    print("场景说明")
    print("=" * 70)
    print("1. 收入：从1000万增长10%到1100万")
    print("2. 成本率：从65%下降到62%（下降3个百分点 → 正向影响净利率）")
    print("3. 销售费用率：从8%上升到10%（上升2个百分点 → 负向影响净利率）")
    print("4. 管理费用率：从5%上升到6%（上升1个百分点 → 负向影响净利率）")
    print("5. 财务费用率：保持2%不变")
    print()
    print("预期净利率变化：")
    print("  成本率下降贡献：+3.00 个百分点")
    print("  销售费用率上升：-2.00 个百分点")
    print("  管理费用率上升：-1.00 个百分点")
    print("  财务费用率变化：0 个百分点")
    print("  净影响：0 个百分点（净利率保持不变）")
    print("=" * 70)


def main():
    """
    主函数：生成数据并保存
    """
    print("正在生成利润表数据...")
    print()
    
    year1_data, year2_data = generate_scenario_data()
    
    print_data_summary(year1_data, year2_data)
    
    output_path = save_data_to_json(year1_data, year2_data)
    
    return year1_data, year2_data


if __name__ == '__main__':
    main()
