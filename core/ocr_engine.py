"""
OCR图片识别模块
"""
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from typing import Dict, Any, List, Optional
import os


def extract_image_info(image_path: str) -> Dict[str, Any]:
    """
    提取图片基础信息

    Args:
        image_path: 图片文件路径

    Returns:
        图片信息字典
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"文件不存在: {image_path}")

    info = {}
    file_stat = os.stat(image_path)
    info['文件名'] = os.path.basename(image_path)
    info['文件大小'] = f"{file_stat.st_size / 1024:.2f} KB"

    with Image.open(image_path) as img:
        info['宽度'] = img.width
        info['高度'] = img.height
        info['格式'] = img.format or '未知'
        info['色彩模式'] = img.mode

        # 提取EXIF信息
        exif_data = {}
        try:
            raw_exif = img._getexif()
            if raw_exif:
                for tag_id, value in raw_exif.items():
                    tag_name = TAGS.get(tag_id, tag_id)
                    if isinstance(value, bytes):
                        continue
                    if tag_name == 'GPSInfo':
                        gps_info = {}
                        for gps_tag_id, gps_value in value.items():
                            gps_tag_name = GPSTAGS.get(gps_tag_id, gps_tag_id)
                            gps_info[gps_tag_name] = str(gps_value)
                        exif_data['GPS信息'] = gps_info
                    else:
                        exif_data[str(tag_name)] = str(value)
        except (AttributeError, Exception):
            pass

        info['EXIF信息'] = exif_data if exif_data else '无EXIF信息'

    return info


def ocr_recognize(image_path: str, lang: str = 'chi_sim+eng') -> str:
    """
    OCR文字识别

    Args:
        image_path: 图片文件路径
        lang: 识别语言

    Returns:
        识别的文字内容

    Note:
        需要安装Tesseract OCR引擎
    """
    try:
        import pytesseract
    except ImportError:
        raise ImportError("请安装pytesseract: pip install pytesseract")

    if not os.path.exists(image_path):
        raise FileNotFoundError(f"文件不存在: {image_path}")

    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang=lang)
        return text.strip()
    except Exception as e:
        if 'tesseract' in str(e).lower():
            raise RuntimeError(
                "Tesseract OCR引擎未安装或未配置。\n"
                "请从 https://github.com/UB-Mannheim/tesseract/wiki 下载安装，\n"
                "并将安装路径添加到系统PATH环境变量中。"
            )
        raise Exception(f"OCR识别失败: {str(e)}")


def batch_ocr(image_paths: List[str], lang: str = 'chi_sim+eng') -> Dict[str, str]:
    """
    批量OCR识别

    Args:
        image_paths: 图片路径列表
        lang: 识别语言

    Returns:
        {文件名: 识别文本} 字典
    """
    results = {}
    for path in image_paths:
        try:
            text = ocr_recognize(path, lang)
            results[os.path.basename(path)] = text
        except Exception as e:
            results[os.path.basename(path)] = f"识别失败: {str(e)}"
    return results
