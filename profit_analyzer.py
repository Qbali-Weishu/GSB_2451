#!/usr/bin/env python3
"""
财务利润分析器 - 分析连续两年利润表的结构变化

功能：
1. 读取利润表数据
2. 计算各项目占收入的百分比
3. 对比两年结构变化
4. 生成瀑布图展示各项目变化对净利率的影响
"""

import warnings
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.ticker import PercentFormatter
from typing import Dict, List, Tuple, Optional

from utils import configure_chinese_font, validate_profit_data, format_percentage


class ProfitAnalyzer:
    """
    财务利润分析器 - 分析连续两年利润表的结构变化
    """
    
    COLORS = {
        'start_end': '#1f77b4',
        'positive': '#2ca02c',
        'negative': '#ff7f0e',
    }
    
    def __init__(self, auto_configure_font: bool = True):
        """
        初始化分析器
        
        参数:
            auto_configure_font: 是否自动配置中文字体
        """
        self.year1_data: Dict[str, float] = {}
        self.year2_data: Dict[str, float] = {}
        self.analysis_results: Dict = {}
        self._font_configured = False
        
        if auto_configure_font:
            self._configure_font()
    
    def _configure_font(self):
        """配置中文字体"""
        if not self._font_configured:
            self._font_configured = configure_chinese_font()
    
    def load_data(self, year1_data: Dict[str, float], year2_data: Dict[str, float],
                  validate: bool = True):
        """
        加载两年的利润表数据
        
        参数:
            year1_data: 去年数据，包含 'revenue', 'cost', 'sales_expense', 
                       'admin_expense', 'finance_expense', 'net_profit'
            year2_data: 今年数据，结构同上
            validate: 是否验证数据有效性
        """
        if validate:
            error = validate_profit_data(year1_data, "去年数据")
            if error:
                raise ValueError(error)
            
            error = validate_profit_data(year2_data, "今年数据")
            if error:
                raise ValueError(error)
        
        self.year1_data = year1_data.copy()
        self.year2_data = year2_data.copy()
        
        self._check_negative_net_margin()
    
    def _check_negative_net_margin(self):
        """检查负净利率并发出警告"""
        if not self.year1_data or not self.year2_data:
            return
        
        year1_margin = self.year1_data['net_profit'] / self.year1_data['revenue']
        year2_margin = self.year2_data['net_profit'] / self.year2_data['revenue']
        
        if year1_margin < 0:
            warnings.warn(f"⚠️ 去年净利率为负数: {year1_margin * 100:.2f}%", UserWarning)
        
        if year2_margin < 0:
            warnings.warn(f"⚠️ 今年净利率为负数: {year2_margin * 100:.2f}%", UserWarning)
    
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
            raise ValueError(f"收入必须大于0，当前值: {revenue}")
        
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
        if not self.year1_data or not self.year2_data:
            raise ValueError("请先加载数据")
        
        year1_ratios = self._calculate_structure_ratios(self.year1_data)
        year2_ratios = self._calculate_structure_ratios(self.year2_data)
        
        change_analysis = {
            'year1_ratios': year1_ratios,
            'year2_ratios': year2_ratios,
            'changes': {},
            'impact_on_net_margin': {}
        }
        
        items_to_analyze = [
            ('cost_ratio', '成本率变化'),
            ('sales_expense_ratio', '销售费用率变化'),
            ('admin_expense_ratio', '管理费用率变化'),
            ('finance_expense_ratio', '财务费用率变化')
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
    
    def get_waterfall_data(self) -> Dict:
        """
        准备瀑布图数据
        
        返回:
            包含瀑布图所需所有数据的字典
        """
        if not self.analysis_results:
            self.analyze()
        
        year1_net_margin = self.analysis_results['year1_ratios']['net_margin']
        year2_net_margin = self.analysis_results['year2_ratios']['net_margin']
        
        impact_items = [
            ('成本率变化', 'cost_ratio'),
            ('销售费用率变化', 'sales_expense_ratio'),
            ('管理费用率变化', 'admin_expense_ratio'),
            ('财务费用率变化', 'finance_expense_ratio')
        ]
        
        labels = ['去年净利率']
        heights = [year1_net_margin]
        colors = [self.COLORS['start_end']]
        
        cumulative = year1_net_margin
        cumulative_values = [cumulative]
        
        for display_name, ratio_key in impact_items:
            impact = self.analysis_results['impact_on_net_margin'][ratio_key]
            
            labels.append(display_name)
            heights.append(impact)
            
            if impact > 1e-10:
                colors.append(self.COLORS['positive'])
            elif impact < -1e-10:
                colors.append(self.COLORS['negative'])
            else:
                colors.append(self.COLORS['start_end'])
            
            cumulative += impact
            cumulative_values.append(cumulative)
        
        labels.append('今年净利率')
        heights.append(year2_net_margin)
        colors.append(self.COLORS['start_end'])
        cumulative_values.append(year2_net_margin)
        
        return {
            'labels': labels,
            'heights': heights,
            'colors': colors,
            'cumulative_values': cumulative_values,
            'start_value': year1_net_margin,
            'end_value': year2_net_margin
        }
    
    def _setup_plot_style(self, figsize: Tuple[int, int] = (12, 7)) -> Tuple:
        """
        设置图表样式
        
        参数:
            figsize: 图表尺寸
            
        返回:
            (fig, ax) matplotlib Figure和Axes对象
        """
        self._configure_font()
        
        fig, ax = plt.subplots(figsize=figsize, dpi=120)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#888888')
        ax.spines['bottom'].set_color('#888888')
        
        ax.grid(axis='y', linestyle='-', alpha=0.3, color='#DDDDDD', zorder=0)
        ax.set_axisbelow(True)
        
        return fig, ax
    
    def _plot_waterfall_bars(self, ax, waterfall_data: Dict, bar_width: float = 0.6):
        """
        绘制瀑布图柱子
        
        真正的瀑布图逻辑：
        1. 第一个柱子：从bottom=0开始，height=起点值
        2. 中间变化项：从bottom=上一个累计值开始，height=变化值
        3. 最后一个柱子：从bottom=0开始，height=终点值
        
        参数:
            ax: matplotlib Axes对象
            waterfall_data: 瀑布图数据
            bar_width: 柱子宽度
        """
        labels = waterfall_data['labels']
        heights = waterfall_data['heights']
        colors = waterfall_data['colors']
        cumulative_values = waterfall_data['cumulative_values']
        
        n = len(labels)
        x_positions = range(n)
        
        bottom_values = []
        bar_bottoms = []
        
        for i in range(n):
            if i == 0:
                bottom = 0
                bottom_values.append(0)
                bar_bottoms.append(bottom)
            elif i == n - 1:
                bottom = 0
                bottom_values.append(0)
                bar_bottoms.append(bottom)
            else:
                bottom = cumulative_values[i - 1]
                bottom_values.append(bottom)
                bar_bottoms.append(bottom)
        
        bars = ax.bar(
            x_positions,
            heights,
            bottom=bar_bottoms,
            width=bar_width,
            color=colors,
            edgecolor='white',
            linewidth=1.2,
            zorder=3
        )
        
        return bars, bottom_values
    
    def _plot_connector_lines(self, ax, waterfall_data: Dict, bottom_values: List, bar_width: float = 0.6):
        """
        绘制柱子之间的连接线
        
        参数:
            ax: matplotlib Axes对象
            waterfall_data: 瀑布图数据
            bottom_values: 每个柱子的bottom值
            bar_width: 柱子宽度
        """
        labels = waterfall_data['labels']
        heights = waterfall_data['heights']
        cumulative_values = waterfall_data['cumulative_values']
        
        n = len(labels)
        
        for i in range(n - 2):
            current_end = cumulative_values[i]
            
            next_bottom = cumulative_values[i]
            
            current_x = i + bar_width / 2
            next_x = i + 1 - bar_width / 2
            
            ax.plot(
                [current_x, next_x],
                [current_end, next_bottom],
                color='#666666',
                linewidth=1.2,
                linestyle='--',
                zorder=2
            )
        
        last_middle_idx = n - 2
        middle_end = cumulative_values[last_middle_idx]
        
        last_idx = n - 1
        current_x = last_middle_idx + bar_width / 2
        next_x = last_idx - bar_width / 2
        
        ax.plot(
            [current_x, next_x],
            [middle_end, 0],
            color='#666666',
            linewidth=1.2,
            linestyle='--',
            zorder=2
        )
    
    def _add_bar_labels(self, ax, waterfall_data: Dict, bottom_values: List, bar_width: float = 0.6):
        """
        在柱子顶部添加标签
        
        真正的瀑布图标签：
        1. 第一个柱子顶部：显示累计值（起点值）
        2. 中间变化项顶部：显示累计值
        3. 最后一个柱子顶部：显示终点值
        
        参数:
            ax: matplotlib Axes对象
            waterfall_data: 瀑布图数据
            bottom_values: 每个柱子的bottom值
            bar_width: 柱子宽度
        """
        labels = waterfall_data['labels']
        heights = waterfall_data['heights']
        cumulative_values = waterfall_data['cumulative_values']
        
        n = len(labels)
        
        for i in range(n):
            height = heights[i]
            bottom = bottom_values[i]
            cumulative = cumulative_values[i]
            
            if i == 0 or i == n - 1:
                if height >= 0:
                    y_pos = bottom + height + 0.003
                    va = 'bottom'
                else:
                    y_pos = bottom + height - 0.003
                    va = 'top'
                
                label_text = format_percentage(height, include_sign=False)
            
            else:
                if abs(height) < 1e-10:
                    y_pos = bottom
                    va = 'center'
                elif height > 0:
                    y_pos = bottom + height + 0.003
                    va = 'bottom'
                else:
                    y_pos = bottom + height - 0.003
                    va = 'top'
                
                label_text = format_percentage(cumulative, include_sign=False)
            
            ax.text(
                i, y_pos,
                label_text,
                ha='center',
                va=va,
                fontsize=10,
                fontweight='medium',
                color='#333333',
                zorder=4
            )
    
    def _setup_axes(self, ax, waterfall_data: Dict, ymin: float, ymax: float):
        """
        设置坐标轴
        
        参数:
            ax: matplotlib Axes对象
            waterfall_data: 瀑布图数据
            ymin: Y轴最小值
            ymax: Y轴最大值
        """
        labels = waterfall_data['labels']
        
        ax.axhline(y=0, color='#888888', linewidth=1.5, zorder=1)
        
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=10, color='#333333')
        
        ax.set_ylabel('占收入百分比', fontsize=11, color='#333333', labelpad=12)
        ax.set_title('净利率驱动因素分析', fontsize=13, fontweight='bold', color='#333333', pad=20)
        
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        
        ax.set_ylim(ymin, ymax)
    
    def _add_legend(self, ax):
        """
        添加图例
        
        参数:
            ax: matplotlib Axes对象
        """
        legend_elements = [
            mpatches.Patch(
                facecolor=self.COLORS['start_end'],
                edgecolor='white',
                label='净利率（起点/终点）'
            ),
            mpatches.Patch(
                facecolor=self.COLORS['positive'],
                edgecolor='white',
                label='正向影响'
            ),
            mpatches.Patch(
                facecolor=self.COLORS['negative'],
                edgecolor='white',
                label='负向影响'
            )
        ]
        
        ax.legend(
            handles=legend_elements,
            loc='upper left',
            fontsize=9,
            framealpha=0.9,
            edgecolor='white'
        )
    
    def _calculate_y_limits(self, waterfall_data: Dict) -> Tuple[float, float]:
        """
        计算合适的Y轴范围
        
        参数:
            waterfall_data: 瀑布图数据
            
        返回:
            (ymin, ymax) Y轴范围
        """
        cumulative_values = waterfall_data['cumulative_values']
        heights = waterfall_data['heights']
        
        all_values = cumulative_values + heights
        all_values = [v for v in all_values if v is not None]
        
        if not all_values:
            return -0.1, 0.3
        
        vmin = min(all_values)
        vmax = max(all_values)
        
        padding = max(abs(vmax - vmin) * 0.15, 0.05)
        ymin = vmin - padding
        ymax = vmax + padding
        
        if ymin > 0:
            ymin = min(ymin, 0)
        if ymax < 0:
            ymax = max(ymax, 0)
        
        return ymin, ymax
    
    def generate_waterfall_chart(self, output_path: str = None, show: bool = True,
                                 figsize: Tuple[int, int] = (12, 7),
                                 bar_width: float = 0.6):
        """
        生成瀑布图
        
        真正的瀑布图逻辑：
        1. 第一个柱子：从bottom=0开始，显示去年净利率
        2. 中间变化项：从累计值开始，显示变化值（向上/向下）
        3. 每个柱子顶部显示累计值
        4. 中间用虚线连接
        5. 最后一个柱子：从bottom=0开始，显示今年净利率
        
        参数:
            output_path: 图表保存路径（可选）
            show: 是否显示图表
            figsize: 图表尺寸 (宽, 高)
            bar_width: 柱子宽度
        """
        waterfall_data = self.get_waterfall_data()
        
        ymin, ymax = self._calculate_y_limits(waterfall_data)
        
        fig, ax = self._setup_plot_style(figsize)
        
        bars, bottom_values = self._plot_waterfall_bars(ax, waterfall_data, bar_width)
        
        self._plot_connector_lines(ax, waterfall_data, bottom_values, bar_width)
        
        self._add_bar_labels(ax, waterfall_data, bottom_values, bar_width)
        
        self._setup_axes(ax, waterfall_data, ymin, ymax)
        
        self._add_legend(ax)
        
        plt.subplots_adjust(bottom=0.22, left=0.1, right=0.95, top=0.88)
        
        if output_path:
            plt.savefig(
                output_path,
                dpi=150,
                bbox_inches='tight',
                facecolor='white',
                edgecolor='none'
            )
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
        
        year1_margin = year1['net_margin']
        year2_margin = year2['net_margin']
        
        report_lines = []
        report_lines.append("=" * 65)
        report_lines.append("利润结构变化分析报告")
        report_lines.append("=" * 65)
        report_lines.append("")
        
        report_lines.append("【数据概览】")
        report_lines.append(f"  去年营业收入: {self.year1_data['revenue']:,.0f} 元")
        report_lines.append(f"  今年营业收入: {self.year2_data['revenue']:,.0f} 元")
        report_lines.append(f"  收入变化率: {(self.year2_data['revenue']/self.year1_data['revenue']-1)*100:+.2f}%")
        report_lines.append("")
        
        report_lines.append("【结构百分比对比】")
        report_lines.append(f"{'项目':<12} {'去年':>12} {'今年':>12} {'变化':>14}")
        report_lines.append("-" * 65)
        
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
            change_str = f"{change:+.2f} 个点"
            report_lines.append(f"{display_name:<12} {y1:>10.2f}% {y2:>10.2f}% {change_str:>14}")
        
        report_lines.append("")
        report_lines.append("【净利率变化驱动因素分析】")
        
        margin_status = ""
        if year1_margin < 0 and year2_margin >= 0:
            margin_status = "（扭亏为盈）"
        elif year1_margin >= 0 and year2_margin < 0:
            margin_status = "（由盈转亏）"
        elif year2_margin < 0:
            margin_status = "（持续亏损）"
        
        report_lines.append(f"  去年净利率: {year1_margin * 100:.2f}%")
        report_lines.append(f"  今年净利率: {year2_margin * 100:.2f}% {margin_status}")
        report_lines.append(f"  净利率变化: {(year2_margin - year1_margin) * 100:+.2f} 个百分点")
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
            if abs(impact) < 1e-3:
                direction = "无影响"
            elif impact > 0:
                direction = "提升"
            else:
                direction = "降低"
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
                if impact > 0:
                    direction = "提升"
                else:
                    direction = "降低"
                report_lines.append(f"  {i}. {name}: 对净利率{direction} {abs(impact) * 100:.2f} 个百分点")
        else:
            report_lines.append("  无显著变化因素")
        
        report_lines.append("")
        report_lines.append("=" * 65)
        
        return "\n".join(report_lines)
