"""
系统功能测试验证
根据需求文档测试各功能模块
"""
import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.data_import import DataImporter
from core.data_cleaning import DataCleaner
from core.data_analysis import DataAnalyzer
from core.data_export import DataExporter
from core.database import DatabaseManager
from core.data_merge import DataMerger
from core.pivot_analysis import PivotAnalyzer
from core.text_analysis import TextAnalyzer


class SystemTester:
    """系统测试器"""
    
    def __init__(self):
        self.test_results = []
        
    def log_test(self, module, function, status, detail=""):
        """记录测试结果"""
        self.test_results.append({
            '模块': module,
            '功能': function,
            '状态': status,
            '详情': detail
        })
        icon = "✓" if status == "通过" else "✗"
        print(f"{icon} [{module}] {function}: {status}")
        if detail:
            print(f"   {detail}")
    
    def test_data_import(self):
        """测试数据导入模块"""
        print("\n" + "="*60)
        print("测试数据导入模块")
        print("="*60)
        
        # 创建测试数据
        test_df = pd.DataFrame({
            '案件编号': ['A2024001', 'A2024002', 'A2024003', 'A2024004'],
            '案件名称': ['小区盗窃案', '商场扒窃案', '入室抢劫案', '电动车盗窃案'],
            '案件类型': ['盗窃', '盗窃', '抢劫', '盗窃'],
            '报案日期': ['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-18'],
            '案件状态': ['已立案', '已破案', '已立案', '已结案'],
            '办案民警': ['张警官', '李警官', '王警官', '赵警官'],
            '损失金额': [5000, 3000, 20000, 2500]
        })
        
        # 保存为Excel
        test_df.to_excel('test_data.xlsx', index=False)
        test_df.to_csv('test_data.csv', index=False, encoding='utf-8-sig')
        
        try:
            # 测试Excel导入
            df_excel = DataImporter.import_excel('test_data.xlsx')
            self.log_test("数据导入", "Excel导入", "通过", f"成功导入 {len(df_excel)} 条记录")
            
            # 测试CSV导入
            df_csv = DataImporter.import_csv('test_data.csv')
            self.log_test("数据导入", "CSV导入", "通过", f"成功导入 {len(df_csv)} 条记录")
            
            # 测试文件信息获取
            info = DataImporter.get_file_info('test_data.xlsx')
            self.log_test("数据导入", "文件信息获取", "通过", f"文件名: {info['文件名']}")
            
            return test_df
        except Exception as e:
            self.log_test("数据导入", "导入功能", "失败", str(e))
            return None
    
    def test_data_cleaning(self, df):
        """测试数据清洗模块"""
        print("\n" + "="*60)
        print("测试数据清洗模块")
        print("="*60)
        
        try:
            # 创建含重复和缺失值的数据
            test_df = df.copy()
            test_df = pd.concat([test_df, test_df.iloc[:1]], ignore_index=True)  # 添加重复
            test_df.loc[2, '案件名称'] = np.nan  # 添加缺失值
            
            # 测试去重
            cleaned_df, removed = DataCleaner.remove_duplicates(test_df)
            self.log_test("数据清洗", "数据去重", "通过", f"删除 {removed} 条重复记录")
            
            # 测试缺失值处理
            filled_df, count = DataCleaner.handle_missing_values(
                cleaned_df, strategy='fill_value', fill_value='未知'
            )
            self.log_test("数据清洗", "缺失值处理", "通过", f"处理 {count} 处缺失值")
            
            # 测试标准化
            std_df = pd.DataFrame({
                '身份证号': ['110101199001011234', '11010119900101123X', '123456789012345']
            })
            std_df = DataCleaner.apply_standardization(std_df, '身份证号', 'id_card')
            self.log_test("数据清洗", "身份证号标准化", "通过")
            
            return filled_df
        except Exception as e:
            self.log_test("数据清洗", "清洗功能", "失败", str(e))
            return df
    
    def test_data_analysis(self, df):
        """测试数据分析模块"""
        print("\n" + "="*60)
        print("测试数据分析模块")
        print("="*60)
        
        try:
            # 测试基础统计
            stats = DataAnalyzer.basic_statistics(df, ['损失金额'])
            self.log_test("数据分析", "基础统计", "通过", f"平均值: {stats.loc['mean', '损失金额']}")
            
            # 测试频次统计
            freq = DataAnalyzer.value_counts(df, '案件类型')
            self.log_test("数据分析", "频次统计", "通过", f"共 {len(freq)} 种案件类型")
            
            # 测试分组统计
            group = DataAnalyzer.group_analysis(df, '案件类型', '损失金额', 'sum')
            self.log_test("数据分析", "分组统计", "通过", f"按案件类型分组统计完成")
            
            # 测试时间趋势分析
            df['报案日期'] = pd.to_datetime(df['报案日期'])
            trend = DataAnalyzer.time_trend_analysis(df, '报案日期', freq='D')
            self.log_test("数据分析", "时间趋势分析", "通过", f"时间序列数据 {len(trend)} 条")
            
        except Exception as e:
            self.log_test("数据分析", "分析功能", "失败", str(e))
    
    def test_data_merge(self):
        """测试数据合并模块"""
        print("\n" + "="*60)
        print("测试数据合并模块")
        print("="*60)
        
        try:
            # 测试纵向合并
            df1 = pd.DataFrame({'A': [1, 2], 'B': ['a', 'b']})
            df2 = pd.DataFrame({'A': [3, 4], 'B': ['c', 'd']})
            merged = DataMerger.vertical_merge([df1, df2])
            self.log_test("数据合并", "纵向合并", "通过", f"合并后 {len(merged)} 行")
            
            # 测试横向合并
            df_left = pd.DataFrame({'ID': [1, 2], '姓名': ['张三', '李四']})
            df_right = pd.DataFrame({'ID': [1, 2], '部门': ['技术部', '销售部']})
            joined = DataMerger.horizontal_merge(df_left, df_right, on='ID')
            self.log_test("数据合并", "横向合并", "通过", f"合并后 {len(joined)} 行")
            
        except Exception as e:
            self.log_test("数据合并", "合并功能", "失败", str(e))
    
    def test_pivot_analysis(self):
        """测试透视表分析模块"""
        print("\n" + "="*60)
        print("测试透视表分析模块")
        print("="*60)
        
        try:
            df = pd.DataFrame({
                '案件类型': ['盗窃', '盗窃', '诈骗', '诈骗'],
                '案件状态': ['已立案', '已破案', '已立案', '已破案'],
                '损失金额': [5000, 3000, 10000, 8000]
            })
            
            # 测试透视表
            pivot = PivotAnalyzer.create_pivot(df, '案件类型', '案件状态', '损失金额', 'sum')
            self.log_test("透视分析", "透视表", "通过", f"透视表 {pivot.shape}")
            
            # 测试交叉分析
            cross = PivotAnalyzer.cross_analysis(df, '案件类型', '案件状态')
            self.log_test("透视分析", "交叉分析", "通过", f"交叉表 {cross.shape}")
            
            # 测试多维度分析
            multi = PivotAnalyzer.multi_dimension_analysis(
                df, ['案件类型', '案件状态'], '损失金额', 'sum'
            )
            self.log_test("透视分析", "多维度分析", "通过", f"分析结果 {len(multi)} 行")
            
        except Exception as e:
            self.log_test("透视分析", "分析功能", "失败", str(e))
    
    def test_text_analysis(self):
        """测试文本分析模块"""
        print("\n" + "="*60)
        print("测试文本分析模块")
        print("="*60)
        
        try:
            text = "某小区发生入室盗窃案件，嫌疑人通过技术开锁进入室内，盗走现金和笔记本电脑。"
            
            # 测试关键词提取
            keywords = TextAnalyzer.extract_keywords(text, top_k=5)
            self.log_test("文本分析", "关键词提取", "通过", f"提取 {len(keywords)} 个关键词")
            
            # 测试词频统计
            freq = TextAnalyzer.word_frequency(text, top_n=10)
            self.log_test("文本分析", "词频统计", "通过", f"统计 {len(freq)} 个词")
            
        except Exception as e:
            self.log_test("文本分析", "分析功能", "失败", str(e))
    
    def test_database(self):
        """测试数据库模块"""
        print("\n" + "="*60)
        print("测试数据库模块")
        print("="*60)
        
        try:
            db = DatabaseManager("test_system.db")
            
            # 测试写入
            test_df = pd.DataFrame({
                'case_id': ['A001', 'A002'],
                'case_name': ['测试案件1', '测试案件2'],
                'case_type': ['盗窃', '诈骗']
            })
            db.df_to_sql(test_df, "test_table", "replace")
            self.log_test("数据库", "数据写入", "通过", "成功写入测试数据")
            
            # 测试读取
            df_read = db.sql_to_df("test_table")
            self.log_test("数据库", "数据读取", "通过", f"读取 {len(df_read)} 条记录")
            
            # 测试日志
            db.log_operation("测试", "系统测试操作")
            logs = db.get_logs(limit=5)
            self.log_test("数据库", "操作日志", "通过", f"日志记录 {len(logs)} 条")
            
            db.close()
            
        except Exception as e:
            self.log_test("数据库", "数据库功能", "失败", str(e))
    
    def test_data_export(self, df):
        """测试数据导出模块"""
        print("\n" + "="*60)
        print("测试数据导出模块")
        print("="*60)
        
        try:
            # 测试Excel导出
            DataExporter.export_excel(df, 'test_export.xlsx', title="测试导出")
            self.log_test("数据导出", "Excel导出", "通过", "文件: test_export.xlsx")
            
            # 测试CSV导出
            DataExporter.export_csv(df, 'test_export.csv')
            self.log_test("数据导出", "CSV导出", "通过", "文件: test_export.csv")
            
        except Exception as e:
            self.log_test("数据导出", "导出功能", "失败", str(e))
    
    def generate_report(self):
        """生成测试报告"""
        print("\n" + "="*60)
        print("测试报告汇总")
        print("="*60)
        
        df_results = pd.DataFrame(self.test_results)
        
        total = len(df_results)
        passed = len(df_results[df_results['状态'] == '通过'])
        failed = len(df_results[df_results['状态'] == '失败'])
        
        print(f"\n总测试项: {total}")
        print(f"通过: {passed} ({passed/total*100:.1f}%)")
        print(f"失败: {failed} ({failed/total*100:.1f}%)")
        
        print("\n详细结果:")
        print(df_results.to_string(index=False))
        
        # 按模块统计
        print("\n按模块统计:")
        module_stats = df_results.groupby('模块')['状态'].apply(
            lambda x: f"通过: {sum(x=='通过')}/{len(x)}"
        )
        print(module_stats.to_string())
        
        return df_results
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*60)
        print("公安办案数据分析与文案制作辅助工具 - 功能测试")
        print("="*60)
        
        # 测试各模块
        df = self.test_data_import()
        if df is not None:
            df = self.test_data_cleaning(df)
            self.test_data_analysis(df)
            self.test_data_export(df)
        
        self.test_data_merge()
        self.test_pivot_analysis()
        self.test_text_analysis()
        self.test_database()
        
        # 生成报告
        results = self.generate_report()
        
        # 清理测试文件
        for f in ['test_data.xlsx', 'test_data.csv', 'test_export.xlsx', 
                  'test_export.csv', 'test_system.db']:
            if os.path.exists(f):
                os.remove(f)
        
        return results


if __name__ == "__main__":
    tester = SystemTester()
    tester.run_all_tests()
