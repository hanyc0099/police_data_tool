"""
数据可视化模块
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import pandas as pd
from typing import Optional, List, Tuple
import os
import sys

# 配置中文字体
def _setup_chinese_font():
    """配置matplotlib中文字体"""
    font_names = ['Microsoft YaHei', 'SimHei', 'SimSun', 'KaiTi', 'FangSong']
    for name in font_names:
        try:
            fm.findfont(name, fallback_to_default=False)
            plt.rcParams['font.sans-serif'] = [name]
            plt.rcParams['axes.unicode_minus'] = False
            return
        except:
            continue
    # fallback: 使用系统字体路径
    if sys.platform == 'win32':
        font_path = 'C:/Windows/Fonts/msyh.ttc'
        if os.path.exists(font_path):
            fm.fontManager.addfont(font_path)
            plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
            plt.rcParams['axes.unicode_minus'] = False

_setup_chinese_font()

# 配色方案
COLORS = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
          '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#48b8d0']


class Visualizer:
    """数据可视化器"""

    @staticmethod
    def bar_chart(data: pd.DataFrame,
                  x_col: str,
                  y_col: str,
                  title: str = '柱状图',
                  figsize: Tuple[int, int] = (10, 6),
                  show_label: bool = True) -> plt.Figure:
        """
        生成柱状图

        Args:
            data: 数据框
            x_col: X轴字段
            y_col: Y轴字段
            title: 图表标题
            figsize: 图表大小
            show_label: 是否显示数值标签

        Returns:
            matplotlib Figure对象
        """
        fig, ax = plt.subplots(figsize=figsize)
        x = range(len(data[x_col]))
        bars = ax.bar(x, data[y_col].values, color=COLORS[:len(data)], width=0.6)
        ax.set_xticks(x)
        ax.set_xticklabels(data[x_col].astype(str), rotation=45, ha='right')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)

        if show_label:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                        f'{height:.0f}' if isinstance(height, float) else str(height),
                        ha='center', va='bottom', fontsize=9)

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        return fig

    @staticmethod
    def pie_chart(data: pd.DataFrame,
                  label_col: str,
                  value_col: str,
                  title: str = '饼图',
                  figsize: Tuple[int, int] = (8, 8)) -> plt.Figure:
        """
        生成饼图

        Args:
            data: 数据框
            label_col: 标签字段
            value_col: 数值字段
            title: 图表标题
            figsize: 图表大小

        Returns:
            matplotlib Figure对象
        """
        fig, ax = plt.subplots(figsize=figsize)
        values = data[value_col].values
        labels = data[label_col].astype(str).values
        colors = COLORS[:len(values)]

        wedges, texts, autotexts = ax.pie(
            values, labels=labels, colors=colors,
            autopct='%1.1f%%', startangle=90,
            pctdistance=0.85
        )
        for text in autotexts:
            text.set_fontsize(9)

        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.legend(labels, loc='lower right', fontsize=9)
        fig.tight_layout()
        return fig

    @staticmethod
    def line_chart(data: pd.DataFrame,
                   x_col: str,
                   y_col: str,
                   title: str = '折线图',
                   figsize: Tuple[int, int] = (10, 6)) -> plt.Figure:
        """
        生成折线图

        Args:
            data: 数据框
            x_col: X轴字段
            y_col: Y轴字段
            title: 图表标题
            figsize: 图表大小

        Returns:
            matplotlib Figure对象
        """
        fig, ax = plt.subplots(figsize=figsize)
        ax.plot(data[x_col].astype(str), data[y_col].values,
                marker='o', color=COLORS[0], linewidth=2, markersize=6)

        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=45, ha='right')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        return fig

    @staticmethod
    def save_chart(fig: plt.Figure, output_path: str, dpi: int = 150,
                   transparent: bool = False):
        """
        保存图表为PNG

        Args:
            fig: Figure对象
            output_path: 输出路径
            dpi: 分辨率
            transparent: 是否透明背景
        """
        fig.savefig(output_path, dpi=dpi, transparent=transparent,
                    bbox_inches='tight', facecolor='white' if not transparent else 'none')
