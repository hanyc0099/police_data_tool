"""
数据导入模块
"""
import pandas as pd
from typing import Optional, List, Dict, Any
import os


class DataImporter:
    """数据导入器"""
    
    @staticmethod
    def import_excel(file_path: str, sheet_name: Optional[str] = None, 
                     header: int = 0) -> pd.DataFrame:
        """
        导入Excel文件
        
        Args:
            file_path: Excel文件路径
            sheet_name: 工作表名称，None表示导入第一个
            header: 表头行索引，默认第0行
            
        Returns:
            DataFrame对象
        """
        try:
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name, header=header)
            else:
                df = pd.read_excel(file_path, header=header)
            return df
        except Exception as e:
            raise Exception(f"Excel导入失败: {str(e)}")
    
    @staticmethod
    def import_csv(file_path: str, encoding: Optional[str] = None,
                   delimiter: str = ',') -> pd.DataFrame:
        """
        导入CSV文件
        
        Args:
            file_path: CSV文件路径
            encoding: 文件编码，None表示自动识别
            delimiter: 分隔符，默认逗号
            
        Returns:
            DataFrame对象
        """
        try:
            # 尝试自动识别编码
            if encoding is None:
                encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']
                for enc in encodings:
                    try:
                        df = pd.read_csv(file_path, encoding=enc, delimiter=delimiter)
                        return df
                    except:
                        continue
                raise Exception("无法识别文件编码")
            else:
                df = pd.read_csv(file_path, encoding=encoding, delimiter=delimiter)
                return df
        except Exception as e:
            raise Exception(f"CSV导入失败: {str(e)}")
    
    @staticmethod
    def import_txt(file_path: str, encoding: str = 'utf-8',
                   delimiter: Optional[str] = None) -> pd.DataFrame:
        """
        导入TXT文本文件
        
        Args:
            file_path: TXT文件路径
            encoding: 文件编码
            delimiter: 分隔符，None表示按行读取
            
        Returns:
            DataFrame对象
        """
        try:
            if delimiter:
                df = pd.read_csv(file_path, encoding=encoding, delimiter=delimiter)
            else:
                # 按行读取，作为单列数据
                with open(file_path, 'r', encoding=encoding) as f:
                    lines = f.readlines()
                df = pd.DataFrame({'内容': [line.strip() for line in lines]})
            return df
        except Exception as e:
            raise Exception(f"TXT导入失败: {str(e)}")
    
    @staticmethod
    def get_excel_sheets(file_path: str) -> List[str]:
        """
        获取Excel文件中的所有工作表名称
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            工作表名称列表
        """
        try:
            xl = pd.ExcelFile(file_path)
            return xl.sheet_names
        except Exception as e:
            raise Exception(f"获取工作表失败: {str(e)}")
    
    @staticmethod
    def get_file_info(file_path: str) -> Dict[str, Any]:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            stat = os.stat(file_path)
            return {
                '文件名': os.path.basename(file_path),
                '文件路径': file_path,
                '文件大小': f"{stat.st_size / 1024:.2f} KB",
                '修改时间': pd.to_datetime(stat.st_mtime, unit='s').strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            raise Exception(f"获取文件信息失败: {str(e)}")
