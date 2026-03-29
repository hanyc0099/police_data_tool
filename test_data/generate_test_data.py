"""
测试数据生成脚本
生成模拟公安办案数据用于测试
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# 设置随机种子以便复现
np.random.seed(42)
random.seed(42)

# 模拟数据配置
CASE_TYPES = ['盗窃', '诈骗', '故意伤害', '交通肇事', '寻衅滋事', '抢劫', '抢夺', '敲诈勒索', '非法拘禁', '贩毒']
CASE_STATUS = ['已立案', '侦查中', '已破案', '已移送', '已结案', '已撤销']
DISTRICTS = ['东城区', '西城区', '朝阳区', '丰台区', '石景山区', '海淀区', '门头沟区', '房山区', '通州区', '顺义区']
GENDER = ['男', '女']
POLICE_STATIONS = ['朝阳派出所', '海淀派出所', '丰台派出所', '东城派出所', '西城派出所', '通州派出所']


def generate_case_id(index):
    """生成案件编号"""
    date_str = datetime.now().strftime('%Y%m')
    return f"A{date_str}{str(index+1).zfill(5)}"


def generate_id_number(gender):
    """生成身份证号"""
    # 简化的身份证号生成
    area_code = random.choice(['110101', '110102', '110105', '110106', '110108'])
    birth_year = random.randint(1960, 2005)
    birth_month = random.randint(1, 12)
    birth_day = random.randint(1, 28)
    birth_date = f"{birth_year}{str(birth_month).zfill(2)}{str(birth_day).zfill(2)}"
    sequence = str(random.randint(0, 999)).zfill(3)
    # 根据性别确定倒数第二位
    if gender == '男':
        sequence += str(random.choice([1, 3, 5, 7, 9]))
    else:
        sequence += str(random.choice([0, 2, 4, 6, 8]))
    # 简化校验位
    return f"{area_code}{birth_date}{sequence}X"


def generate_phone():
    """生成手机号"""
    prefixes = ['138', '139', '135', '136', '137', '150', '151', '152', '157', '158', '159', '182', '183', '187', '188']
    prefix = random.choice(prefixes)
    suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
    return f"{prefix}{suffix}"


def generate_test_data(num_records=200):
    """生成测试数据"""
    data = []

    # 生成案件发生时间范围
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 12, 31)

    for i in range(num_records):
        # 案件基本信息
        case_id = generate_case_id(i)
        case_type = random.choice(CASE_TYPES)
        case_status = random.choice(CASE_STATUS)

        # 时间信息
        days_offset = random.randint(0, (end_date - start_date).days)
        case_date = start_date + timedelta(days=days_offset)
        report_date = case_date + timedelta(hours=random.randint(1, 48))

        # 地点信息
        district = random.choice(DISTRICTS)
        address = f"{district}{random.randint(1, 100)}号"

        # 当事人信息
        suspect_name = f"嫌疑人{random.randint(1, 100)}"
        suspect_gender = random.choice(GENDER)
        suspect_age = random.randint(18, 65)
        suspect_id = generate_id_number(suspect_gender)
        suspect_phone = generate_phone()

        victim_name = f"受害人{random.randint(1, 100)}"
        victim_gender = random.choice(GENDER)
        victim_age = random.randint(18, 70)
        victim_phone = generate_phone()

        # 案件详情
        case_description = f"{case_type}案件，发生在{district}"

        # 涉案金额（部分案件类型有金额）
        if case_type in ['盗窃', '诈骗', '抢劫', '抢夺', '敲诈勒索']:
            amount = random.randint(500, 500000)
        else:
            amount = 0

        # 处理单位
        police_station = random.choice(POLICE_STATIONS)
        police_name = f"民警{random.randint(1, 50)}"

        # 创建记录
        record = {
            '案件编号': case_id,
            '案件类型': case_type,
            '案件状态': case_status,
            '案发时间': case_date.strftime('%Y-%m-%d %H:%M:%S'),
            '报案时间': report_date.strftime('%Y-%m-%d %H:%M:%S'),
            '案发地区': district,
            '案发地址': address,
            '嫌疑人姓名': suspect_name,
            '嫌疑人性别': suspect_gender,
            '嫌疑人年龄': suspect_age,
            '嫌疑人身份证号': suspect_id,
            '嫌疑人电话': suspect_phone,
            '受害人姓名': victim_name,
            '受害人性别': victim_gender,
            '受害人年龄': victim_age,
            '受害人电话': victim_phone,
            '涉案金额': amount,
            '案件描述': case_description,
            '受理单位': police_station,
            '主办民警': police_name,
        }

        data.append(record)

    return pd.DataFrame(data)


def add_test_issues(df):
    """添加一些测试用的数据问题"""
    df = df.copy()

    # 添加一些重复记录（用于测试去重功能）
    duplicates = df.head(5).copy()
    df = pd.concat([df, duplicates], ignore_index=True)

    # 添加一些缺失值（用于测试缺失值处理功能）
    missing_indices = random.sample(range(len(df)), 10)
    for idx in missing_indices:
        col = random.choice(['嫌疑人电话', '受害人电话', '案件描述'])
        df.loc[idx, col] = None

    # 添加一些异常值
    df.loc[random.randint(0, len(df)-1), '嫌疑人年龄'] = 150  # 异常年龄
    df.loc[random.randint(0, len(df)-1), '涉案金额'] = -1000  # 异常金额

    return df


def main():
    """主函数"""
    print("开始生成测试数据...")

    # 生成基础数据
    df = generate_test_data(200)
    print(f"生成 {len(df)} 条基础记录")

    # 添加测试问题数据
    df = add_test_issues(df)
    print(f"添加测试问题后共 {len(df)} 条记录")

    # 确保输出目录存在
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)

    # 保存为Excel
    excel_path = os.path.join(output_dir, 'police_case_test_data.xlsx')
    df.to_excel(excel_path, index=False, sheet_name='案件数据')
    print(f"Excel文件已保存: {excel_path}")

    # 保存为CSV
    csv_path = os.path.join(output_dir, 'police_case_test_data.csv')
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"CSV文件已保存: {csv_path}")

    # 生成数据说明
    readme_path = os.path.join(output_dir, '数据说明.txt')
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write("=" * 50 + "\n")
        f.write("公安办案数据测试集说明\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"记录总数: {len(df)} 条\n")
        f.write(f"字段数量: {len(df.columns)} 个\n\n")

        f.write("【字段说明】\n")
        for col in df.columns:
            f.write(f"  - {col}\n")

        f.write("\n【测试数据特点】\n")
        f.write("  1. 包含5条重复记录（用于测试去重功能）\n")
        f.write("  2. 包含10处缺失值（用于测试缺失值处理）\n")
        f.write("  3. 包含异常年龄和异常金额（用于测试数据清洗）\n")

        f.write("\n【案件类型分布】\n")
        type_counts = df['案件类型'].value_counts()
        for case_type, count in type_counts.items():
            f.write(f"  - {case_type}: {count} 条\n")

        f.write("\n【案件状态分布】\n")
        status_counts = df['案件状态'].value_counts()
        for status, count in status_counts.items():
            f.write(f"  - {status}: {count} 条\n")

        f.write("\n【地区分布】\n")
        district_counts = df['案发地区'].value_counts()
        for district, count in district_counts.items():
            f.write(f"  - {district}: {count} 条\n")

    print(f"数据说明已保存: {readme_path}")
    print("\n测试数据生成完成!")

    # 显示数据预览
    print("\n数据预览（前5行）:")
    print(df.head().to_string())

    return df


if __name__ == "__main__":
    df = main()
