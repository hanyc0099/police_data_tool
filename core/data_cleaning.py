"""
数据清洗模块
"""
import pandas as pd
import numpy as np
import re
from typing import List, Optional, Any


class DataCleaner:
    """数据清洗器"""
    
    @staticmethod
    def remove_duplicates(df: pd.DataFrame, 
                          subset: Optional[List[str]] = None,
                          keep: str = 'first') -> tuple[pd.DataFrame, int]:
        """
        删除重复记录
        
        Args:
            df: 输入数据框
            subset: 用于判断重复的字段列表，None表示所有字段
            keep: 保留哪个重复项 ('first', 'last', False)
            
        Returns:
            (清洗后的数据框, 删除的记录数)
        """
        initial_rows = len(df)
        df_cleaned = df.drop_duplicates(subset=subset, keep=keep)
        removed_rows = initial_rows - len(df_cleaned)
        return df_cleaned, removed_rows
    
    @staticmethod
    def handle_missing_values(df: pd.DataFrame,
                              strategy: str = 'delete',
                              subset: Optional[List[str]] = None,
                              fill_value: Optional[Any] = None) -> tuple[pd.DataFrame, int]:
        """
        处理缺失值
        
        Args:
            df: 输入数据框
            strategy: 处理策略 ('delete_row', 'delete_col', 'fill_value')
            subset: 处理的字段列表
            fill_value: 填充值
            
        Returns:
            (处理后的数据框, 处理的记录数)
        """
        df_cleaned = df.copy()
        processed_count = 0
        
        if strategy == 'delete_row':
            before_count = len(df_cleaned)
            df_cleaned = df_cleaned.dropna(subset=subset)
            processed_count = before_count - len(df_cleaned)
        elif strategy == 'delete_col':
            before_cols = len(df_cleaned.columns)
            df_cleaned = df_cleaned.dropna(axis=1, subset=subset)
            processed_count = before_cols - len(df_cleaned.columns)
        elif strategy == 'fill_value' and fill_value is not None:
            if subset:
                for col in subset:
                    count = df_cleaned[col].isna().sum()
                    df_cleaned[col] = df_cleaned[col].fillna(fill_value)
                    processed_count += count
            else:
                processed_count = df_cleaned.isna().sum().sum()
                df_cleaned = df_cleaned.fillna(fill_value)
                
        return df_cleaned, processed_count
    
    @staticmethod
    def standardize_id_card(id_str: str) -> str:
        """
        标准化身份证号
        
        Args:
            id_str: 身份证号字符串
            
        Returns:
            标准化后的身份证号
        """
        if pd.isna(id_str):
            return id_str
            
        id_str = str(id_str).strip()
        # 去除非数字字符
        id_str = re.sub(r'\D', '', id_str)
        
        if len(id_str) == 15:
            # 15位转18位
            year_prefix = '19' if int(id_str[6:8]) > 20 else '20'
            id_17 = id_str[:6] + year_prefix + id_str[6:]
            # 计算校验码（简化处理，实际应使用完整算法）
            check_code = DataCleaner._calculate_id_check(id_17)
            return id_17 + check_code
        elif len(id_str) == 18:
            return id_str
        else:
            return id_str  # 返回原值，标记为无效
    
    @staticmethod
    def _calculate_id_check(id_17: str) -> str:
        """计算身份证校验码"""
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check_codes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
        
        try:
            sum_val = sum(int(id_17[i]) * weights[i] for i in range(17))
            return check_codes[sum_val % 11]
        except:
            return 'X'
    
    @staticmethod
    def standardize_phone(phone_str: str) -> str:
        """
        标准化手机号
        
        Args:
            phone_str: 手机号字符串
            
        Returns:
            标准化后的手机号
        """
        if pd.isna(phone_str):
            return phone_str
            
        phone_str = str(phone_str).strip()
        # 去除非数字字符
        phone_str = re.sub(r'\D', '', phone_str)
        
        # 验证11位手机号
        if len(phone_str) == 11 and phone_str.startswith('1'):
            return phone_str
        else:
            return phone_str  # 返回原值，标记为无效
    
    @staticmethod
    def standardize_date(date_val, output_format: str = '%Y-%m-%d') -> str:
        """
        标准化日期格式
        
        Args:
            date_val: 日期值
            output_format: 输出格式
            
        Returns:
            标准化后的日期字符串
        """
        if pd.isna(date_val):
            return date_val
            
        formats = ['%Y-%m-%d', '%Y/%m/%d', '%d-%m-%Y', '%Y年%m月%d日', 
                   '%Y%m%d', '%d/%m/%Y', '%m/%d/%Y']
        
        date_str = str(date_val).strip()
        
        for fmt in formats:
            try:
                dt = pd.to_datetime(date_str, format=fmt)
                return dt.strftime(output_format)
            except:
                continue
                
        # 尝试自动解析
        try:
            dt = pd.to_datetime(date_str)
            return dt.strftime(output_format)
        except:
            return date_str  # 返回原值
    
    @staticmethod
    def apply_standardization(df: pd.DataFrame, column: str, std_type: str) -> pd.DataFrame:
        """
        对指定列应用标准化
        
        Args:
            df: 输入数据框
            column: 列名
            std_type: 标准化类型 ('id_card', 'phone', 'date')
            
        Returns:
            处理后的数据框
        """
        df_cleaned = df.copy()
        
        if std_type == 'id_card':
            df_cleaned[column] = df_cleaned[column].apply(DataCleaner.standardize_id_card)
        elif std_type == 'phone':
            df_cleaned[column] = df_cleaned[column].apply(DataCleaner.standardize_phone)
        elif std_type == 'date':
            df_cleaned[column] = df_cleaned[column].apply(DataCleaner.standardize_date)
            
        return df_cleaned
    
    @staticmethod
    def detect_outliers(df: pd.DataFrame, column: str, method: str = 'iqr') -> pd.DataFrame:
        """
        检测异常值
        
        Args:
            df: 输入数据框
            column: 要检测的数值列
            method: 检测方法 ('iqr' - 四分位距法, 'zscore' - Z分数法)
            
        Returns:
            包含异常值的行
        """
        if column not in df.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        # 确保是数值列
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"列 '{column}' 不是数值类型")
        
        df_copy = df.copy()
        
        if method == 'iqr':
            # 四分位距法
            Q1 = df_copy[column].quantile(0.25)
            Q3 = df_copy[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = df_copy[(df_copy[column] < lower_bound) | (df_copy[column] > upper_bound)]
            
        elif method == 'zscore':
            # Z分数法
            mean = df_copy[column].mean()
            std = df_copy[column].std()
            z_scores = (df_copy[column] - mean) / std
            outliers = df_copy[abs(z_scores) > 3]
        else:
            raise ValueError(f"不支持的检测方法: {method}")
        
        return outliers
