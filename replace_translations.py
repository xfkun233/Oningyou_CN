import json
import pandas as pd
import re
import sys
import os
from pathlib import Path

def remove_ruby_tags(text):
    """移除ruby标签，与extract_text.py中的函数保持一致"""
    if not text:
        return text
    # 移除<ruby=*>和</ruby>标签，保留中间的汉字内容
    ruby_pattern = r'<ruby=[^>]*>([^<]*)</ruby>'
    # 用捕获组1（汉字部分）替换整个标签
    cleaned_text = re.sub(ruby_pattern, r'\1', text)
    return cleaned_text

def load_translations_from_excel(excel_file):
    """从Excel文件中加载原文和译文的对应关系"""
    try:
        df = pd.read_excel(excel_file)
        
        # 第一列是原文，第二列是译文
        if len(df.columns) < 2:
            print(f"错误：Excel文件 {excel_file} 至少需要两列数据")
            return {}
        
        original_col = df.columns[0]  # 第一列
        translation_col = df.columns[1]  # 第二列
        
        translation_dict = {}
        
        for index, row in df.iterrows():
            original = row[original_col]
            translation = row[translation_col]
            
            # 跳过空值
            if pd.isna(original) or pd.isna(translation):
                continue
                
            original = str(original).strip()
            translation = str(translation).strip()
            
            if original and translation:
                # 对于JSON处理，直接使用去除前后空格的文本作为键
                translation_dict[original] = translation
        
        print(f"从 {excel_file} 加载了 {len(translation_dict)} 条翻译对应关系")
        return translation_dict
        
    except Exception as e:
        print(f"读取Excel文件 {excel_file} 时出错: {e}")
        return {}

def replace_text_in_json(json_file, translation_dict, output_file):
    """在JSON文件中替换文本"""
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        replaced_count = 0
        total_checked = 0
        
        # 遍历importGridList中的所有行
        if 'importGridList' in data:
            for grid in data['importGridList']:
                if 'rows' in grid:
                    for row in grid['rows']:
                        if 'strings' in row and len(row['strings']) >= 2:
                            strings = row['strings']
                            
                            # 检查倒数第一和倒数第二个元素
                            for i in [-1, -2]:
                                if abs(i) <= len(strings):
                                    original_text = strings[i]
                                    
                                    if original_text and original_text.strip():
                                        total_checked += 1
                                        
                                        # 移除ruby标签
                                        cleaned_original = remove_ruby_tags(original_text)
                                        
                                        # 保存原始的前后空格
                                        leading_spaces = ''
                                        trailing_spaces = ''
                                        stripped_text = cleaned_original.strip()
                                        
                                        if cleaned_original != stripped_text:
                                            # 提取前导空格
                                            leading_match = re.match(r'^(\s*)', cleaned_original)
                                            if leading_match:
                                                leading_spaces = leading_match.group(1)
                                            
                                            # 提取尾随空格
                                            trailing_match = re.search(r'(\s+)$', cleaned_original)
                                            if trailing_match:
                                                trailing_spaces = trailing_match.group(1)
                                        
                                        # 在翻译字典中查找匹配（使用去除空格的文本）
                                        if stripped_text in translation_dict:
                                            # 替换为译文，保持原有的前后空格
                                            final_translation = leading_spaces + translation_dict[stripped_text] + trailing_spaces
                                            strings[i] = final_translation
                                            replaced_count += 1
                                            print(f"替换: '{stripped_text}' -> '{translation_dict[stripped_text]}'")
        
        # 保存修改后的JSON文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n处理完成:")
        print(f"  检查了 {total_checked} 个文本")
        print(f"  替换了 {replaced_count} 个文本")
        print(f"  输出文件: {output_file}")
        
        return replaced_count
        
    except Exception as e:
        print(f"处理JSON文件 {json_file} 时出错: {e}")
        return 0

def main():
    # 智能匹配文件路径
    if len(sys.argv) > 1:
        # 如果提供了参数，使用参数作为基础文件名
        base_name = sys.argv[1]
        if not base_name.endswith('.book'):
            base_name = base_name + '.book'
    else:
        # 自动检测当前目录和子目录中的文件
        json_files = []
        # 检查当前目录
        for f in os.listdir('.'):
            if f.endswith('.book.json'):
                json_files.append(f)
        
        # 检查子目录
        for root, dirs, files in os.walk('.'):
            if root != '.':
                for f in files:
                    if f.endswith('.book.json'):
                        json_files.append(os.path.join(root, f))
        
        if not json_files:
            print("错误: 未找到任何 .book.json 文件")
            return
        
        if len(json_files) == 1:
            file_path = json_files[0]
            base_name = file_path.replace('.json', '')
        else:
            print("找到多个JSON文件，请选择:")
            for i, f in enumerate(json_files, 1):
                print(f"{i}. {f}")
            try:
                choice = int(input("请输入选择 (1-{}): ".format(len(json_files)))) - 1
                file_path = json_files[choice]
                base_name = file_path.replace('.json', '')
            except (ValueError, IndexError):
                print("无效选择，使用第一个文件")
                file_path = json_files[0]
                base_name = file_path.replace('.json', '')
    
    # 处理文件路径
    if len(sys.argv) > 1:
        # 命令行参数模式：在当前目录和子目录中查找
        excel_file = None
        json_file = None
        
        # 搜索匹配的文件
        for root, dirs, files in os.walk('.'):
            for f in files:
                if f == base_name + '.xlsx':
                    excel_file = os.path.join(root, f)
                elif f == base_name + '.json':
                    json_file = os.path.join(root, f)
        
        if not excel_file:
            print(f"错误: Excel文件 '{base_name}.xlsx' 不存在")
            return
        if not json_file:
            print(f"错误: JSON文件 '{base_name}.json' 不存在")
            return
    else:
        # 自动检测模式：使用检测到的路径
        excel_file = base_name + '.xlsx'
        json_file = base_name + '.json'
        
        # 检查文件是否存在
        if not os.path.exists(excel_file):
            print(f"错误: Excel文件 '{excel_file}' 不存在")
            return
        if not os.path.exists(json_file):
            print(f"错误: JSON文件 '{json_file}' 不存在")
            return
    
    print(f"处理文件: {json_file} -> {excel_file}")
    
    # 生成输出文件路径
    if len(sys.argv) > 1:
        # 命令行参数模式：输出到与JSON文件相同的目录
        json_dir = os.path.dirname(json_file)
        base_filename = os.path.basename(base_name)
        output_file = os.path.join(json_dir, base_filename + '_translated.json')
    else:
        # 自动检测模式：输出到当前目录
        base_filename = os.path.basename(base_name)
        output_file = base_filename + '_translated.json'
    
    # 检查文件是否存在
    if not os.path.exists(excel_file):
        print(f"错误：找不到Excel文件 {excel_file}")
        return
    
    if not os.path.exists(json_file):
        print(f"错误：找不到JSON文件 {json_file}")
        return
    
    print(f"开始处理翻译替换...")
    print(f"Excel文件: {excel_file}")
    print(f"JSON文件: {json_file}")
    print(f"输出文件: {output_file}")
    print("-" * 50)
    
    # 加载翻译对应关系
    translation_dict = load_translations_from_excel(excel_file)
    
    if not translation_dict:
        print("没有加载到任何翻译数据，程序退出")
        return
    
    # 在JSON中替换文本
    replaced_count = replace_text_in_json(json_file, translation_dict, output_file)
    
    if replaced_count > 0:
        print(f"\n✓ 成功替换了 {replaced_count} 条文本")
        print(f"✓ 翻译后的文件已保存为: {output_file}")
    else:
        print("\n⚠ 没有找到任何匹配的文本进行替换")
        print("请检查Excel文件中的原文是否与JSON中提取的文本一致")

if __name__ == "__main__":
    main()