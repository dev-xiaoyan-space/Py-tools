"""CSV脏数据清洗小脚本"""

# 导入re模块和csv模块
import re
import csv
from collections import Counter

"""定义清洗函数"""
# ====================================================
def clean_name(name):     # 定义<清洗名字>函数
    name = name.strip().replace(' ','')
    name = re.sub(r'\W','',name)
    return name

def clean_tel(tel):      # 定义<清洗电话>函数
    tel = tel.strip().replace(' ','')
    tel = re.sub(r'[\s-]','',tel)
    tel = re.sub(r'^(\+86|86)','',tel)
    return tel

def clean_date(date):     # 定义<清洗日期>函数
    date = date.strip().replace(' ','')
    date = re.sub(r'/|[/.]','-',date)
    return date

def valid_tel(tel):   # valid 中文：有效的    # 定义<有效电话>函数
    return re.fullmatch(r'1[3-9]\d{9}',tel) is not None
# ====================================================




def process_csv(input_file,clean_file,invalid_file):
    valid_rows = []
    invalid_rows = []
    seen = set()

    with open(input_file,'r',encoding='utf_8',newline='') as file:
        reader = csv.DictReader(file)

        # 清洗旧数据
        for row in reader:



            name = clean_name(row.get('姓名') or '')
            tel = clean_tel(row.get('电话') or '')
            dept = (row.get('科室') or '').strip().replace(' ','')
            date = clean_date(row.get('日期') or '')

            if not name or not valid_tel(tel):
                row['姓名'] = name
                row['电话'] = tel
                row['科室'] = dept
                row['日期'] = date
                row['异常原因'] = '姓名或电话不合法'
                invalid_rows.append(row)
                continue

            # 去重
            key = (name,tel,dept,date)
            if key in seen:
                row['异常原因'] = '重复记录'
                invalid_rows.append(row)
                continue
            seen.add(key)

            # 保存有效数据
            valid_rows.append({
                '姓名':name,
                '电话':tel,
                '科室':dept,
                '日期':date
            })

    # 将合法数据写入<clean_file>中
    valid_fields = ['姓名','电话','科室','日期']   # fieldnames 表头数据
    with open(clean_file,'w',encoding='utf-8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=valid_fields)
        writer.writeheader()  # 写表头
        writer.writerows(valid_rows)  # 写之前保存的有效数据

    # 将不合法数据写入<invalid_file>中
    invalid_fields = ['姓名','电话','科室','日期','异常原因']
    with open(invalid_file,'w',encoding='utf-8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=invalid_fields,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(invalid_rows)

    # 将保存好的有效数据和无效数据返回
    return valid_rows,invalid_rows


# 主程序入口
if __name__ == '__main__':
    while True:
        try:
            valid_rows, invalid_rows = process_csv(input('请输入需要清洗的文件：').strip(),
                                                   'patients_clean.csv',
                                                   'patients_invalid.csv')

            print(f"原始数据：一共{len(valid_rows + invalid_rows)}条")
            print(f"有效数据：一共{len(valid_rows)}条")
            print(f"无效数据：一共{len(invalid_rows)}条")

            valid_dept_count = Counter(row['科室'] for row in valid_rows)
            print(f"科室有效数量：{valid_dept_count}")
            break

        except FileNotFoundError:
            print("该文件不存在，请重新输入")
            continue