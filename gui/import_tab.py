"""
数据导入标签页
"""
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as tb
import pandas as pd
from core.data_import import DataImporter


class ImportTab:
    """数据导入标签页"""

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = self.create_ui()

    def create_ui(self):
        """创建UI"""
        frame = tb.Frame(self.parent)

        # 标题
        title = tb.Label(frame, text="数据导入", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 数据源选择按钮组
        btn_frame = tb.Frame(frame)
        btn_frame.pack(pady=10)

        tb.Button(btn_frame, text="📊 Excel文件", bootstyle="primary",
                  command=lambda: self.show_import_dialog("excel")).pack(side=tk.LEFT, padx=10)
        tb.Button(btn_frame, text="📄 CSV文件", bootstyle="info",
                  command=lambda: self.show_import_dialog("csv")).pack(side=tk.LEFT, padx=10)
        tb.Button(btn_frame, text="📝 TXT文本", bootstyle="secondary",
                  command=lambda: self.show_import_dialog("txt")).pack(side=tk.LEFT, padx=10)

        # 导入设置区域
        settings_frame = tb.LabelFrame(frame, text="导入设置")
        settings_frame.pack(fill=tk.X, padx=50, pady=20)
        inner = tb.Frame(settings_frame)
        inner.pack(fill=tk.X, padx=20, pady=20)

        self.header_var = tk.BooleanVar(value=True)
        tb.Checkbutton(inner, text="第一行作为表头", variable=self.header_var).pack(anchor=tk.W)

        self.encoding_var = tk.StringVar(value="自动识别")
        tb.Label(inner, text="文件编码:").pack(anchor=tk.W, pady=(10, 0))
        tb.Combobox(inner, textvariable=self.encoding_var,
                   values=["自动识别", "UTF-8", "GBK", "GB2312"],
                   state="readonly").pack(fill=tk.X, pady=5)

        # 文件信息显示
        info_frame = tb.LabelFrame(frame, text="文件信息")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=10)
        self.info_text = tk.Text(info_frame, height=15, width=80)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.info_text.insert("1.0", "请选择文件进行导入...")
        self.info_text.config(state=tk.DISABLED)

        return frame

    def show_import_dialog(self, file_type):
        """显示导入对话框"""
        if file_type == "excel":
            file_path = filedialog.askopenfilename(
                title="选择Excel文件",
                filetypes=[("Excel文件", "*.xlsx *.xls")]
            )
            if file_path:
                self.import_excel(file_path)
        elif file_type == "csv":
            file_path = filedialog.askopenfilename(
                title="选择CSV文件",
                filetypes=[("CSV文件", "*.csv")]
            )
            if file_path:
                self.import_csv(file_path)
        elif file_type == "txt":
            file_path = filedialog.askopenfilename(
                title="选择TXT文件",
                filetypes=[("文本文件", "*.txt")]
            )
            if file_path:
                self.import_txt(file_path)

    def import_excel(self, file_path):
        """导入Excel"""
        try:
            df = DataImporter.import_excel(file_path)
            self.app.load_data(df, file_path)
            self.show_file_info(file_path, df)
            messagebox.showinfo("成功", f"成功导入 {len(df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def import_csv(self, file_path):
        """导入CSV"""
        try:
            df = DataImporter.import_csv(file_path)
            self.app.load_data(df, file_path)
            self.show_file_info(file_path, df)
            messagebox.showinfo("成功", f"成功导入 {len(df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def import_txt(self, file_path):
        """导入TXT"""
        try:
            df = DataImporter.import_txt(file_path)
            self.app.load_data(df, file_path)
            self.show_file_info(file_path, df)
            messagebox.showinfo("成功", f"成功导入 {len(df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_file_info(self, file_path, df):
        """显示文件信息"""
        info = DataImporter.get_file_info(file_path)
        info_text = f"文件信息:\n"
        for key, value in info.items():
            info_text += f"  {key}: {value}\n"
        info_text += f"\n数据概览:\n"
        info_text += f"  记录数: {len(df)}\n"
        info_text += f"  字段数: {len(df.columns)}\n"
        info_text += f"  字段列表: {', '.join(df.columns.tolist())}\n\n"
        info_text += f"前5行预览:\n{df.head().to_string()}"

        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert("1.0", info_text)
        self.info_text.config(state=tk.DISABLED)
