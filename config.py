"""
配置文件
公安办案数据分析与文案制作辅助工具
"""

# 系统配置
APP_NAME = "公安办案数据分析与文案制作辅助工具"
APP_VERSION = "1.0.0"
APP_WIDTH = 1400
APP_HEIGHT = 900

# 支持的文件格式
SUPPORTED_EXCEL = ['.xlsx', '.xls']
SUPPORTED_CSV = ['.csv']
SUPPORTED_TXT = ['.txt']
SUPPORTED_IMAGE = ['.jpg', '.jpeg', '.png', '.bmp']

# 数据类型映射
DTYPE_MAPPING = {
    '字符串': 'object',
    '整数': 'int64',
    '浮点数': 'float64',
    '日期': 'datetime64[ns]'
}

# 清洗规则配置
CLEANING_RULES = {
    'id_card': {
        'pattern': r'^\d{15}|\d{18}$',
        'description': '身份证号格式'
    },
    'phone': {
        'pattern': r'^1[3-9]\d{9}$',
        'description': '手机号格式'
    },
    'date': {
        'formats': ['%Y-%m-%d', '%Y/%m/%d', '%d-%m-%Y', '%Y年%m月%d日'],
        'output_format': '%Y-%m-%d'
    }
}

# 文案模板配置
DOCUMENT_TEMPLATES = {
    'case_report': {
        'name': '案件统计报告',
        'description': '用于生成案件统计和分析报告'
    },
    'security_bulletin': {
        'name': '治安分析简报',
        'description': '用于生成治安形势分析简报'
    },
    'data_summary': {
        'name': '数据汇总报告',
        'description': '用于生成数据处理汇总报告'
    }
}

# 图表配色方案
CHART_COLORS = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4']
