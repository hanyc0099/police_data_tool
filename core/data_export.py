"""
数据导出模块
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows
from typing import Optional


class DataExporter:
    """数据导出器"""
    
    @staticmethod
    def export_excel(df: pd.DataFrame, 
                    output_path: str, 
                    sheet_name: str = "数据",
                    title: Optional[str] = None) -> bool:
        """
        导出为格式化的Excel文件
        
        Args:
            df: 数据框
            output_path: 输出文件路径
            sheet_name: 工作表名称
            title: 标题（可选）
            
        Returns:
            是否成功
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = sheet_name
            
            start_row = 1
            
            # 添加标题
            if title:
                title_cell = ws.cell(row=1, column=1, value=title)
                title_cell.font = Font(name='微软雅黑', size=16, bold=True)
                title_cell.alignment = Alignment(horizontal='center', vertical='center')
                ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(df.columns))
                start_row = 2
            
            # 写入表头
            header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
            header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            header_alignment = Alignment(horizontal='center', vertical='center')
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            for col_idx, col_name in enumerate(df.columns, start=1):
                cell = ws.cell(row=start_row, column=col_idx, value=col_name)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border
            
            # 写入数据
            data_font = Font(name='微软雅黑', size=10)
            data_alignment = Alignment(vertical='center')
            
            for row_idx, row_data in enumerate(df.values, start=start_row+1):
                for col_idx, cell_value in enumerate(row_data, start=1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=cell_value)
                    cell.font = data_font
                    cell.alignment = data_alignment
                    cell.border = thin_border
            
            # 自动调整列宽
            for col_idx, col_name in enumerate(df.columns, start=1):
                max_length = len(str(col_name))
                for value in df[col_name].astype(str):
                    max_length = max(max_length, min(len(str(value)), 50))  # 限制最大宽度
                ws.column_dimensions[chr(64 + col_idx) if col_idx <= 26 else 'A' + chr(64 + col_idx - 26)].width = max_length + 4
            
            wb.save(output_path)
            return True
            
        except Exception as e:
            raise Exception(f"Excel导出失败: {str(e)}")
    
    @staticmethod
    def export_csv(df: pd.DataFrame, 
                  output_path: str, 
                  encoding: str = 'utf-8-sig') -> bool:
        """
        导出为CSV文件
        
        Args:
            df: 数据框
            output_path: 输出文件路径
            encoding: 文件编码
            
        Returns:
            是否成功
        """
        try:
            df.to_csv(output_path, index=False, encoding=encoding)
            return True
        except Exception as e:
            raise Exception(f"CSV导出失败: {str(e)}")
