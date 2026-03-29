"""
数据分析模块
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional


class DataAnalyzer:
    """数据分析器"""
    
    @staticmethod
    def basic_statistics(df: pd.DataFrame, 
                        columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        基础统计分析
        
        Args:
            df: 输入数据框
            columns: 分析的字段列表，None表示所有数值字段
            
        Returns:
            统计结果数据框
        """
        if columns is None:
            # 自动选择数值型列
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not columns:
            return pd.DataFrame()
        
        stats = df[columns].agg(['count', 'mean', 'std', 'min', 'max'])
        stats.loc['median'] = df[columns].median()
        
        return stats.round(2)
    
    @staticmethod
    def value_counts(df: pd.DataFrame, 
                    column: str, 
                    top_n: Optional[int] = None) -> pd.DataFrame:
        """
        频次统计分析
        
        Args:
            df: 输入数据框
            column: 分析字段
            top_n: 返回前N个结果，None表示全部
            
        Returns:
            频次统计结果
        """
        counts = df[column].value_counts()
        if top_n:
            counts = counts.head(top_n)
        
        result = pd.DataFrame({
            '取值': counts.index,
            '频次': counts.values,
            '占比': (counts.values / len(df) * 100).round(2)
        })
        return result
    
    @staticmethod
    def group_analysis(df: pd.DataFrame,
                      group_by: str,
                      agg_column: Optional[str] = None,
                      agg_func: str = 'count') -> pd.DataFrame:
        """
        分组统计分析
        
        Args:
            df: 输入数据框
            group_by: 分组字段
            agg_column: 聚合字段
            agg_func: 聚合函数 ('count', 'sum', 'mean', 'max', 'min')
            
        Returns:
            分组统计结果
        """
        if agg_func == 'count':
            result = df.groupby(group_by).size().reset_index(name='计数')
        else:
            if agg_column is None:
                raise ValueError("非计数聚合需要提供聚合字段")
            result = df.groupby(group_by)[agg_column].agg(agg_func).reset_index()
            result.columns = [group_by, f'{agg_func}_{agg_column}']
        
        return result
    
    @staticmethod
    def time_trend_analysis(df: pd.DataFrame,
                           date_column: str,
                           value_column: Optional[str] = None,
                           freq: str = 'ME') -> pd.DataFrame:
        """
        时间趋势分析
        
        Args:
            df: 输入数据框
            date_column: 日期字段名
            value_column: 数值字段名，None则计数
            freq: 时间频率 ('D', 'W', 'ME'/'MS', 'YE'/'YS')
            
        Returns:
            时间趋势数据
        """
        df_copy = df.copy()
        df_copy[date_column] = pd.to_datetime(df_copy[date_column], errors='coerce')
        df_copy = df_copy.dropna(subset=[date_column])
        
        # 兼容新旧版本pandas的频率别名
        freq_mapping = {
            'M': 'ME',  # 月末
            'MS': 'MS',  # 月初
            'Q': 'QE',  # 季末
            'QS': 'QS',  # 季初
            'A': 'YE',  # 年末
            'Y': 'YE',  # 年末
            'YS': 'YS',  # 年初
        }
        if freq in freq_mapping:
            freq = freq_mapping[freq]
        
        if value_column:
            result = df_copy.set_index(date_column)[value_column].resample(freq).sum()
        else:
            result = df_copy.set_index(date_column).resample(freq).size()
        
        result = result.reset_index()
        result.columns = [date_column, '数值']
        return result
    
    @staticmethod
    def cross_analysis(df: pd.DataFrame, 
                      row_column: str, 
                      col_column: str,
                      value_column: Optional[str] = None,
                      aggfunc: str = 'count') -> pd.DataFrame:
        """
        交叉分析（列联表）
        
        Args:
            df: 输入数据框
            row_column: 行字段
            col_column: 列字段
            value_column: 值字段，None则计数
            aggfunc: 聚合函数 ('count', 'sum', 'mean')
            
        Returns:
            交叉分析表
        """
        if value_column is None:
            # 计数
            result = pd.crosstab(df[row_column], df[col_column])
        else:
            # 按指定字段聚合
            if aggfunc == 'sum':
                result = pd.pivot_table(df, values=value_column, 
                                       index=row_column, columns=col_column, 
                                       aggfunc='sum', fill_value=0)
            elif aggfunc == 'mean':
                result = pd.pivot_table(df, values=value_column, 
                                       index=row_column, columns=col_column, 
                                       aggfunc='mean', fill_value=0)
            else:
                result = pd.crosstab(df[row_column], df[col_column])
        
        return result
