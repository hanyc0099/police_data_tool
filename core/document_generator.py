"""
文案生成模块
"""
import os
import datetime
from typing import Dict, Any, Optional
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH


class DocumentGenerator:
    """文案生成器"""

    # 内置模板
    BUILTIN_TEMPLATES = {
        'case_report': {
            'name': '案件统计报告',
            'template': (
                '《{report_title}》案件统计报告\n\n'
                '一、案件基本情况\n'
                '本报告统计时间段为 {start_date} 至 {end_date}。\n'
                '期间共处理案件 {total_cases} 起，其中：\n'
                '{case_type_details}\n\n'
                '二、案件类型分布\n'
                '{case_type_distribution}\n\n'
                '三、时间趋势分析\n'
                '{time_trend_analysis}\n\n'
                '四、关键数据指标\n'
                '- 案件总数: {total_cases} 起\n'
                '- 平均每日案件数: {avg_daily_cases} 起\n'
                '- 最多案件类型: {top_case_type}\n\n'
                '五、研判结论与建议\n'
                '{analysis_conclusion}\n\n'
                '（本报告由公安办案数据分析辅助工具自动生成）\n'
                '生成时间: {generate_time}'
            )
        },
        'security_bulletin': {
            'name': '治安分析简报',
            'template': (
                '治安分析简报\n\n'
                '标题: {report_title}\n'
                '统计时段: {start_date} 至 {end_date}\n\n'
                '一、治安形势概述\n'
                '本时段内，辖区共接报警情 {total_cases} 起。'
                '与上一时段相比，{trend_description}。\n\n'
                '二、警情分类统计\n'
                '{case_type_distribution}\n\n'
                '三、重点问题\n'
                '{key_issues}\n\n'
                '四、建议措施\n'
                '{suggestions}\n\n'
                '（本简报由公安办案数据分析辅助工具自动生成）\n'
                '生成时间: {generate_time}'
            )
        },
        'data_summary': {
            'name': '数据汇总报告',
            'template': (
                '数据汇总报告\n\n'
                '标题: {report_title}\n'
                '生成时间: {generate_time}\n\n'
                '一、数据概况\n'
                '- 数据总量: {total_records} 条\n'
                '- 字段数量: {total_fields} 个\n'
                '- 数据来源: {data_source}\n\n'
                '二、数据质量\n'
                '- 缺失值数量: {missing_count} 处\n'
                '- 重复记录数: {duplicate_count} 条\n'
                '- 数据完整率: {completeness_rate}%\n\n'
                '三、统计摘要\n'
                '{statistics_summary}\n\n'
                '四、分析结论\n'
                '{analysis_conclusion}\n\n'
                '（本报告由公安办案数据分析辅助工具自动生成）'
            )
        }
    }

    def __init__(self, template_dir: Optional[str] = None):
        """
        初始化文案生成器

        Args:
            template_dir: 模板目录路径
        """
        self.template_dir = template_dir

    def get_template(self, template_type: str) -> str:
        """获取模板内容"""
        # 先尝试从文件加载
        if self.template_dir:
            file_map = {
                'case_report': 'case_report_template.txt',
                'security_bulletin': 'security_bulletin_template.txt',
                'data_summary': 'data_summary_template.txt'
            }
            file_name = file_map.get(template_type)
            if file_name:
                file_path = os.path.join(self.template_dir, file_name)
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        return f.read()

        # 使用内置模板
        if template_type in self.BUILTIN_TEMPLATES:
            return self.BUILTIN_TEMPLATES[template_type]['template']

        raise ValueError(f"未知的模板类型: {template_type}")

    def generate(self, template_type: str, data: Dict[str, Any]) -> str:
        """
        生成文案

        Args:
            template_type: 模板类型
            data: 填充数据字典

        Returns:
            生成的文案文本
        """
        template = self.get_template(template_type)

        # 添加默认值
        data.setdefault('generate_time',
                        datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        data.setdefault('report_title', '数据分析报告')
        data.setdefault('start_date', '')
        data.setdefault('end_date', '')
        data.setdefault('total_cases', '0')
        data.setdefault('case_type_details', '暂无详细数据')
        data.setdefault('case_type_distribution', '暂无分布数据')
        data.setdefault('time_trend_analysis', '暂无趋势数据')
        data.setdefault('analysis_conclusion', '暂无结论')
        data.setdefault('avg_daily_cases', '0')
        data.setdefault('top_case_type', '未知')
        data.setdefault('trend_description', '暂无趋势描述')
        data.setdefault('key_issues', '暂无重点问题')
        data.setdefault('suggestions', '暂无建议')
        data.setdefault('total_records', '0')
        data.setdefault('total_fields', '0')
        data.setdefault('data_source', '未知')
        data.setdefault('missing_count', '0')
        data.setdefault('duplicate_count', '0')
        data.setdefault('completeness_rate', '0')
        data.setdefault('statistics_summary', '暂无统计摘要')

        try:
            result = template.format(**data)
        except KeyError as e:
            result = template
            for key, value in data.items():
                result = result.replace('{' + key + '}', str(value))

        return result

    @staticmethod
    def export_txt(text: str, output_path: str, encoding: str = 'utf-8'):
        """导出为TXT文件"""
        with open(output_path, 'w', encoding=encoding) as f:
            f.write(text)

    @staticmethod
    def export_docx(text: str, output_path: str, title: Optional[str] = None):
        """
        导出为Word文档

        Args:
            text: 文案文本
            output_path: 输出路径
            title: 文档标题
        """
        doc = Document()

        # 设置默认字体
        style = doc.styles['Normal']
        font = style.font
        font.name = '宋体'
        font.size = Pt(12)

        if title:
            heading = doc.add_heading(title, level=1)
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # 按段落写入
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                doc.add_paragraph('')
                continue

            if line.startswith('一、') or line.startswith('二、') or \
               line.startswith('三、') or line.startswith('四、') or \
               line.startswith('五、') or line.startswith('六、'):
                p = doc.add_heading(line, level=2)
            elif line.startswith('- '):
                doc.add_paragraph(line[2:], style='List Bullet')
            else:
                doc.add_paragraph(line)

        doc.save(output_path)
