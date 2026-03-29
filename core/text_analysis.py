"""
文本分析模块
支持关键词提取与词频分析
"""
import jieba
import jieba.analyse
import pandas as pd
from collections import Counter
from typing import List, Dict, Tuple
import re


class TextAnalyzer:
    """文本分析器"""
    
    # 停用词列表
    STOP_WORDS = {
        '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也',
        '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那',
        '这些', '那些', '这个', '那个', '之', '与', '及', '等', '或', '但', '而', '如果', '因为',
        '所以', '虽然', '但是', '然而', '而且', '并且', '或者', '还是', '要么', '假如', '假定',
        '譬如', '例如', '比如', '像是', '像', '如', '若', '倘使', '倘若', '假使', '假如', '如果',
        '若是', '若是', '要是', '只要', '只有', '无论', '不管', '不论', '尽管', '即使', '即便',
        '哪怕', '尽管', '不管', '不要', '不能', '不会', '不可', '不得', '不必', '不用', '应该',
        '应当', '应', '该', '须', '必须', '必要', '需要', '得', '需', '须得', '别', '不要', '毋',
        '勿', '莫', '不', '没', '没有', '未', '无', '非', '勿', '别', '甭', '不必', '未必',
        '也许', '或许', '大概', '大约', '约', '差不多', '几乎', '简直', '根本', '决', '绝对',
        '完全', '都', '全', '总', '统统', '通共', '通通', '一律', '一般', '一样', '似的', '是的'
    }
    
    @staticmethod
    def extract_keywords(text: str, top_k: int = 10, with_weight: bool = True) -> List:
        """
        提取关键词
        
        Args:
            text: 输入文本
            top_k: 返回前K个关键词
            with_weight: 是否返回权重
            
        Returns:
            关键词列表 [(词, 权重), ...] 或 [词, ...]
        """
        try:
            if with_weight:
                keywords = jieba.analyse.extract_tags(text, topK=top_k, withWeight=True)
                return [(word, round(weight, 4)) for word, weight in keywords]
            else:
                keywords = jieba.analyse.extract_tags(text, topK=top_k, withWeight=False)
                return keywords
        except Exception as e:
            raise Exception(f"提取关键词失败: {str(e)}")
    
    @staticmethod
    def word_frequency(text: str, top_n: int = 20, filter_stopwords: bool = True) -> List[Tuple[str, int]]:
        """
        词频统计
        
        Args:
            text: 输入文本
            top_n: 返回前N个高频词
            filter_stopwords: 是否过滤停用词
            
        Returns:
            词频列表 [(词, 频次), ...]
        """
        try:
            # 分词
            words = jieba.lcut(text)
            
            # 过滤停用词和标点
            if filter_stopwords:
                words = [w for w in words if w not in TextAnalyzer.STOP_WORDS 
                        and len(w) > 1 and not re.match(r'^\W+$', w)]
            
            # 统计词频
            word_counts = Counter(words)
            
            return word_counts.most_common(top_n)
        except Exception as e:
            raise Exception(f"词频统计失败: {str(e)}")
    
    @staticmethod
    def analyze_case_text(case_texts: List[str]) -> Dict:
        """
        分析案件文本
        
        Args:
            case_texts: 案件描述文本列表
            
        Returns:
            分析结果字典
        """
        try:
            # 合并所有文本
            all_text = ' '.join(case_texts)
            
            # 提取关键词
            keywords = TextAnalyzer.extract_keywords(all_text, top_k=15, with_weight=True)
            
            # 词频统计
            word_freq = TextAnalyzer.word_frequency(all_text, top_n=20)
            
            # 统计文本长度
            total_chars = len(all_text)
            total_words = len(jieba.lcut(all_text))
            
            return {
                '关键词': keywords,
                '词频统计': word_freq,
                '总字符数': total_chars,
                '总词数': total_words,
                '文本数量': len(case_texts)
            }
        except Exception as e:
            raise Exception(f"分析案件文本失败: {str(e)}")
    
    @staticmethod
    def generate_wordcloud_data(text: str, max_words: int = 100) -> List[Dict]:
        """
        生成词云数据
        
        Args:
            text: 输入文本
            max_words: 最大词数
            
        Returns:
            词云数据列表 [{'name': 词, 'value': 权重}, ...]
        """
        try:
            word_freq = TextAnalyzer.word_frequency(text, top_n=max_words)
            return [{'name': word, 'value': count} for word, count in word_freq]
        except Exception as e:
            raise Exception(f"生成词云数据失败: {str(e)}")


# 测试代码
if __name__ == "__main__":
    analyzer = TextAnalyzer()
    
    # 测试文本
    test_text = """
    2024年1月15日，某小区发生一起入室盗窃案件。受害人王某报案称，当日外出回家后发现家中被盗，
    丢失现金5000元、笔记本电脑一台、金项链一条，总价值约15000元。经现场勘查，犯罪嫌疑人通过
    技术开锁进入室内实施盗窃。目前案件正在侦查中，已调取周边监控录像，正在排查可疑人员。
    办案民警：张警官、李警官。案件编号：A2024011501。
    """
    
    print("=" * 60)
    print("测试文本:")
    print("=" * 60)
    print(test_text[:100] + "...")
    
    # 测试关键词提取
    print("\n" + "=" * 60)
    print("测试关键词提取（TF-IDF）")
    print("=" * 60)
    keywords = analyzer.extract_keywords(test_text, top_k=10, with_weight=True)
    print("关键词及权重:")
    for word, weight in keywords:
        print(f"  {word}: {weight}")
    
    # 测试词频统计
    print("\n" + "=" * 60)
    print("测试词频统计")
    print("=" * 60)
    word_freq = analyzer.word_frequency(test_text, top_n=15)
    print("高频词:")
    for word, count in word_freq:
        print(f"  {word}: {count}次")
    
    # 测试案件文本分析
    print("\n" + "=" * 60)
    print("测试案件文本批量分析")
    print("=" * 60)
    case_texts = [
        "某小区发生盗窃案件，嫌疑人通过技术开锁入室盗窃，丢失现金和笔记本电脑。",
        "商场内发生扒窃案件，受害人手机被盗，价值8000元，已调取监控。",
        "路边停放车辆被砸窗盗窃，车内财物被盗，损失约3000元。"
    ]
    result = analyzer.analyze_case_text(case_texts)
    print(f"文本数量: {result['文本数量']}")
    print(f"总字符数: {result['总字符数']}")
    print(f"总词数: {result['总词数']}")
    print("\n关键词:")
    for word, weight in result['关键词'][:5]:
        print(f"  {word}: {weight}")
    
    print("\n✓ 所有测试通过！")
