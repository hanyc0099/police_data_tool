"""
数据清洗标签页
"""
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as tb
from core.data_cleaning import DataCleaner


class CleaningTab:
    """数据清洗标签页"""

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = self.create_ui()

    def create_ui(self):
        """创建UI"""
        frame = tb.Frame(self.parent)

        # 标题
        title = tb.Label(frame, text="数据清洗", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 去重区域
        dedup_frame = tb.LabelFrame(frame, text="数据去重")
        dedup_frame.pack(fill=tk.X, padx=30, pady=10)
        dedup_inner = tb.Frame(dedup_frame)
        dedup_inner.pack(fill=tk.X, padx=15, pady=15)

        self.dedup_mode = tk.StringVar(value="all")
        tb.Radiobutton(dedup_inner, text="全字段去重", variable=self.dedup_mode,
                      value="all").pack(anchor=tk.W)
        tb.Radiobutton(dedup_inner, text="指定字段去重", variable=self.dedup_mode,
                      value="subset").pack(anchor=tk.W)

        self.dedup_col_var = tk.StringVar()
        self.dedup_combo = tb.Combobox(dedup_inner, textvariable=self.dedup_col_var,
                   values=[], state="readonly")
        self.dedup_combo.pack(fill=tk.X, pady=5)
        tb.Button(dedup_inner, text="执行去重", bootstyle="primary",
                 command=self.remove_duplicates).pack(pady=10)

        # 缺失值处理区域
        missing_frame = tb.LabelFrame(frame, text="缺失值处理")
        missing_frame.pack(fill=tk.X, padx=30, pady=10)
        missing_inner = tb.Frame(missing_frame)
        missing_inner.pack(fill=tk.X, padx=15, pady=15)

        self.missing_strategy = tk.StringVar(value="delete_row")
        tb.Radiobutton(missing_inner, text="删除包含缺失值的行",
                      variable=self.missing_strategy, value="delete_row").pack(anchor=tk.W)
        tb.Radiobutton(missing_inner, text="使用指定值填充",
                      variable=self.missing_strategy, value="fill_value").pack(anchor=tk.W)

        fill_frame = tb.Frame(missing_inner)
        fill_frame.pack(fill=tk.X, pady=5)
        tb.Label(fill_frame, text="填充值:").pack(side=tk.LEFT)
        self.fill_value_var = tk.StringVar(value="未知")
        tb.Entry(fill_frame, textvariable=self.fill_value_var).pack(side=tk.LEFT, padx=10)
        tb.Button(missing_inner, text="执行处理", bootstyle="primary",
                 command=self.handle_missing).pack(pady=10)

        # 标准化区域
        std_frame = tb.LabelFrame(frame, text="格式标准化")
        std_frame.pack(fill=tk.X, padx=30, pady=10)
        std_inner = tb.Frame(std_frame)
        std_inner.pack(fill=tk.X, padx=15, pady=15)

        self.std_col_var = tk.StringVar()
        self.std_type_var = tk.StringVar(value="id_card")

        tb.Label(std_inner, text="选择字段:").pack(anchor=tk.W)
        self.std_combo = tb.Combobox(std_inner, textvariable=self.std_col_var,
                   values=[], state="readonly")
        self.std_combo.pack(fill=tk.X, pady=5)

        tb.Label(std_inner, text="标准化类型:").pack(anchor=tk.W)
        tb.Combobox(std_inner, textvariable=self.std_type_var,
                   values=["id_card", "phone", "date"],
                   state="readonly").pack(fill=tk.X, pady=5)

        tb.Button(std_inner, text="执行标准化", bootstyle="primary",
                 command=self.standardize_data).pack(pady=10)

        return frame

    def update_columns(self, columns):
        """更新字段列表"""
        self.dedup_combo['values'] = columns
        self.std_combo['values'] = columns

    def remove_duplicates(self):
        """删除重复记录"""
        if self.app.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        try:
            mode = self.dedup_mode.get()
            subset = None
            if mode == "subset":
                col = self.dedup_col_var.get()
                if col:
                    subset = [col]

            self.app.current_df, removed = DataCleaner.remove_duplicates(
                self.app.current_df, subset=subset
            )

            self.app.update_preview()
            self.app.log(f"去重完成，删除 {removed} 条重复记录")
            messagebox.showinfo("成功", f"删除 {removed} 条重复记录")

        except Exception as e:
            messagebox.showerror("错误", str(e))

    def handle_missing(self):
        """处理缺失值"""
        if self.app.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        try:
            strategy = self.missing_strategy.get()
            fill_value = self.fill_value_var.get() if strategy == "fill_value" else None

            self.app.current_df, count = DataCleaner.handle_missing_values(
                self.app.current_df, strategy=strategy, fill_value=fill_value
            )

            self.app.update_preview()
            self.app.log(f"缺失值处理完成，处理 {count} 处缺失值")
            messagebox.showinfo("成功", f"处理 {count} 处缺失值")

        except Exception as e:
            messagebox.showerror("错误", str(e))

    def standardize_data(self):
        """数据标准化"""
        if self.app.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        try:
            column = self.std_col_var.get()
            std_type = self.std_type_var.get()

            if not column:
                messagebox.showwarning("警告", "请选择字段")
                return

            self.app.current_df = DataCleaner.apply_standardization(
                self.app.current_df, column, std_type
            )

            self.app.update_preview()
            self.app.log(f"字段 '{column}' 标准化完成")
            messagebox.showinfo("成功", f"字段 '{column}' 标准化完成")

        except Exception as e:
            messagebox.showerror("错误", str(e))
