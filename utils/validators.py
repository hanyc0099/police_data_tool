"""
数据校验工具
"""
import re


class Validators:
    """数据校验器"""

    @staticmethod
    def is_valid_id_card(id_str: str) -> bool:
        """校验身份证号有效性"""
        if not id_str or not isinstance(id_str, str):
            return False
        id_str = id_str.strip()
        if len(id_str) == 18:
            pattern = r'^\d{17}[\dXx]$'
            if not re.match(pattern, id_str):
                return False
            weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
            check_codes = '10X98765432'
            try:
                total = sum(int(id_str[i]) * weights[i] for i in range(17))
                return check_codes[total % 11] == id_str[17].upper()
            except:
                return False
        elif len(id_str) == 15:
            return bool(re.match(r'^\d{15}$', id_str))
        return False

    @staticmethod
    def is_valid_phone(phone_str: str) -> bool:
        """校验手机号有效性"""
        if not phone_str or not isinstance(phone_str, str):
            return False
        phone_str = re.sub(r'\D', '', phone_str.strip())
        return bool(re.match(r'^1[3-9]\d{9}$', phone_str))

    @staticmethod
    def is_valid_date(date_str: str) -> bool:
        """校验日期有效性"""
        import pandas as pd
        try:
            pd.to_datetime(date_str)
            return True
        except:
            return False
