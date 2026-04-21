import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import Dict, List, Tuple


class ProfitAnalyzer:
    """
    财务利润分析器 - 分析连续两年利润表的结构变化
    
    功能：
    1. 读取利润表数据
    2. 计算各项目占收入的百分比
    3. 对比两年结构变化
    4. 生成瀑布图展示各项目变化对净利率的影响
    """
    
    def __init__(self):
        self.year1_data: Dict[str, float] = {}
        self.year2_data: Dict[str, float] = {}
        self.analysis_results: Dict = {}
        
    def load_data(self, year1_data: Dict[str, float], year2_data: Dict[str, float]):
        """
        加载两年的利润表数据
        
        参数:
            year1_data: 去年数据，包含 'revenue', 'cost', 'sales_expense', 
                       'admin_expense', 'finance_expense', 'net_profit'
            year2_data: 今年数据，结构同上
        """
        required_fields = ['revenue', 'cost', 'sales_expense', 
                          'admin_expense', 'finance_expense', 'net_profit']
        
        for field in required_fields:
            if field not in year1_data or field not in year2_data:
                raise ValueError(f"缺少必要字段: {field}")
        
        self.year1_data = year1_data.copy()
        self.year2_data = year2_data.copy()
        
    def _calculate_structure_ratios(self, data: Dict[str, float]) -> Dict[str, float]:
        """
        计算各项目占收入的百分比
        
        参数:
            data: 利润表数据
            
        返回:
            各项目的结构百分比字典
        """
        revenue = data['revenue']
        if revenue <= 0:
            raise ValueError("收入必须大于0")
        
        ratios = {}
        ratios['revenue'] = 1.0
        ratios['cost_ratio'] = data['cost'] / revenue
        ratios['sales_expense_ratio'] = data['sales_expense'] / revenue
        ratios['admin_expense_ratio'] = data['admin_expense'] / revenue
        ratios['finance_expense_ratio'] = data['finance_expense'] / revenue
        ratios['net_margin'] = data['net_profit'] / revenue
        
        return ratios
    
    def analyze(self) -> Dict:
        """
        执行完整的利润分析
        
        计算：
        1. 两年的结构百分比
        2. 各项占比的变化
        3. 对净利率的影响（需要注意符号方向）
        
        逻辑说明：
        - 成本率下降 → 对净利率是正向影响（节省成本，利润增加）
        - 费用率上升 → 对净利率是负向影响（费用增加，利润减少）
        - 各项影响的总和应该等于净利率的变化
        """
        year1_ratios = self._calculate_structure_ratios(self.year1_data)
        year2_ratios = self._calculate_structure_ratios(self.year2_data)
        
        change_analysis = {
            'year1_ratios': year1_ratios,
            'year2_ratios': year2_ratios,
            'changes': {},
            'impact_on_net_margin': {}
        }
        
        items_to_analyze = [
            ('cost_ratio', '成本率'),
            ('sales_expense_ratio', '销售费用率'),
            ('admin_expense_ratio', '管理费用率'),
            ('finance_expense_ratio', '财务费用率')
        ]
        
        for ratio_key, display_name in items_to_analyze:
            change = year2_ratios[ratio_key] - year1_ratios[ratio_key]
            change_analysis['changes'][ratio_key] = change
            change_analysis['changes'][display_name] = change
            
            impact = -change
            change_analysis['impact_on_net_margin'][ratio_key] = impact
            change_analysis['impact_on_net_margin'][display_name] = impact
        
        net_margin_change = year2_ratios['net_margin'] - year1_ratios['net_margin']
        change_analysis['changes']['net_margin'] = net_margin_change
        change_analysis['changes']['净利率'] = net_margin_change
        
        total_impact = sum(
            change_analysis['impact_on_net_margin'][key] 
            for key in ['cost_ratio', 'sales_expense_ratio', 
                       'admin_expense_ratio', 'finance_expense_ratio']
        )
        
        change_analysis['total_impact_verified'] = abs(total_impact - net_margin_change) < 1e-10
        
        self.analysis_results = change_analysis
        return change_analysis
    
    def get_waterfall_data(self) -> Tuple[List[str], List[float], List[str]]:
        """
        准备瀑布图数据
        
        返回:
            labels: 每个柱子的标签列表
            values: 每个柱子的值（起点值为正数，增长为正，减少为负）
            colors: 每个柱子的颜色列表
        """
        if not self.analysis_results:
            self.analyze()
        
        year1_net_margin = self.analysis_results['year1_ratios']['net_margin']
        year2_net_margin = self.analysis_results['year2_ratios']['net_margin']
        
        labels = ['去年净利率']
        values = [year1_net_margin]
        colors = ['#1f77b4']
        
        impact_items = [
            ('成本率变化', 'cost_ratio'),
            ('销售费用率变化', 'sales_expense_ratio'),
            ('管理费用率变化', 'admin_expense_ratio'),
            ('财务费用率变化', 'finance_expense_ratio')
        ]
        
        for display_name, ratio_key in impact_items:
            impact = self.analysis_results['impact_on_net_margin'][ratio_key]
            labels.append(display_name)
            values.append(impact)
            
            if impact > 0:
                colors.append('#2ca02c')
            elif impact < 0:
                colors.append('#ff7f0e')
            else:
                colors.append('#7f7f7f')
        
        labels.append('今年净利率')
        values.append(year2_net_margin)
        colors.append('#1f77b4')
        
        return labels, values, colors
    
    def generate_waterfall_chart(self, output_path: str = None, show: bool = True):
        """
        生成瀑布图
        
        参数:
            output_path: 图表保存路径（可选）
            show: 是否显示图表
        """
        labels, values, colors = self.get_waterfall_data()
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        cumulative = 0
        bar_positions = range(len(labels))
        
        for i, (label, value, color) in enumerate(zip(labels, values, colors)):
            if i == 0:
                bottom = 0
                height = value
                cumulative = value
            elif i == len(labels) - 1:
                bottom = 0
                height = value
            else:
                bottom = cumulative
                height = value
                cumulative += value
            
            bar = ax.bar(i, height, bottom=bottom, color=color, 
                        edgecolor='black', linewidth=0.5, zorder=3)
            
            value_pct = abs(height) * 100
            if height > 0:
                va = 'bottom'
                y_offset = bottom + height + 0.002
                text_label = f"+{value_pct:.2f}%"
            elif height < 0:
                va = 'top'
                y_offset = bottom - 0.002
                text_label = f"-{value_pct:.2f}%"
            else:
                va = 'center'
                y_offset = bottom
                text_label = "0.00%"
            
            if i == 0 or i == len(labels) - 1:
                text_label = f"{height * 100:.2f}%"
                y_offset = height / 2 if height > 0 else height / 2
                va = 'center'
            
            ax.text(i, y_offset, text_label,
                   ha='center', va=va, fontsize=10, fontweight='bold')
            
            if 0 < i < len(labels) - 1:
                ax.plot([i - 1, i], [bottom, bottom], 'k-', linewidth=1, zorder=2)
        
        ax.set_xticks(bar_positions)
        ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=10)
        
        ax.set_ylabel('占收入百分比', fontsize=12)
        ax.set_title('利润结构变化瀑布图 - 净利率驱动因素分析', fontsize=14, fontweight='bold', pad=20)
        
        ax.grid(axis='y', linestyle='--', alpha=0.7, zorder=1)
        
        legend_elements = [
            mpatches.Patch(facecolor='#1f77b4', edgecolor='black', label='净利率（起点/终点）'),
            mpatches.Patch(facecolor='#2ca02c', edgecolor='black', label='正向影响（提升净利率）'),
            mpatches.Patch(facecolor='#ff7f0e', edgecolor='black', label='负向影响（降低净利率）')
        ]
        ax.legend(handles=legend_elements, loc='upper left', fontsize=10)
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            print(f"图表已保存至: {output_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
        
        return fig, ax
    
    def generate_summary_report(self) -> str:
        """
        生成分析摘要报告
        """
        if not self.analysis_results:
            self.analyze()
        
        year1 = self.analysis_results['year1_ratios']
        year2 = self.analysis_results['year2_ratios']
        
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("利润结构变化分析报告")
        report_lines.append("=" * 60)
        report_lines.append("")
        
        report_lines.append("【结构百分比对比】")
        report_lines.append(f"{'项目':<15} {'去年':>12} {'今年':>12} {'变化':>12}")
        report_lines.append("-" * 60)
        
        items = [
            ('净利率', 'net_margin'),
            ('成本率', 'cost_ratio'),
            ('销售费用率', 'sales_expense_ratio'),
            ('管理费用率', 'admin_expense_ratio'),
            ('财务费用率', 'finance_expense_ratio')
        ]
        
        for display_name, key in items:
            y1 = year1[key] * 100
            y2 = year2[key] * 100
            change = (year2[key] - year1[key]) * 100
            change_str = f"+{change:.2f}%" if change >= 0 else f"{change:.2f}%"
            report_lines.append(f"{display_name:<15} {y1:>10.2f}% {y2:>10.2f}% {change_str:>12}")
        
        report_lines.append("")
        report_lines.append("【净利率变化驱动因素分析】")
        report_lines.append(f"去年净利率: {year1['net_margin'] * 100:.2f}%")
        report_lines.append(f"今年净利率: {year2['net_margin'] * 100:.2f}%")
        report_lines.append(f"净利率变化: {(year2['net_margin'] - year1['net_margin']) * 100:+.2f} 个百分点")
        report_lines.append("")
        
        impact_items = [
            ('成本率变化', 'cost_ratio'),
            ('销售费用率变化', 'sales_expense_ratio'),
            ('管理费用率变化', 'admin_expense_ratio'),
            ('财务费用率变化', 'finance_expense_ratio')
        ]
        
        report_lines.append("各因素对净利率的影响：")
        for display_name, key in impact_items:
            impact = self.analysis_results['impact_on_net_margin'][key] * 100
            direction = "提升" if impact > 0 else "降低" if impact < 0 else "无影响"
            report_lines.append(f"  {display_name}: {impact:+.2f} 个百分点（{direction}净利率）")
        
        report_lines.append("")
        report_lines.append("【主要驱动因素】")
        
        impacts = []
        for display_name, key in impact_items:
            impact = self.analysis_results['impact_on_net_margin'][key]
            if abs(impact) > 1e-10:
                impacts.append((display_name, impact))
        
        impacts.sort(key=lambda x: abs(x[1]), reverse=True)
        
        if impacts:
            for i, (name, impact) in enumerate(impacts[:3], 1):
                direction = "提升" if impact > 0 else "降低"
                report_lines.append(f"  {i}. {name}: 对净利率{direction} {abs(impact) * 100:.2f} 个百分点")
        else:
            report_lines.append("  无显著变化因素")
        
        report_lines.append("")
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)
