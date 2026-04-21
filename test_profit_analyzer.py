#!/usr/bin/env python3
"""
利润分析器单元测试
测试核心分析逻辑的正确性
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from profit_analyzer import ProfitAnalyzer
from generate_data import generate_scenario_data


class TestProfitAnalyzerBasics(unittest.TestCase):
    """测试基础功能"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = ProfitAnalyzer()
        
        self.simple_data_year1 = {
            'revenue': 100.0,
            'cost': 60.0,
            'sales_expense': 10.0,
            'admin_expense': 5.0,
            'finance_expense': 5.0,
            'net_profit': 20.0
        }
        
        self.simple_data_year2 = {
            'revenue': 100.0,
            'cost': 55.0,
            'sales_expense': 10.0,
            'admin_expense': 5.0,
            'finance_expense': 5.0,
            'net_profit': 25.0
        }
    
    def test_load_data_success(self):
        """测试正常加载数据"""
        self.analyzer.load_data(self.simple_data_year1, self.simple_data_year2)
        self.assertEqual(self.analyzer.year1_data['revenue'], 100.0)
        self.assertEqual(self.analyzer.year2_data['revenue'], 100.0)
    
    def test_load_data_missing_field(self):
        """测试缺少必要字段时抛出异常"""
        invalid_data = {
            'revenue': 100.0,
            'cost': 60.0
        }
        
        with self.assertRaises(ValueError) as context:
            self.analyzer.load_data(invalid_data, self.simple_data_year2)
        
        self.assertIn('缺少必要字段', str(context.exception))
    
    def test_load_data_zero_revenue(self):
        """测试收入为0时计算百分比抛出异常"""
        zero_revenue_data = {
            'revenue': 0.0,
            'cost': 60.0,
            'sales_expense': 10.0,
            'admin_expense': 5.0,
            'finance_expense': 5.0,
            'net_profit': -80.0
        }
        
        self.analyzer.load_data(zero_revenue_data, self.simple_data_year2)
        
        with self.assertRaises(ValueError) as context:
            self.analyzer.analyze()
        
        self.assertIn('收入必须大于0', str(context.exception))


class TestProfitAnalyzerCalculations(unittest.TestCase):
    """测试核心计算逻辑"""
    
    def test_structure_ratio_calculation(self):
        """测试结构百分比计算"""
        year1_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 80.0,
            'admin_expense': 50.0,
            'finance_expense': 20.0,
            'net_profit': 250.0
        }
        
        year2_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 80.0,
            'admin_expense': 50.0,
            'finance_expense': 20.0,
            'net_profit': 250.0
        }
        
        analyzer = ProfitAnalyzer()
        analyzer.load_data(year1_data, year2_data)
        results = analyzer.analyze()
        
        year1_ratios = results['year1_ratios']
        
        self.assertEqual(year1_ratios['revenue'], 1.0)
        self.assertEqual(year1_ratios['cost_ratio'], 0.6)
        self.assertEqual(year1_ratios['sales_expense_ratio'], 0.08)
        self.assertEqual(year1_ratios['admin_expense_ratio'], 0.05)
        self.assertEqual(year1_ratios['finance_expense_ratio'], 0.02)
        self.assertEqual(year1_ratios['net_margin'], 0.25)
    
    def test_cost_ratio_decrease_positive_impact(self):
        """测试成本率下降对净利率的正向影响"""
        year1_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 100.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 200.0
        }
        
        year2_data = {
            'revenue': 1000.0,
            'cost': 550.0,
            'sales_expense': 100.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 250.0
        }
        
        analyzer = ProfitAnalyzer()
        analyzer.load_data(year1_data, year2_data)
        results = analyzer.analyze()
        
        cost_change = results['changes']['cost_ratio']
        cost_impact = results['impact_on_net_margin']['cost_ratio']
        
        self.assertAlmostEqual(cost_change, -0.05, places=4)
        self.assertAlmostEqual(cost_impact, 0.05, places=4)
        
        net_margin_change = results['changes']['net_margin']
        self.assertAlmostEqual(net_margin_change, 0.05, places=4)
        
        self.assertTrue(results['total_impact_verified'])
    
    def test_expense_ratio_increase_negative_impact(self):
        """测试费用率上升对净利率的负向影响"""
        year1_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 100.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 200.0
        }
        
        year2_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 130.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 170.0
        }
        
        analyzer = ProfitAnalyzer()
        analyzer.load_data(year1_data, year2_data)
        results = analyzer.analyze()
        
        sales_exp_change = results['changes']['sales_expense_ratio']
        sales_exp_impact = results['impact_on_net_margin']['sales_expense_ratio']
        
        self.assertEqual(sales_exp_change, 0.03)
        self.assertEqual(sales_exp_impact, -0.03)
        
        net_margin_change = results['changes']['net_margin']
        self.assertEqual(net_margin_change, -0.03)
        
        self.assertTrue(results['total_impact_verified'])


class TestProfitAnalyzerScenario(unittest.TestCase):
    """测试完整场景"""
    
    def test_generate_scenario_data_analysis(self):
        """测试生成的场景数据的分析结果"""
        year1_data, year2_data = generate_scenario_data()
        
        analyzer = ProfitAnalyzer()
        analyzer.load_data(year1_data, year2_data)
        results = analyzer.analyze()
        
        year1_ratios = results['year1_ratios']
        year2_ratios = results['year2_ratios']
        
        self.assertAlmostEqual(year1_ratios['cost_ratio'], 0.65, places=4)
        self.assertAlmostEqual(year1_ratios['sales_expense_ratio'], 0.08, places=4)
        self.assertAlmostEqual(year1_ratios['admin_expense_ratio'], 0.05, places=4)
        self.assertAlmostEqual(year1_ratios['finance_expense_ratio'], 0.02, places=4)
        self.assertAlmostEqual(year1_ratios['net_margin'], 0.20, places=4)
        
        self.assertAlmostEqual(year2_ratios['cost_ratio'], 0.62, places=4)
        self.assertAlmostEqual(year2_ratios['sales_expense_ratio'], 0.10, places=4)
        self.assertAlmostEqual(year2_ratios['admin_expense_ratio'], 0.06, places=4)
        self.assertAlmostEqual(year2_ratios['finance_expense_ratio'], 0.02, places=4)
        self.assertAlmostEqual(year2_ratios['net_margin'], 0.20, places=4)
        
        impact = results['impact_on_net_margin']
        
        self.assertAlmostEqual(impact['cost_ratio'], 0.03, places=4)
        self.assertAlmostEqual(impact['sales_expense_ratio'], -0.02, places=4)
        self.assertAlmostEqual(impact['admin_expense_ratio'], -0.01, places=4)
        self.assertAlmostEqual(impact['finance_expense_ratio'], 0.0, places=4)
        
        net_margin_change = results['changes']['net_margin']
        self.assertAlmostEqual(net_margin_change, 0.0, places=4)
        
        self.assertTrue(results['total_impact_verified'])


class TestProfitAnalyzerWaterfall(unittest.TestCase):
    """测试瀑布图数据准备"""
    
    def test_waterfall_data_structure(self):
        """测试瀑布图数据结构"""
        year1_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 100.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 200.0
        }
        
        year2_data = {
            'revenue': 1000.0,
            'cost': 550.0,
            'sales_expense': 120.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 230.0
        }
        
        analyzer = ProfitAnalyzer()
        analyzer.load_data(year1_data, year2_data)
        
        labels, values, colors = analyzer.get_waterfall_data()
        
        self.assertEqual(len(labels), 6)
        self.assertEqual(len(values), 6)
        self.assertEqual(len(colors), 6)
        
        self.assertEqual(labels[0], '去年净利率')
        self.assertEqual(labels[-1], '今年净利率')
        
        self.assertEqual(values[0], 0.2)
        self.assertEqual(values[-1], 0.23)
        
        expected_impacts = [
            ('成本率变化', 0.05),
            ('销售费用率变化', -0.02),
            ('管理费用率变化', 0.0),
            ('财务费用率变化', 0.0)
        ]
        
        for i, (label, expected_value) in enumerate(expected_impacts, 1):
            self.assertEqual(labels[i], label)
            self.assertAlmostEqual(values[i], expected_value, places=4)
        
        self.assertEqual(colors[0], '#1f77b4')
        self.assertEqual(colors[-1], '#1f77b4')
        self.assertEqual(colors[1], '#2ca02c')
        self.assertEqual(colors[2], '#ff7f0e')


class TestProfitAnalyzerReport(unittest.TestCase):
    """测试报告生成"""
    
    def test_report_generation(self):
        """测试报告生成"""
        year1_data = {
            'revenue': 1000.0,
            'cost': 600.0,
            'sales_expense': 100.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 200.0
        }
        
        year2_data = {
            'revenue': 1000.0,
            'cost': 550.0,
            'sales_expense': 120.0,
            'admin_expense': 50.0,
            'finance_expense': 50.0,
            'net_profit': 230.0
        }
        
        analyzer = ProfitAnalyzer()
        analyzer.load_data(year1_data, year2_data)
        
        report = analyzer.generate_summary_report()
        
        self.assertIn('利润结构变化分析报告', report)
        self.assertIn('结构百分比对比', report)
        self.assertIn('净利率变化驱动因素分析', report)
        self.assertIn('主要驱动因素', report)
        
        self.assertIn('20.00%', report)
        self.assertIn('23.00%', report)
        self.assertIn('+3.00', report)
        
        self.assertIn('提升', report)
        self.assertIn('降低', report)


def run_all_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    test_classes = [
        TestProfitAnalyzerBasics,
        TestProfitAnalyzerCalculations,
        TestProfitAnalyzerScenario,
        TestProfitAnalyzerWaterfall,
        TestProfitAnalyzerReport
    ]
    
    for test_class in test_classes:
        tests = loader.loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    print("=" * 70)
    print("利润分析器单元测试")
    print("=" * 70)
    print()
    
    result = run_all_tests()
    
    print()
    print("=" * 70)
    if result.wasSuccessful():
        print("所有测试通过！")
    else:
        print(f"测试失败：{len(result.failures)} 个失败，{len(result.errors)} 个错误")
    print("=" * 70)
