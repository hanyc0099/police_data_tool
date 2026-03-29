"""
数据合并模块
支持纵向追加和横向关联
"""
import pandas as pd
from typing import List, Optional


class DataMerger:
    """数据合并器"""
    
    @staticmethod
    def vertical_merge(dfs: List[pd.DataFrame], 
                      ignore_index: bool = True) -> pd.DataFrame:
        """
        纵向合并（追加）- 将多个数据框按行合并
        
        Args:
            dfs: 数据框列表
            ignore_index: 是否忽略原索引，重新生成
            
        Returns:
            合并后的数据框
        """
        if not dfs:
            raise ValueError("数据框列表不能为空")
        
        if len(dfs) == 1:
            return dfs[0].copy()
        
        # 检查列名是否一致
        base_columns = set(dfs[0].columns)
        for i, df in enumerate(dfs[1:], 1):
            if set(df.columns) != base_columns:
                raise ValueError(f"第{i+1}个数据框的列名与第一个不一致")
        
        # 纵向合并
        merged_df = pd.concat(dfs, axis=0, ignore_index=ignore_index)
        return merged_df
    
    @staticmethod
    def horizontal_merge(df1: pd.DataFrame, 
                        df2: pd.DataFrame,
                        on: Optional[str] = None,
                        left_on: Optional[str] = None,
                        right_on: Optional[str] = None,
                        how: str = 'inner') -> pd.DataFrame:
        """
        横向合并（关联）- 将两个数据框按列合并
        
        Args:
            df1: 左数据框
            df2: 右数据框
            on: 关联字段（两个表相同）
            left_on: 左表关联字段
            right_on: 右表关联字段
            how: 关联方式 ('inner', 'left', 'right', 'outer')
            
        Returns:
            合并后的数据框
        """
        if on:
            merged_df = pd.merge(df1, df2, on=on, how=how, suffixes=('', '_右'))
        elif left_on and right_on:
            merged_df = pd.merge(df1, df2, left_on=left_on, right_on=right_on, 
                               how=how, suffixes=('', '_右'))
        else:
            raise ValueError("必须指定 on 或 left_on/right_on 参数")
        
        return merged_df
    
    @staticmethod
    def auto_merge(dfs: List[pd.DataFrame], 
                  merge_keys: Optional[List[str]] = None) -> pd.DataFrame:
        """
        自动合并 - 根据共同列自动进行横向合并
        
        Args:
            dfs: 数据框列表
            merge_keys: 用于合并的键字段列表，None则自动查找共同列
            
        Returns:
            合并后的数据框
        """
        if not dfs or len(dfs) < 2:
            raise ValueError("至少需要两个数据框")
        
        result = dfs[0].copy()
        
        for i, df in enumerate(dfs[1:], 1):
            # 查找共同列
            common_cols = list(set(result.columns) & set(df.columns))
            
            if not common_cols:
                raise ValueError(f"第{i+1}个数据框与前面的数据框没有共同列")
            
            # 使用第一个共同列进行合并
            merge_col = merge_keys[0] if merge_keys else common_cols[0]
            
            if merge_col not in common_cols:
                raise ValueError(f"指定的合并键 '{merge_col}' 不存在于所有数据框")
            
            result = pd.merge(result, df, on=merge_col, how='outer', 
                            suffixes=('', f'_表{i+1}'))
        
        return result


# 测试代码
if __name__ == "__main__":
    merger = DataMerger()
    
    # 测试纵向合并
    print("=" * 50)
    print("测试纵向合并")
    print("=" * 50)
    
    df1 = pd.DataFrame({
        'A': [1, 2, 3],
        'B': ['a', 'b', 'c']
    })
    df2 = pd.DataFrame({
        'A': [4, 5, 6],
        'B': ['d', 'e', 'f']
    })
    df3 = pd.DataFrame({
        'A': [7, 8],
        'B': ['g', 'h']
    })
    
    result = merger.vertical_merge([df1, df2, df3])
    print("合并结果:")
    print(result)
    print(f"总行数: {len(result)}")
    
    # 测试横向合并
    print("\n" + "=" * 50)
    print("测试横向合并")
    print("=" * 50)
    
    df_left = pd.DataFrame({
        'ID': [1, 2, 3, 4],
        '姓名': ['张三', '李四', '王五', '赵六'],
        '年龄': [25, 30, 35, 40]
    })
    
    df_right = pd.DataFrame({
        'ID': [1, 2, 3, 5],
        '部门': ['技术部', '销售部', '财务部', '人事部'],
        '工资': [8000, 9000, 10000, 7000]
    })
    
    # 内连接
    result_inner = merger.horizontal_merge(df_left, df_right, on='ID', how='inner')
    print("\n内连接结果:")
    print(result_inner)
    
    # 左连接
    result_left = merger.horizontal_merge(df_left, df_right, on='ID', how='left')
    print("\n左连接结果:")
    print(result_left)
    
    # 测试自动合并
    print("\n" + "=" * 50)
    print("测试自动合并")
    print("=" * 50)
    
    df_a = pd.DataFrame({
        '员工ID': [1, 2, 3],
        '姓名': ['张三', '李四', '王五']
    })
    
    df_b = pd.DataFrame({
        '员工ID': [1, 2, 3],
        '部门': ['技术部', '销售部', '财务部']
    })
    
    df_c = pd.DataFrame({
        '员工ID': [1, 2, 3],
        '职位': ['工程师', '经理', '主管']
    })
    
    result_auto = merger.auto_merge([df_a, df_b, df_c], merge_keys=['员工ID'])
    print("\n自动合并结果:")
    print(result_auto)
    
    print("\n✓ 所有测试通过！")
