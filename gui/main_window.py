"""
主窗口模块 - 公安办案数据分析与文案制作辅助工具
完整版界面设计
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import pandas as pd
import numpy as np
import sys
import os
import datetime
import threading
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, APP_VERSION, APP_WIDTH, APP_HEIGHT
from core.data_import import DataImporter
from core.data_cleaning import DataCleaner
from core.data_analysis import DataAnalyzer
from core.data_export import DataExporter
from core.database import DatabaseManager
from core.pivot_analysis import PivotAnalyzer


class MainWindow:
    """主窗口类"""

    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")

        self.style = tb.Style(theme="flatly")

        # 数据存储
        self.current_df = None
        self.original_df = None
        self.file_path = None
        self.db_manager = None
        self.log_messages = []

        # 创建界面
        self.create_menu()
        self.create_toolbar()
        self.create_main_content()
        self.create_status_bar()

        # 初始化数据库
        try:
            self.db_manager = DatabaseManager("police_data.db")
            self.log("数据库连接成功")
        except Exception as e:
            self.log(f"数据库连接失败: {str(e)}")

        self.log("系统启动完成")

    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导入Excel", command=self.import_excel)
        file_menu.add_command(label="导入CSV", command=self.import_csv)
        file_menu.add_command(label="导入TXT", command=self.import_txt)
        file_menu.add_separator()
        file_menu.add_command(label="导出Excel", command=self.export_excel)
        file_menu.add_command(label="导出CSV", command=self.export_csv)
        file_menu.add_command(label="导出到SQLite", command=self.export_to_sqlite)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tools_menu)
        tools_menu.add_command(label="数据清洗", command=lambda: self.notebook.select(1))
        tools_menu.add_command(label="数据转换", command=lambda: self.notebook.select(2))
        tools_menu.add_command(label="数据分析", command=lambda: self.notebook.select(3))
        tools_menu.add_command(label="数据可视化", command=lambda: self.notebook.select(4))
        tools_menu.add_command(label="文案生成", command=lambda: self.notebook.select(5))
        tools_menu.add_command(label="OCR识别", command=lambda: self.notebook.select(6))

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

    def create_toolbar(self):
        """创建工具栏"""
        toolbar = tb.Frame(self.root, bootstyle="light")
        toolbar.pack(fill=tk.X, padx=5, pady=5)

        # 快捷操作按钮
        tb.Button(toolbar, text="🧹 清洗", bootstyle="info",
                  command=lambda: self.notebook.select(1)).pack(side=tk.LEFT, padx=5)
        tb.Button(toolbar, text="🔄 转换", bootstyle="primary",
                  command=lambda: self.notebook.select(2)).pack(side=tk.LEFT, padx=5)
        tb.Button(toolbar, text="📊 分析", bootstyle="warning",
                  command=lambda: self.notebook.select(3)).pack(side=tk.LEFT, padx=5)
        tb.Button(toolbar, text="📈 可视化", bootstyle="danger",
                  command=lambda: self.notebook.select(4)).pack(side=tk.LEFT, padx=5)
        tb.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        tb.Button(toolbar, text="💾 导出Excel", bootstyle="success",
                  command=self.export_excel).pack(side=tk.LEFT, padx=5)

    def create_main_content(self):
        """创建主内容区 - 采用上下分割布局"""
        # 主容器
        main_container = tb.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        main_container.grid_rowconfigure(0, weight=3)  # 上部功能区域占3份
        main_container.grid_rowconfigure(1, weight=1)  # 下部预览区域占1份
        main_container.grid_columnconfigure(0, weight=1)

        # 上部：功能标签页
        self.create_function_area(main_container)

        # 下部：数据预览和日志
        self.create_preview_log_area(main_container)

    def create_function_area(self, parent):
        """创建上部功能区域"""
        function_frame = tb.Frame(parent)
        function_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 5))

        self.notebook = ttk.Notebook(function_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 创建各个功能标签页
        tabs = [
            (" 数据导入 ", self.create_import_tab),
            (" 数据清洗 ", self.create_cleaning_tab),
            (" 数据转换 ", self.create_transform_tab),
            (" 数据分析 ", self.create_analysis_tab),
            (" 数据可视化 ", self.create_visualization_tab),
            (" 文案生成 ", self.create_document_tab),
            (" OCR识别 ", self.create_ocr_tab),
        ]

        for text, create_func in tabs:
            frame = create_func()
            self.notebook.add(frame, text=text)

    def create_preview_log_area(self, parent):
        """创建下部预览和日志区域"""
        bottom_frame = tb.Frame(parent)
        bottom_frame.grid(row=1, column=0, sticky="nsew")
        bottom_frame.grid_columnconfigure(0, weight=2)  # 数据预览占2份
        bottom_frame.grid_columnconfigure(1, weight=1)  # 日志占1份
        bottom_frame.grid_rowconfigure(0, weight=1)

        # 左侧：数据预览
        preview_frame = tb.LabelFrame(bottom_frame, text="数据预览")
        preview_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # 创建表格
        columns = ("列1", "列2", "列3", "列4", "列5")
        self.preview_tree = ttk.Treeview(preview_frame, columns=columns,
                                         show="headings", height=8)
        for col in columns:
            self.preview_tree.heading(col, text=col)
            self.preview_tree.column(col, width=100)

        vsb = ttk.Scrollbar(preview_frame, orient="vertical", command=self.preview_tree.yview)
        hsb = ttk.Scrollbar(preview_frame, orient="horizontal", command=self.preview_tree.xview)
        self.preview_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.preview_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # 右侧：操作日志
        log_frame = tb.LabelFrame(bottom_frame, text="操作日志")
        log_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.log_text = tk.Text(log_frame, height=8, width=40)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        log_scrollbar = ttk.Scrollbar(self.log_text, command=self.log_text.yview)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=log_scrollbar.set)

    # ==================== 数据导入标签页 ====================
    def create_import_tab(self):
        """创建数据导入标签页"""
        frame = tb.Frame(self.notebook)

        title = tb.Label(frame, text="数据导入", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 数据源选择按钮组
        btn_frame = tb.Frame(frame)
        btn_frame.pack(pady=10)

        tb.Button(btn_frame, text="📊 Excel文件", bootstyle="primary",
                  command=self.import_excel).pack(side=tk.LEFT, padx=10)
        tb.Button(btn_frame, text="📄 CSV文件", bootstyle="info",
                  command=self.import_csv).pack(side=tk.LEFT, padx=10)
        tb.Button(btn_frame, text="📝 TXT文本", bootstyle="secondary",
                  command=self.import_txt).pack(side=tk.LEFT, padx=10)

        # 文件信息显示
        info_frame = tb.LabelFrame(frame, text="文件信息")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=20)
        self.file_info_text = tk.Text(info_frame, height=10, width=80)
        self.file_info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.file_info_text.insert("1.0", "请选择文件进行导入...")
        self.file_info_text.config(state=tk.DISABLED)

        return frame

    # ==================== 数据清洗标签页 ====================
    def create_cleaning_tab(self):
        """创建数据清洗标签页"""
        frame = tb.Frame(self.notebook)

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

        return frame

    # ==================== 数据转换标签页 ====================
    def create_transform_tab(self):
        """创建数据转换标签页"""
        frame = tb.Frame(self.notebook)

        title = tb.Label(frame, text="数据转换", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 类型转换
        type_frame = tb.LabelFrame(frame, text="数据类型转换")
        type_frame.pack(fill=tk.X, padx=30, pady=10)
        type_inner = tb.Frame(type_frame)
        type_inner.pack(fill=tk.X, padx=15, pady=15)

        tb.Label(type_inner, text="选择字段:").pack(side=tk.LEFT)
        self.trans_col_var = tk.StringVar()
        self.trans_col_combo = tb.Combobox(type_inner, textvariable=self.trans_col_var,
                   values=[], state="readonly", width=20)
        self.trans_col_combo.pack(side=tk.LEFT, padx=10)

        tb.Label(type_inner, text="目标类型:").pack(side=tk.LEFT)
        self.trans_type_var = tk.StringVar(value="字符串")
        tb.Combobox(type_inner, textvariable=self.trans_type_var,
                   values=["字符串", "整数", "浮点数", "日期"],
                   state="readonly", width=15).pack(side=tk.LEFT, padx=10)

        tb.Button(type_inner, text="转换", bootstyle="primary",
                 command=self.convert_data_type).pack(side=tk.LEFT, padx=20)

        # 数据筛选
        filter_frame = tb.LabelFrame(frame, text="数据筛选")
        filter_frame.pack(fill=tk.X, padx=30, pady=10)
        filter_inner = tb.Frame(filter_frame)
        filter_inner.pack(fill=tk.X, padx=15, pady=15)

        tb.Label(filter_inner, text="筛选条件:").pack(side=tk.LEFT)
        self.filter_col_var = tk.StringVar()
        self.filter_col_combo = tb.Combobox(filter_inner, textvariable=self.filter_col_var,
                   values=[], state="readonly", width=15)
        self.filter_col_combo.pack(side=tk.LEFT, padx=5)
        
        self.filter_op_var = tk.StringVar(value="等于")
        tb.Combobox(filter_inner, textvariable=self.filter_op_var,
                   values=["等于", "不等于", "大于", "小于", "包含"],
                   state="readonly", width=10).pack(side=tk.LEFT, padx=5)
        
        self.filter_value_var = tk.StringVar()
        tb.Entry(filter_inner, textvariable=self.filter_value_var, width=20).pack(side=tk.LEFT, padx=5)
        tb.Button(filter_inner, text="筛选", bootstyle="primary",
                 command=self.filter_data).pack(side=tk.LEFT, padx=10)
        tb.Button(filter_inner, text="重置", bootstyle="secondary",
                 command=self.reset_data).pack(side=tk.LEFT, padx=5)

        # 字段管理
        field_frame = tb.LabelFrame(frame, text="字段管理")
        field_frame.pack(fill=tk.X, padx=30, pady=10)
        field_inner = tb.Frame(field_frame)
        field_inner.pack(fill=tk.X, padx=15, pady=15)

        tb.Button(field_inner, text="📝 重命名字段", bootstyle="info",
                 command=self.rename_column).pack(side=tk.LEFT, padx=5)
        tb.Button(field_inner, text="🗑 删除字段", bootstyle="danger",
                 command=self.delete_column).pack(side=tk.LEFT, padx=5)
        tb.Button(field_inner, text="📋 字段排序", bootstyle="secondary",
                 command=self.sort_columns).pack(side=tk.LEFT, padx=5)

        return frame

    # ==================== 数据分析标签页 ====================
    def create_analysis_tab(self):
        """创建数据分析标签页"""
        frame = tb.Frame(self.notebook)

        title = tb.Label(frame, text="数据分析", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 分析类型选择
        type_frame = tb.Frame(frame)
        type_frame.pack(fill=tk.X, padx=30, pady=10)

        tb.Label(type_frame, text="分析类型:").pack(side=tk.LEFT)
        self.analysis_type = tk.StringVar(value="basic")
        tb.Combobox(type_frame, textvariable=self.analysis_type,
                   values=["基础统计", "频次统计", "分组统计", "时间趋势", "透视分析"],
                   state="readonly", width=20).pack(side=tk.LEFT, padx=10)

        # 字段选择
        field_frame = tb.Frame(frame)
        field_frame.pack(fill=tk.X, padx=30, pady=10)

        tb.Label(field_frame, text="分析字段:").pack(side=tk.LEFT)
        self.analysis_col = tk.StringVar()
        self.analysis_combo = tb.Combobox(field_frame, textvariable=self.analysis_col,
                   values=[], state="readonly", width=20)
        self.analysis_combo.pack(side=tk.LEFT, padx=10)

        tb.Button(field_frame, text="执行分析", bootstyle="primary",
                 command=self.perform_analysis).pack(side=tk.LEFT, padx=20)

        # 结果显示
        result_frame = tb.LabelFrame(frame, text="分析结果")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        self.result_text = tk.Text(result_frame, height=15, width=100)
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        return frame

    # ==================== 数据可视化标签页 ====================
    def create_visualization_tab(self):
        """创建数据可视化标签页"""
        frame = tb.Frame(self.notebook)

        title = tb.Label(frame, text="数据可视化", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 图表类型选择
        chart_frame = tb.Frame(frame)
        chart_frame.pack(fill=tk.X, padx=30, pady=10)

        tb.Label(chart_frame, text="图表类型:").pack(side=tk.LEFT)
        self.chart_type = tk.StringVar(value="bar")
        tb.Combobox(chart_frame, textvariable=self.chart_type,
                   values=["柱状图", "折线图", "饼图"],
                   state="readonly", width=15).pack(side=tk.LEFT, padx=10)

        # 字段选择
        tb.Label(chart_frame, text="X轴/分类:").pack(side=tk.LEFT, padx=(20, 0))
        self.chart_x_var = tk.StringVar()
        self.chart_x_combo = tb.Combobox(chart_frame, textvariable=self.chart_x_var,
                   values=[], state="readonly", width=15)
        self.chart_x_combo.pack(side=tk.LEFT, padx=10)

        tb.Label(chart_frame, text="Y轴/数值:").pack(side=tk.LEFT)
        self.chart_y_var = tk.StringVar()
        self.chart_y_combo = tb.Combobox(chart_frame, textvariable=self.chart_y_var,
                   values=[], state="readonly", width=15)
        self.chart_y_combo.pack(side=tk.LEFT, padx=10)

        tb.Button(chart_frame, text="生成图表", bootstyle="primary",
                 command=self.generate_chart).pack(side=tk.LEFT, padx=20)
        tb.Button(chart_frame, text="导出图片", bootstyle="success",
                 command=self.export_chart).pack(side=tk.LEFT, padx=5)

        # 图表显示区域
        self.chart_display = tb.LabelFrame(frame, text="图表预览")
        self.chart_display.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        self.chart_label = tb.Label(self.chart_display, text="图表将在此显示", bootstyle="secondary")
        self.chart_label.pack(pady=50)
        
        # 存储当前图表
        self.current_chart = None

        return frame

    # ==================== 文案生成标签页 ====================
    def create_document_tab(self):
        """创建文案生成标签页"""
        frame = tb.Frame(self.notebook)

        title = tb.Label(frame, text="文案生成", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 模板选择
        template_frame = tb.Frame(frame)
        template_frame.pack(fill=tk.X, padx=30, pady=10)

        tb.Label(template_frame, text="选择模板:").pack(side=tk.LEFT)
        self.template_var = tk.StringVar(value="case_report")
        tb.Combobox(template_frame, textvariable=self.template_var,
                   values=["案件统计报告", "治安分析简报", "数据汇总报告"],
                   state="readonly", width=20).pack(side=tk.LEFT, padx=10)

        tb.Button(template_frame, text="生成文案", bootstyle="primary",
                 command=self.generate_document).pack(side=tk.LEFT, padx=20)

        # 文案预览
        doc_frame = tb.LabelFrame(frame, text="文案预览")
        doc_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        self.doc_text = tk.Text(doc_frame, height=15, width=100)
        self.doc_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 导出按钮
        btn_frame = tb.Frame(frame)
        btn_frame.pack(pady=10)
        tb.Button(btn_frame, text="导出为TXT", bootstyle="info",
                 command=self.export_txt).pack(side=tk.LEFT, padx=5)
        tb.Button(btn_frame, text="导出为Word", bootstyle="success",
                 command=self.export_word).pack(side=tk.LEFT, padx=5)

        return frame

    # ==================== OCR识别标签页 ====================
    def create_ocr_tab(self):
        """创建OCR识别标签页"""
        frame = tb.Frame(self.notebook)

        title = tb.Label(frame, text="OCR图片识别", font=("微软雅黑", 16, "bold"))
        title.pack(pady=20)

        # 图片选择
        file_frame = tb.Frame(frame)
        file_frame.pack(fill=tk.X, padx=30, pady=10)

        tb.Button(file_frame, text="选择图片", bootstyle="primary",
                 command=self.select_image).pack(side=tk.LEFT, padx=5)
        tb.Label(file_frame, text="支持格式: JPG, PNG, BMP, GIF").pack(side=tk.LEFT, padx=10)

        # 图片信息显示
        info_frame = tb.LabelFrame(frame, text="图片信息")
        info_frame.pack(fill=tk.X, padx=30, pady=10)
        self.ocr_info_text = tk.Text(info_frame, height=5, width=80)
        self.ocr_info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 操作按钮（放在结果框上方）
        btn_frame = tb.Frame(frame)
        btn_frame.pack(pady=10)
        self.ocr_start_btn = tb.Button(btn_frame, text="开始识别", bootstyle="primary",
                 command=self.perform_ocr)
        self.ocr_start_btn.pack(side=tk.LEFT, padx=5)
        tb.Button(btn_frame, text="导出文本", bootstyle="success",
                 command=self.export_ocr_result).pack(side=tk.LEFT, padx=5)

        # OCR结果
        result_frame = tb.LabelFrame(frame, text="识别结果")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        self.ocr_result_text = tk.Text(result_frame, height=15, width=80)
        self.ocr_result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        return frame

    # ==================== 状态栏 ====================
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = tb.Frame(self.root, bootstyle="light")
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = tb.Label(self.status_bar, text="就绪")
        self.status_label.pack(side=tk.LEFT, padx=10)

        self.data_info_label = tb.Label(self.status_bar, text="数据: 无")
        self.data_info_label.pack(side=tk.RIGHT, padx=10)

    # ==================== 功能方法 ====================
    def import_excel(self):
        """导入Excel文件"""
        file_path = filedialog.askopenfilename(
            title="选择Excel文件",
            filetypes=[("Excel文件", "*.xlsx *.xls")]
        )
        if not file_path:
            return

        try:
            self.current_df = DataImporter.import_excel(file_path)
            self.original_df = self.current_df.copy()
            self.file_path = file_path
            self.load_data()
            self.log(f"成功导入Excel文件: {file_path}")
            messagebox.showinfo("成功", f"成功导入 {len(self.current_df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", str(e))
            self.log(f"导入失败: {str(e)}")

    def import_csv(self):
        """导入CSV文件"""
        file_path = filedialog.askopenfilename(
            title="选择CSV文件",
            filetypes=[("CSV文件", "*.csv")]
        )
        if not file_path:
            return

        try:
            self.current_df = DataImporter.import_csv(file_path)
            self.original_df = self.current_df.copy()
            self.file_path = file_path
            self.load_data()
            self.log(f"成功导入CSV文件: {file_path}")
            messagebox.showinfo("成功", f"成功导入 {len(self.current_df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", str(e))
            self.log(f"导入失败: {str(e)}")

    def import_txt(self):
        """导入TXT文件"""
        file_path = filedialog.askopenfilename(
            title="选择TXT文件",
            filetypes=[("文本文件", "*.txt")]
        )
        if not file_path:
            return

        try:
            self.current_df = DataImporter.import_txt(file_path)
            self.original_df = self.current_df.copy()
            self.file_path = file_path
            self.load_data()
            self.log(f"成功导入TXT文件: {file_path}")
            messagebox.showinfo("成功", f"成功导入 {len(self.current_df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", str(e))
            self.log(f"导入失败: {str(e)}")

    def load_data(self):
        """加载数据后更新UI"""
        if self.current_df is None:
            return

        # 更新文件信息
        file_info = DataImporter.get_file_info(self.file_path)
        info_text = f"文件信息:\n"
        for key, value in file_info.items():
            info_text += f"  {key}: {value}\n"
        info_text += f"\n数据概览:\n"
        info_text += f"  记录数: {len(self.current_df)}\n"
        info_text += f"  字段数: {len(self.current_df.columns)}\n"
        info_text += f"  字段列表: {', '.join(self.current_df.columns.tolist())}"

        self.file_info_text.config(state=tk.NORMAL)
        self.file_info_text.delete("1.0", tk.END)
        self.file_info_text.insert("1.0", info_text)
        self.file_info_text.config(state=tk.DISABLED)

        # 更新所有下拉框
        self.update_comboboxes()

        # 更新预览
        self.update_preview()

        # 更新状态栏
        self.data_info_label.config(text=f"数据: {len(self.current_df)} 行 × {len(self.current_df.columns)} 列")

    def update_preview(self):
        """更新数据预览"""
        if self.current_df is None:
            return

        for item in self.preview_tree.get_children():
            self.preview_tree.delete(item)

        columns = self.current_df.columns.tolist()
        self.preview_tree["columns"] = columns
        for col in columns:
            self.preview_tree.heading(col, text=col)
            self.preview_tree.column(col, width=100)

        for idx, row in self.current_df.head(50).iterrows():
            values = [str(v) if pd.notna(v) else "" for v in row.values]
            self.preview_tree.insert("", tk.END, values=values)

    def remove_duplicates(self):
        """删除重复记录"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        try:
            mode = self.dedup_mode.get()
            subset = None
            if mode == "subset":
                col = self.dedup_col_var.get()
                if col:
                    subset = [col]

            self.current_df, removed = DataCleaner.remove_duplicates(
                self.current_df, subset=subset
            )

            self.update_preview()
            self.data_info_label.config(text=f"数据: {len(self.current_df)} 行 × {len(self.current_df.columns)} 列")
            self.log(f"去重完成，删除 {removed} 条重复记录")
            messagebox.showinfo("成功", f"删除 {removed} 条重复记录")

        except Exception as e:
            messagebox.showerror("错误", str(e))

    def handle_missing(self):
        """处理缺失值"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        try:
            strategy = self.missing_strategy.get()
            fill_value = self.fill_value_var.get() if strategy == "fill_value" else None

            self.current_df, count = DataCleaner.handle_missing_values(
                self.current_df, strategy=strategy, fill_value=fill_value
            )

            self.update_preview()
            self.log(f"缺失值处理完成，处理 {count} 处缺失值")
            messagebox.showinfo("成功", f"处理 {count} 处缺失值")

        except Exception as e:
            messagebox.showerror("错误", str(e))

    def perform_analysis(self):
        """执行数据分析"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        try:
            analysis_type = self.analysis_type.get()
            column = self.analysis_col.get()

            result_text = ""

            if analysis_type == "基础统计":
                result = DataAnalyzer.basic_statistics(self.current_df)
                result_text = "基础统计分析结果:\n\n"
                result_text += result.to_string()
            elif analysis_type == "频次统计":
                if not column:
                    messagebox.showwarning("警告", "请选择分析字段")
                    return
                result = DataAnalyzer.value_counts(self.current_df, column, top_n=20)
                result_text = f"字段 '{column}' 频次统计:\n\n"
                result_text += result.to_string(index=False)
            elif analysis_type == "分组统计":
                if not column:
                    messagebox.showwarning("警告", "请选择分析字段")
                    return
                result = DataAnalyzer.group_analysis(self.current_df, column)
                result_text = f"按 '{column}' 分组统计:\n\n"
                result_text += result.to_string(index=False)
            elif analysis_type == "时间趋势":
                # 时间趋势分析 - 需要日期字段
                date_columns = [col for col in self.current_df.columns if '时间' in col or '日期' in col]
                if not date_columns:
                    messagebox.showwarning("警告", "数据中没有日期/时间字段")
                    return
                date_col = date_columns[0]  # 使用第一个日期字段
                result = DataAnalyzer.time_trend_analysis(self.current_df, date_col, freq='M')
                result_text = f"时间趋势分析 ({date_col}):\n\n"
                result_text += result.to_string(index=False)
            elif analysis_type == "透视分析":
                if not column:
                    messagebox.showwarning("警告", "请选择分析字段（作为行）")
                    return
                # 透视分析 - 需要选择列字段
                # 使用案件状态作为默认列
                col_column = "案件状态" if "案件状态" in self.current_df.columns else None
                if col_column:
                    result = PivotAnalyzer.create_pivot(self.current_df, 
                                                       values='涉案金额' if '涉案金额' in self.current_df.columns else None,
                                                       index=column, 
                                                       columns=col_column)
                    result_text = f"透视分析 ({column} vs {col_column}):\n\n"
                    result_text += result.to_string()
                else:
                    messagebox.showwarning("警告", "缺少透视分析所需的列字段")
                    return

            self.result_text.delete("1.0", tk.END)
            self.result_text.insert("1.0", result_text)
            self.log(f"数据分析完成: {analysis_type}")

        except Exception as e:
            messagebox.showerror("错误", str(e))

    def export_excel(self):
        """导出Excel文件"""
        if self.current_df is None:
            messagebox.showwarning("警告", "没有可导出的数据")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存Excel文件",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")]
        )

        if not file_path:
            return

        try:
            DataExporter.export_excel(self.current_df, file_path, title="数据导出")
            self.log(f"成功导出Excel文件: {file_path}")
            messagebox.showinfo("成功", "导出完成")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def export_csv(self):
        """导出CSV文件"""
        if self.current_df is None:
            messagebox.showwarning("警告", "没有可导出的数据")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存CSV文件",
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv")]
        )

        if not file_path:
            return

        try:
            DataExporter.export_csv(self.current_df, file_path)
            self.log(f"成功导出CSV文件: {file_path}")
            messagebox.showinfo("成功", "导出完成")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def export_to_sqlite(self):
        """导出到SQLite数据库"""
        if self.current_df is None:
            messagebox.showwarning("警告", "没有可导出的数据")
            return

        if self.db_manager is None:
            messagebox.showerror("错误", "数据库未连接")
            return

        try:
            table_name = "imported_data"
            self.db_manager.df_to_sql(self.current_df, table_name, "replace")
            self.log(f"成功导出到SQLite表: {table_name}")
            messagebox.showinfo("成功", f"数据已导出到SQLite表 '{table_name}'")
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_about(self):
        """显示关于对话框"""
        messagebox.showinfo("关于",
            f"{APP_NAME}\n\n"
            f"版本: {APP_VERSION}\n\n"
            f"用于公安办案数据分析和文案制作的辅助工具"
        )

    def log(self, message):
        """记录日志"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_messages.append(log_entry)
        print(log_entry, end="")

        if hasattr(self, 'log_text'):
            self.log_text.insert(tk.END, log_entry)
            self.log_text.see(tk.END)

    # ==================== 数据转换功能 ====================
    def convert_data_type(self):
        """转换数据类型"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        column = self.trans_col_var.get()
        target_type = self.trans_type_var.get()

        if not column:
            messagebox.showwarning("警告", "请选择要转换的字段")
            return

        try:
            if target_type == "字符串":
                self.current_df[column] = self.current_df[column].astype(str)
            elif target_type == "整数":
                self.current_df[column] = pd.to_numeric(self.current_df[column], errors='coerce').astype('Int64')
            elif target_type == "浮点数":
                self.current_df[column] = pd.to_numeric(self.current_df[column], errors='coerce').astype(float)
            elif target_type == "日期":
                self.current_df[column] = pd.to_datetime(self.current_df[column], errors='coerce')

            self.update_preview()
            self.log(f"数据类型转换完成: {column} -> {target_type}")
            messagebox.showinfo("成功", f"字段 '{column}' 已转换为 {target_type}")
        except Exception as e:
            messagebox.showerror("错误", f"类型转换失败: {str(e)}")

    def filter_data(self):
        """筛选数据"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        column = self.filter_col_var.get()
        operator = self.filter_op_var.get()
        value = self.filter_value_var.get()

        if not column:
            messagebox.showwarning("警告", "请选择筛选字段")
            return

        try:
            if operator == "等于":
                self.current_df = self.current_df[self.current_df[column] == value]
            elif operator == "不等于":
                self.current_df = self.current_df[self.current_df[column] != value]
            elif operator == "大于":
                self.current_df = self.current_df[pd.to_numeric(self.current_df[column], errors='coerce') > float(value)]
            elif operator == "小于":
                self.current_df = self.current_df[pd.to_numeric(self.current_df[column], errors='coerce') < float(value)]
            elif operator == "包含":
                self.current_df = self.current_df[self.current_df[column].astype(str).str.contains(value, na=False)]

            self.update_preview()
            self.update_comboboxes()
            self.log(f"数据筛选完成，剩余 {len(self.current_df)} 条记录")
            messagebox.showinfo("成功", f"筛选完成，剩余 {len(self.current_df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", f"筛选失败: {str(e)}")

    def reset_data(self):
        """重置数据到原始状态"""
        if self.current_df is None:
            messagebox.showwarning("警告", "没有数据可重置")
            return

        if self.original_df is None:
            messagebox.showwarning("警告", "无法重置，原始数据不存在")
            return

        try:
            # 恢复原始数据
            self.current_df = self.original_df.copy()
            self.update_preview()
            self.update_comboboxes()
            self.log(f"数据已重置，恢复 {len(self.current_df)} 条记录")
            messagebox.showinfo("成功", f"数据已重置，恢复 {len(self.current_df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", f"重置失败: {str(e)}")

    def rename_column(self):
        """重命名字段"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("重命名字段")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="选择字段:").pack(pady=5)
        old_name_var = tk.StringVar()
        old_name_combo = ttk.Combobox(dialog, textvariable=old_name_var, 
                                       values=self.current_df.columns.tolist(), state="readonly")
        old_name_combo.pack(pady=5)

        tk.Label(dialog, text="新名称:").pack(pady=5)
        new_name_var = tk.StringVar()
        tk.Entry(dialog, textvariable=new_name_var).pack(pady=5)

        def do_rename():
            old_name = old_name_var.get()
            new_name = new_name_var.get()
            if not old_name or not new_name:
                messagebox.showwarning("警告", "请选择字段并输入新名称")
                return
            try:
                self.current_df = self.current_df.rename(columns={old_name: new_name})
                self.update_preview()
                self.update_comboboxes()
                self.log(f"字段重命名: {old_name} -> {new_name}")
                messagebox.showinfo("成功", f"字段已重命名为 '{new_name}'")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", str(e))

        tk.Button(dialog, text="确定", command=do_rename).pack(pady=10)

    def delete_column(self):
        """删除字段"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("删除字段")
        dialog.geometry("300x120")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="选择要删除的字段:").pack(pady=5)
        col_var = tk.StringVar()
        col_combo = ttk.Combobox(dialog, textvariable=col_var, 
                                  values=self.current_df.columns.tolist(), state="readonly")
        col_combo.pack(pady=5)

        def do_delete():
            col = col_var.get()
            if not col:
                messagebox.showwarning("警告", "请选择要删除的字段")
                return
            if messagebox.askyesno("确认", f"确定要删除字段 '{col}' 吗？"):
                try:
                    self.current_df = self.current_df.drop(columns=[col])
                    self.update_preview()
                    self.update_comboboxes()
                    self.log(f"删除字段: {col}")
                    messagebox.showinfo("成功", f"字段 '{col}' 已删除")
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("错误", str(e))

        tk.Button(dialog, text="删除", command=do_delete).pack(pady=10)

    def sort_columns(self):
        """字段排序"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("字段排序")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="拖动调整字段顺序（待实现）").pack(pady=10)
        
        # 简单实现：使用Listbox显示字段
        listbox = tk.Listbox(dialog, selectmode=tk.SINGLE)
        for col in self.current_df.columns:
            listbox.insert(tk.END, col)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        def move_up():
            idx = listbox.curselection()
            if idx and idx[0] > 0:
                text = listbox.get(idx)
                listbox.delete(idx)
                listbox.insert(idx[0]-1, text)
                listbox.select_set(idx[0]-1)

        def move_down():
            idx = listbox.curselection()
            if idx and idx[0] < listbox.size() - 1:
                text = listbox.get(idx)
                listbox.delete(idx)
                listbox.insert(idx[0]+1, text)
                listbox.select_set(idx[0]+1)

        def apply_sort():
            new_order = [listbox.get(i) for i in range(listbox.size())]
            try:
                self.current_df = self.current_df[new_order]
                self.update_preview()
                self.log("字段顺序已调整")
                messagebox.showinfo("成功", "字段顺序已调整")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", str(e))

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="上移", command=move_up).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="下移", command=move_down).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="应用", command=apply_sort).pack(side=tk.LEFT, padx=5)

    def update_comboboxes(self):
        """更新所有下拉框的选项"""
        if self.current_df is None:
            return
        columns = self.current_df.columns.tolist()
        self.dedup_combo['values'] = columns
        self.trans_col_combo['values'] = columns
        self.analysis_combo['values'] = columns
        self.filter_col_combo['values'] = columns
        self.chart_x_combo['values'] = columns
        # Y轴只显示数值列
        numeric_cols = self.current_df.select_dtypes(include=[np.number]).columns.tolist()
        self.chart_y_combo['values'] = numeric_cols

    # ==================== 数据可视化功能 ====================
    def generate_chart(self):
        """生成图表"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        chart_type = self.chart_type.get()
        x_col = self.chart_x_var.get()
        y_col = self.chart_y_var.get()

        if not x_col:
            messagebox.showwarning("警告", "请选择X轴/分类字段")
            return

        try:
            # 导入matplotlib
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure

            # 创建图表
            fig = Figure(figsize=(10, 6), dpi=100)
            ax = fig.add_subplot(111)

            # 准备数据
            if chart_type == "柱状图":
                if y_col:
                    # 按X轴分组聚合Y轴
                    data = self.current_df.groupby(x_col)[y_col].sum().sort_values(ascending=False).head(20)
                    data.plot(kind='bar', ax=ax)
                    ax.set_ylabel(y_col)
                else:
                    # 计数
                    data = self.current_df[x_col].value_counts().head(20)
                    data.plot(kind='bar', ax=ax)
                    ax.set_ylabel('数量')
                ax.set_xlabel(x_col)
                ax.set_title(f'{x_col} 柱状图')
                plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
                # 为底部标签留出更多空间
                fig.subplots_adjust(bottom=0.25)

            elif chart_type == "折线图":
                if y_col:
                    data = self.current_df.groupby(x_col)[y_col].sum().sort_index()
                    data.plot(kind='line', ax=ax, marker='o')
                    ax.set_ylabel(y_col)
                else:
                    data = self.current_df[x_col].value_counts().sort_index()
                    data.plot(kind='line', ax=ax, marker='o')
                    ax.set_ylabel('数量')
                ax.set_xlabel(x_col)
                ax.set_title(f'{x_col} 折线图')
                fig.subplots_adjust(bottom=0.15)

            elif chart_type == "饼图":
                if y_col:
                    data = self.current_df.groupby(x_col)[y_col].sum().sort_values(ascending=False).head(10)
                else:
                    data = self.current_df[x_col].value_counts().head(10)
                data.plot(kind='pie', ax=ax, autopct='%1.1f%%')
                ax.set_ylabel('')
                ax.set_title(f'{x_col} 分布')
                fig.subplots_adjust(bottom=0.1)

            # 清除旧的图表显示
            for widget in self.chart_display.winfo_children():
                widget.destroy()

            # 显示新图表
            canvas = FigureCanvasTkAgg(fig, master=self.chart_display)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

            # 保存当前图表
            self.current_chart = fig

            self.log(f"生成{chart_type}: {x_col}")

        except Exception as e:
            messagebox.showerror("错误", f"生成图表失败: {str(e)}")

    def export_chart(self):
        """导出图表"""
        if self.current_chart is None:
            messagebox.showwarning("警告", "请先生成图表")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存图表",
            defaultextension=".png",
            filetypes=[("PNG图片", "*.png"), ("JPEG图片", "*.jpg"), ("PDF文件", "*.pdf")]
        )

        if not file_path:
            return

        try:
            self.current_chart.savefig(file_path, dpi=300, bbox_inches='tight')
            self.log(f"图表已导出: {file_path}")
            messagebox.showinfo("成功", "图表导出完成")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")

    # ==================== 文案生成功能 ====================
    def generate_document(self):
        """生成文案"""
        if self.current_df is None:
            messagebox.showwarning("警告", "请先导入数据")
            return

        template = self.template_var.get()

        try:
            # 生成文案内容
            if template == "案件统计报告":
                content = self._generate_case_report()
            elif template == "治安分析简报":
                content = self._generate_security_report()
            elif template == "数据汇总报告":
                content = self._generate_summary_report()
            else:
                content = self._generate_case_report()

            # 显示文案
            self.doc_text.delete("1.0", tk.END)
            self.doc_text.insert("1.0", content)

            self.log(f"生成文案: {template}")
            messagebox.showinfo("成功", f"{template}已生成")

        except Exception as e:
            messagebox.showerror("错误", f"生成文案失败: {str(e)}")

    def _generate_case_report(self):
        """生成案件统计报告"""
        df = self.current_df
        total_cases = len(df)

        # 案件类型统计
        case_types = df['案件类型'].value_counts() if '案件类型' in df.columns else pd.Series()
        # 案件状态统计
        case_status = df['案件状态'].value_counts() if '案件状态' in df.columns else pd.Series()
        # 地区统计
        districts = df['案发地区'].value_counts().head(5) if '案发地区' in df.columns else pd.Series()

        content = f"""案件统计报告
{'='*50}

一、总体情况
共统计案件 {total_cases} 起。

二、案件类型分布
"""
        for case_type, count in case_types.head(10).items():
            content += f"  {case_type}: {count} 起 ({count/total_cases*100:.1f}%)\n"

        content += "\n三、案件状态分布\n"
        for status, count in case_status.items():
            content += f"  {status}: {count} 起 ({count/total_cases*100:.1f}%)\n"

        content += "\n四、案发地区分布（前5）\n"
        for district, count in districts.items():
            content += f"  {district}: {count} 起\n"

        content += f"\n五、数据说明\n"
        content += f"  统计时间: {datetime.datetime.now().strftime('%Y年%m月%d日')}\n"
        content += f"  数据来源: 公安办案数据系统\n"

        return content

    def _generate_security_report(self):
        """生成治安分析简报"""
        df = self.current_df
        total_cases = len(df)

        content = f"""治安分析简报
{'='*50}

一、总体情况
本期共接报案件 {total_cases} 起。

二、主要案件类型
"""
        if '案件类型' in df.columns:
            case_types = df['案件类型'].value_counts().head(5)
            for i, (case_type, count) in enumerate(case_types.items(), 1):
                content += f"  {i}. {case_type}: {count} 起\n"

        content += "\n三、案件处理情况\n"
        if '案件状态' in df.columns:
            solved = df[df['案件状态'] == '已破案'].shape[0] if '已破案' in df['案件状态'].values else 0
            content += f"  已破案: {solved} 起\n"
            content += f"  破案率: {solved/total_cases*100:.1f}%\n"

        content += "\n四、工作建议\n"
        content += "  1. 加强重点区域巡逻防控\n"
        content += "  2. 提高案件侦办效率\n"
        content += "  3. 加强警民协作\n"

        content += f"\n{'='*50}\n"
        content += f"报告时间: {datetime.datetime.now().strftime('%Y年%m月%d日')}\n"

        return content

    def _generate_summary_report(self):
        """生成数据汇总报告"""
        df = self.current_df

        content = f"""数据汇总报告
{'='*50}

一、数据概况
  记录总数: {len(df)} 条
  字段数量: {len(df.columns)} 个

二、字段列表
"""
        for i, col in enumerate(df.columns, 1):
            content += f"  {i}. {col}\n"

        content += "\n三、数据统计\n"
        # 数值字段统计
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            content += "  数值字段统计:\n"
            for col in numeric_cols[:5]:  # 只显示前5个数值字段
                content += f"    {col}: 均值={df[col].mean():.2f}, 最大值={df[col].max()}, 最小值={df[col].min()}\n"

        content += f"\n四、数据质量\n"
        null_count = df.isnull().sum().sum()
        content += f"  缺失值数量: {null_count}\n"
        content += f"  数据完整率: {(1-null_count/df.size)*100:.2f}%\n"

        content += f"\n{'='*50}\n"
        content += f"生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

        return content

    def export_txt(self):
        """导出为TXT文件"""
        content = self.doc_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有可导出的内容")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存为TXT",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt")]
        )

        if not file_path:
            return

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.log(f"文案已导出为TXT: {file_path}")
            messagebox.showinfo("成功", "导出完成")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")

    def export_word(self):
        """导出为Word文件"""
        content = self.doc_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有可导出的内容")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存为Word",
            defaultextension=".docx",
            filetypes=[("Word文档", "*.docx")]
        )

        if not file_path:
            return

        try:
            # 尝试使用python-docx库
            try:
                from docx import Document
                from docx.shared import Pt
                from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
                
                doc = Document()
                
                # 设置默认中文字体
                style = doc.styles['Normal']
                style.font.name = '宋体'
                style.font.size = Pt(12)
                
                # 添加标题
                title = content.split('\n')[0] if content else "报告"
                heading = doc.add_heading(title, 0)
                heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
                
                # 添加内容
                for line in content.split('\n')[1:]:
                    if line.strip():
                        if line.startswith('='):
                            continue
                        p = doc.add_paragraph(line)
                        # 设置段落字体
                        for run in p.runs:
                            run.font.name = '宋体'
                            run._element.rPr.rFonts.set(docx.oxml.ns.qn('w:eastAsia'), '宋体')
                
                doc.save(file_path)
            except ImportError:
                # 如果没有python-docx，保存为HTML格式
                html_content = f"""<html>
<head><meta charset="utf-8"><title>报告</title></head>
<body>
<pre>{content}</pre>
</body>
</html>"""
                with open(file_path.replace('.docx', '.html'), 'w', encoding='utf-8') as f:
                    f.write(html_content)
                messagebox.showinfo("提示", "已保存为HTML格式（请安装python-docx库以支持Word格式）")
                return

            self.log(f"文案已导出为Word: {file_path}")
            messagebox.showinfo("成功", "导出完成")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")

    # ==================== OCR功能 ====================
    def select_image(self):
        """选择图片文件"""
        file_path = filedialog.askopenfilename(
            title="选择图片",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        
        if not file_path:
            return
        
        try:
            # 显示图片信息
            file_size = os.path.getsize(file_path) / 1024  # KB
            file_name = os.path.basename(file_path)
            
            info_text = f"文件名: {file_name}\n"
            info_text += f"文件大小: {file_size:.2f} KB\n"
            info_text += f"文件路径: {file_path}\n"
            
            self.ocr_info_text.delete("1.0", tk.END)
            self.ocr_info_text.insert("1.0", info_text)
            
            # 保存图片路径
            self.ocr_image_path = file_path
            self.log(f"选择图片: {file_name}")
            
        except Exception as e:
            messagebox.showerror("错误", f"选择图片失败: {str(e)}")

    def perform_ocr(self):
        """执行OCR识别 - 使用后台线程避免UI卡死"""
        if not hasattr(self, 'ocr_image_path') or not self.ocr_image_path:
            messagebox.showwarning("警告", "请先选择图片")
            return
        
        # 检查是否安装了OCR库 - 优先使用easyocr（中文识别效果更好）
        ocr_lib = None
        try:
            import easyocr
            ocr_lib = 'easyocr'
        except ImportError:
            try:
                from PIL import Image
                import pytesseract
                ocr_lib = 'pytesseract'
            except ImportError:
                ocr_lib = None
        
        # 如果没有OCR库，使用模拟识别
        if ocr_lib is None:
            messagebox.showwarning("提示", 
                "未安装OCR库，将使用模拟识别功能。\n\n"
                "如需真实识别，请安装以下库之一:\n"
                "- pytesseract: pip install pytesseract pillow\n"
                "  (推荐，无需下载模型，但需要安装Tesseract-OCR引擎)\n"
                "- easyocr: pip install easyocr\n"
                "  (首次使用需下载100MB+模型，较慢)")
            
            # 模拟识别结果
            demo_text = self._generate_demo_ocr_result()
            self.ocr_result_text.delete("1.0", tk.END)
            self.ocr_result_text.insert("1.0", demo_text)
            self.log("OCR模拟识别完成")
            return
        
        # 禁用按钮，显示进度
        self.ocr_start_btn.config(state=tk.DISABLED, text="识别中...")
        self.ocr_result_text.delete("1.0", tk.END)
        self.ocr_result_text.insert("1.0", "正在识别中，请稍候...")
        
        self.log(f"启动OCR识别线程 ({ocr_lib})...")
        
        # 在后台线程中执行OCR
        ocr_thread = threading.Thread(
            target=self._ocr_worker,
            args=(ocr_lib, self.ocr_image_path),
            daemon=True
        )
        ocr_thread.start()
    
    def _ocr_worker(self, ocr_lib, image_path):
        """OCR后台工作线程"""
        try:
            if ocr_lib == 'easyocr':
                result = self._perform_easyocr(image_path)
            elif ocr_lib == 'pytesseract':
                result = self._perform_pytesseract(image_path)
            else:
                result = None
            
            # 回到主线程更新UI
            self.root.after(0, lambda: self._ocr_completed(result, ocr_lib))
            
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self._ocr_failed(error_msg))
    
    def _perform_easyocr(self, image_path):
        """使用EasyOCR进行识别 - 使用国内镜像加速下载"""
        import easyocr
        import urllib.request
        from PIL import Image
        import numpy as np
        
        # 设置模型下载的国内镜像源
        original_urlopen = urllib.request.urlopen
        
        def urlopen_with_mirror(url, *args, **kwargs):
            """替换GitHub下载链接为国内镜像"""
            url_str = str(url)
            if 'github.com' in url_str and 'releases/download' in url_str:
                mirror_url = f"https://ghproxy.com/{url_str}"
                self.log(f"使用镜像下载: {mirror_url[:60]}...")
                try:
                    return original_urlopen(mirror_url, *args, **kwargs)
                except Exception as e:
                    self.log(f"镜像下载失败，尝试原地址: {str(e)[:50]}")
            return original_urlopen(url, *args, **kwargs)
        
        urllib.request.urlopen = urlopen_with_mirror
        
        try:
            self.log("EasyOCR: 正在加载模型...")
            reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)
            self.log("EasyOCR: 模型加载完成，开始识别...")
            
            # 使用PIL打开图片（避免中文路径编码问题），然后转换为numpy数组
            self.log(f"正在读取图片: {image_path}")
            pil_image = Image.open(image_path)
            # 转换为RGB模式（如果是RGBA或其他模式）
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            # 转换为numpy数组供EasyOCR使用
            img_array = np.array(pil_image)
            
            result = reader.readtext(img_array, detail=1)
            
            # 按位置排序（从上到下，从左到右）
            sorted_result = sorted(result, key=lambda x: (x[0][0][1], x[0][0][0]))
            
            # 收集所有文本行
            lines = []
            for item in sorted_result:
                text = item[1]
                confidence = item[2]
                # 跳过置信度太低的文本
                if confidence < 0.3:
                    continue
                lines.append(text)
            
            # 简单合并所有文本，用空格连接（适合连续段落）
            full_text = ' '.join(lines)
            
            # 简单的后处理：修正常见的OCR错误
            full_text = full_text.replace(' ', '')  # 移除空格（中文不需要）
            
            return full_text
        finally:
            urllib.request.urlopen = original_urlopen
    
    def _perform_pytesseract(self, image_path):
        """使用Pytesseract进行识别 - 优化中文识别"""
        from PIL import Image, ImageEnhance, ImageFilter
        import pytesseract
        
        # 打开图片并进行预处理以提高识别率
        image = Image.open(image_path)
        
        # 转换为RGB模式（如果是RGBA或其他模式）
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # 图片预处理：增大对比度、锐化
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)  # 增加对比度
        
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.5)  # 锐化
        
        # 尝试多种语言配置和参数
        configs = [
            # 配置1: 自动页面分割+OSD
            ('chi_sim+eng', '--psm 3 -c preserve_interword_spaces=1'),
            # 配置2: 假设是统一的文本块
            ('chi_sim+eng', '--psm 6 -c preserve_interword_spaces=1'),
            # 配置3: 假设是稀疏文本
            ('chi_sim+eng', '--psm 11 -c preserve_interword_spaces=1'),
            # 配置4: 仅中文
            ('chi_sim', '--psm 6 -c preserve_interword_spaces=1'),
        ]
        
        best_text = ""
        best_config = None
        
        for lang_code, config in configs:
            try:
                self.log(f"尝试识别配置: {lang_code} / {config[:20]}...")
                text = pytesseract.image_to_string(
                    image, 
                    lang=lang_code,
                    config=config
                )
                # 选择识别结果最长的（通常意味着识别出了更多内容）
                if len(text.strip()) > len(best_text.strip()):
                    best_text = text
                    best_config = f"{lang_code} / {config}"
            except Exception as e:
                self.log(f"配置失败: {str(e)[:50]}")
                continue
        
        if best_config:
            self.log(f"最佳识别配置: {best_config}")
        
        # 如果所有配置都失败，使用默认配置
        if not best_text.strip():
            best_text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            self.log("使用默认配置识别")
        
        return best_text
    
    def _ocr_completed(self, recognized_text, ocr_lib):
        """OCR完成后的回调（主线程）"""
        # 恢复按钮
        self.ocr_start_btn.config(state=tk.NORMAL, text="开始识别")
        
        if recognized_text:
            # 后处理
            recognized_text = self._post_process_ocr_text(recognized_text)
            
            # 显示结果
            self.ocr_result_text.delete("1.0", tk.END)
            self.ocr_result_text.insert("1.0", recognized_text)
            
            self.log(f"OCR识别完成 ({ocr_lib})")
            messagebox.showinfo("成功", f"OCR识别完成 (使用 {ocr_lib})")
        else:
            self.ocr_result_text.delete("1.0", tk.END)
            self.ocr_result_text.insert("1.0", "识别失败，未获取到文本")
            self.log("OCR识别失败: 未获取到文本")
    
    def _ocr_failed(self, error_msg):
        """OCR失败后的回调（主线程）"""
        # 恢复按钮
        self.ocr_start_btn.config(state=tk.NORMAL, text="开始识别")
        
        self.ocr_result_text.delete("1.0", tk.END)
        self.ocr_result_text.insert("1.0", f"识别失败: {error_msg}")
        self.log(f"OCR识别失败: {error_msg}")
        
        # 提供更详细的错误提示
        if "chi_sim" in error_msg.lower():
            messagebox.showerror("错误", 
                "缺少中文语言包！\n\n"
                "解决方案:\n"
                "1. 安装Tesseract-OCR时选择中文语言包\n"
                "2. 或下载语言包放到 tessdata 目录:\n"
                "   https://github.com/tesseract-ocr/tessdata\n"
                "3. 推荐安装 easyocr: pip install easyocr")
        else:
            messagebox.showerror("错误", f"OCR识别失败: {error_msg}")
    
    def _post_process_ocr_text(self, text):
        """OCR结果后处理，优化中英文混合识别"""
        if not text:
            return text
        
        # 移除多余的空行
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # 合并被错误分割的中文字符
        processed_lines = []
        for line in lines:
            # 保留英文单词间的空格，移除中文字符间的空格
            line = re.sub(r'([\u4e00-\u9fa5])\s+([\u4e00-\u9fa5])', r'\1\2', line)
            processed_lines.append(line)
        
        return '\n'.join(processed_lines)
    
    def _generate_demo_ocr_result(self):
        """生成模拟OCR识别结果"""
        file_name = os.path.basename(self.ocr_image_path) if hasattr(self, 'ocr_image_path') else "图片"
        
        demo_text = f"""【模拟OCR识别结果】

图片文件名: {file_name}
识别时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

【识别内容】
案件编号: A202603000001
案件类型: 盗窃
案件状态: 已立案
案发时间: 2024-03-15 14:30:00
案发地区: 朝阳区
案发地址: 朝阳区建国路88号

嫌疑人信息:
  姓名: 张三
  性别: 男
  年龄: 35岁
  身份证号: 110101198901011234

受害人信息:
  姓名: 李四
  性别: 女
  年龄: 28岁

涉案金额: 5000元
案件描述: 受害人在商场购物时，背包被嫌疑人盗取，内有现金5000元及手机一部。

受理单位: 朝阳派出所
主办民警: 王警官

【说明】
以上为模拟识别结果，仅用于演示。
如需真实OCR识别功能，请安装OCR库:
  pip install easyocr
或
  pip install pytesseract pillow
"""
        return demo_text

    def export_ocr_result(self):
        """导出OCR识别结果"""
        text = self.ocr_result_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("警告", "没有可导出的内容")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存识别结果",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("Word文档", "*.docx")]
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.docx'):
                # 保存为Word
                try:
                    from docx import Document
                    doc = Document()
                    style = doc.styles['Normal']
                    style.font.name = '宋体'
                    
                    doc.add_heading('OCR识别结果', 0)
                    for line in text.split('\n'):
                        if line.strip():
                            p = doc.add_paragraph(line)
                            for run in p.runs:
                                run.font.name = '宋体'
                                run._element.rPr.rFonts.set(docx.oxml.ns.qn('w:eastAsia'), '宋体')
                    doc.save(file_path)
                except ImportError:
                    # 如果没有python-docx，保存为txt
                    file_path = file_path.replace('.docx', '.txt')
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(text)
            else:
                # 保存为txt
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
            
            self.log(f"OCR结果已导出: {file_path}")
            messagebox.showinfo("成功", "导出完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")


def main():
    """主函数"""
    root = tb.Window(themename="flatly")
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
