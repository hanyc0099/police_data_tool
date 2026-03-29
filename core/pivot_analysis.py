"""
透视表分析模块
支持多维度交叉分析
"""
import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Any


class PivotAnalyzer:
    """透视表分析器"""
    
    @staticmethod
    def create_pivot(df: pd.DataFrame,
                    index: str or List[str],
                    columns: Optional[str] = None,
                    values: Optional[str] = None,
                    aggfunc: str = 'count') -> pd.DataFrame:
        """
        创建透视表
        
        Args:
            df: 数据框
            index: 行索引字段
            columns: 列字段
            values: 值字段
            aggfunc: 聚合函数 ('count', 'sum', 'mean', 'max', 'min')
            
        Returns:
            透视表数据框
        """
        try:
            pivot_table = pd.pivot_table(
                df,
                index=index,
                columns=columns,
                values=values,
                aggfunc=aggfunc,
                fill_value=0,
                margins=True,
                margins_name='总计'
            )
            return pivot_table
        except Exception as e:
            raise Exception(f"创建透视表失败: {str(e)}")
    
    @staticmethod
    def cross_analysis(df: pd.DataFrame,
                      row_field: str,
                      col_field: str,
                      value_field: Optional[str] = None,
                      aggfunc: str = 'count') -> pd.DataFrame:
        """
        二维交叉分析
        
        Args:
            df: 数据框
            row_field: 行字段
            col_field: 列字段
            value_field: 值字段，None则计数
            aggfunc: 聚合函数
            
        Returns:
            交叉分析结果
        """
        try:
            if value_field is None:
                # 计数模式
                result = pd.crosstab(
                    df[row_field],
                    df[col_field],
                    margins=True,
                    margins_name='总计'
                )
            else:
                # 聚合模式
                result = pd.crosstab(
                    df[row_field],
                    df[col_field],
                    values=df[value_field],
                    aggfunc=aggfunc,
                    margins=True,
                    margins_name='总计'
                )
            return result
        except Exception as e:
            raise Exception(f"交叉分析失败: {str(e)}")
    
    @staticmethod
    def multi_dimension_analysis(df: pd.DataFrame,
                                dimensions: List[str],
                                measure: str,
                                aggfunc: str = 'sum') -> pd.DataFrame:
        """
        多维度分析
        
        Args:
            df: 数据框
            dimensions: 维度字段列表
            measure: 度量字段
            aggfunc: 聚合函数
            
        Returns:
            多维度分析结果
        """
        try:
            result = df.groupby(dimensions)[measure].agg(aggfunc).reset_index()
            result.columns = dimensions + [f'{aggfunc}_{measure}']
            return result
        except Exception as e:
            raise Exception(f"多维度分析失败: {str(e)}")
    
    @staticmethod
    def percentage_analysis(df: pd.DataFrame,
                           row_field: str,
                           col_field: str,
                           value_field: Optional[str] = None) -> pd.DataFrame:
        """
        占比分析（行百分比、列百分比）
        
        Args:
            df: 数据框
            row_field: 行字段
            col_field: 列字段
            value_field: 值字段
            
        Returns:
            占比分析结果字典
        """
        try:
            # 获取基础交叉表
            if value_field is None:
                cross_tab = pd.crosstab(df[row_field], df[col_field])
            else:
                cross_tab = pd.crosstab(df[row_field], df[col_field], 
                                       values=df[value_field], aggfunc='sum')
            
            # 行百分比
            row_pct = cross_tab.div(cross_tab.sum(axis=1), axis=0) * 100
            
            # 列百分比
            col_pct = cross_tab.div(cross_tab.sum(axis=0), axis=1) * 100
            
            # 总百分比
            total_pct = cross_tab / cross_tab.sum().sum() * 100
            
            return {
                '基础数据': cross_tab,
                '行百分比': row_pct.round(2),
                '列百分比': col_pct.round(2),
                '总百分比': total_pct.round(2)
            }
        except Exception as e:
            raise Exception(f"占比分析失败: {str(e)}")


# 测试代码
if __name__ == "__main__":
    analyzer = PivotAnalyzer()
    
    # 创建测试数据
    data = {
        '案件类型': ['盗窃', '盗窃', '诈骗', '诈骗', '伤害', '伤害', '盗窃', '诈骗'],
        '案件状态': ['已立案', '已破案', '已立案', '已破案', '已立案', '已破案', '已立案', '已立案'],
        '月份': ['1月', '1月', '1月', '2月', '2月', '2月', '3月', '3月'],
        '损失金额': [5000, 3000, 10000, 8000, 2000, 1500, 6000, 12000]
    }
    df = pd.DataFrame(data)
    
    print("=" * 60)
    print("测试数据:")
    print("=" * 60)
    print(df)
    
    # 测试透视表
    print("\n" + "=" * 60)
    print("测试透视表（案件类型 × 案件状态）")
    print("=" * 60)
    pivot = analyzer.create_pivot(df, index='案件类型', columns='案件状态', values='损失金额', aggfunc='sum')
    print(pivot)
    
    # 测试交叉分析
    print("\n" + "=" * 60)
    print("测试交叉分析（案件类型 × 月份）")
    print("=" * 60)
    cross = analyzer.cross_analysis(df, row_field='案件类型', col_field='月份')
    print(cross)
    
    # 测试多维度分析
    print("\n" + "=" * 60)
    print("测试多维度分析（案件类型 + 案件状态）")
    print("=" * 60)
    multi = analyzer.multi_dimension_analysis(df, 
                                             dimensions=['案件类型', '案件状态'],
                                             measure='损失金额',
                                             aggfunc='sum')
    print(multi)
    
    # 测试占比分析
    print("\n" + "=" * 60)
    print("测试占比分析")
    print("=" * 60)
    pct = analyzer.percentage_analysis(df, row_field='案件类型', col_field='月份')
    print("\n基础数据:")
    print(pct['基础数据'])
    print("\n行百分比:")
    print(pct['行百分比'])
    
    print("\n✓ 所有测试通过！")
