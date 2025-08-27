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
                # 对Excel中的键也进行句尾处理，确保匹配一致性
                tail_pattern = r'(\\+.*?)$'
                tail_match = re.search(tail_pattern, original)
                tail_content = tail_match.group(1) if tail_match else ''
                
                # 去掉句尾内容作为键
                key_text = re.sub(tail_pattern, '', original).strip()
                
                # 如果翻译文本也有句尾内容，保持一致
                if tail_content:
                    # 确保翻译文本的句尾与原文一致
                    translation_clean = translation.rstrip('\\n').rstrip('\n')
                    final_translation = translation_clean + tail_content
                    translation_dict[key_text] = final_translation
                else:
                    translation_dict[key_text] = translation
        
        print(f"从 {excel_file} 加载了 {len(translation_dict)} 条翻译对应关系")
        return translation_dict
        
    except Exception as e:
        print(f"读取Excel文件 {excel_file} 时出错: {e}")
        return {}

def replace_text_in_txt(txt_file, translation_dict, output_file):
    """在txt文件中替换文本"""
    try:
        with open(txt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        replaced_count = 0
        total_checked = 0
        
        # 匹配 string data = "文本内容" 的模式
        pattern = r'(\d+\s+string\s+data\s+=\s+")([^"]*)(")'
        
        def replace_match(match):
            nonlocal replaced_count, total_checked
            
            prefix = match.group(1)  # 行号和 'string data = "'
            original_text = match.group(2)  # 引号内的文本内容
            suffix = match.group(3)  # 结尾的引号
            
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
                    
                    # 提取尾随空格（不包括反斜杠转义序列）
                    trailing_match = re.search(r'(\s+)(?=\\|$)', cleaned_original)
                    if trailing_match:
                        trailing_spaces = trailing_match.group(1)
                
                # 提取句尾的反斜杠及其后面的内容（如\n, \\n等）
                tail_pattern = r'(\\+.*?)$'
                tail_match = re.search(tail_pattern, stripped_text)
                tail_content = tail_match.group(1) if tail_match else ''
                
                # 去掉句尾内容进行匹配
                match_text = re.sub(tail_pattern, '', stripped_text).strip()
                
                # 在翻译字典中查找匹配
                if match_text in translation_dict:
                    # 获取译文并保持原有的句尾格式
                    base_translation = translation_dict[match_text]
                    # 去掉译文中可能存在的句尾内容
                    clean_translation = re.sub(tail_pattern, '', base_translation).strip()
                    # 组合译文：前导空格 + 译文 + 尾随空格 + 句尾内容
                    final_translation = leading_spaces + clean_translation + trailing_spaces + tail_content
                    
                    replaced_count += 1
                    print(f"替换: '{match_text}' -> '{clean_translation}'")
                    return prefix + final_translation + suffix
            
            # 如果没有找到翻译，返回原文
            return match.group(0)
        
        # 执行替换
        new_content = re.sub(pattern, replace_match, content)
        
        # 保存修改后的txt文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"\n处理完成:")
        print(f"  检查了 {total_checked} 个文本")
        print(f"  替换了 {replaced_count} 个文本")
        print(f"  输出文件: {output_file}")
        
        return replaced_count
        
    except Exception as e:
        print(f"处理txt文件 {txt_file} 时出错: {e}")
        return 0

def find_files(base_name):
    """查找对应的Excel和txt文件"""
    excel_file = None
    txt_file = None
    
    # 在当前目录和子目录中查找文件
    for root, dirs, files in os.walk('.'):
        for file in files:
            file_path = os.path.join(root, file)
            
            # 查找Excel文件
            if file == f"{base_name}.book.xlsx":
                excel_file = file_path
            
            # 查找txt文件（支持多种可能的命名格式）
            if (file.startswith(base_name) and file.endswith('.txt') and 
                ('sharedassets' in file or 'assets' in file) and
                'translated' not in file):
                txt_file = file_path
    
    return excel_file, txt_file

def main():
    # 智能匹配文件路径
    if len(sys.argv) > 1:
        # 如果提供了参数，使用参数作为基础文件名
        base_name = sys.argv[1]
        if base_name.endswith('.book'):
            base_name = base_name[:-5]  # 移除.book后缀
    else:
        # 自动检测当前目录和子目录中的txt文件
        txt_files = []
        # 检查当前目录和子目录
        for root, dirs, files in os.walk('.'):
            for file in files:
                if (file.endswith('.txt') and 
                    ('sharedassets' in file or 'assets' in file) and
                    '.book-' in file and
                    'translated' not in file):
                    txt_files.append(os.path.join(root, file))
        
        if not txt_files:
            print("错误: 未找到任何符合条件的txt文件")
            print("提示: 查找包含 'sharedassets' 或 'assets' 且包含 '.book-' 的txt文件")
            return
        
        if len(txt_files) == 1:
            txt_file = txt_files[0]
            # 从文件名中提取base_name
            filename = os.path.basename(txt_file)
            base_name = filename.split('.book-')[0]
        else:
            print("找到多个txt文件，请选择:")
            for i, f in enumerate(txt_files, 1):
                print(f"{i}. {f}")
            try:
                choice = int(input(f"请输入选择 (1-{len(txt_files)}): ")) - 1
                txt_file = txt_files[choice]
                filename = os.path.basename(txt_file)
                base_name = filename.split('.book-')[0]
            except (ValueError, IndexError):
                print("无效选择，使用第一个文件")
                txt_file = txt_files[0]
                filename = os.path.basename(txt_file)
                base_name = filename.split('.book-')[0]
    
    # 查找对应的Excel和txt文件
    if len(sys.argv) > 1:
        excel_file, txt_file = find_files(base_name)
    else:
        excel_file, txt_file = find_files(base_name)
    
    # 检查文件是否存在
    if not excel_file or not os.path.exists(excel_file):
        print(f"错误: Excel文件 '{base_name}.book.xlsx' 不存在")
        return
    
    if not txt_file or not os.path.exists(txt_file):
        print(f"错误: txt文件 '{base_name}.book-*.txt' 不存在")
        return
    
    print(f"找到文件:")
    print(f"  Excel文件: {excel_file}")
    print(f"  txt文件: {txt_file}")
    
    # 加载翻译对应关系
    translation_dict = load_translations_from_excel(excel_file)
    
    if not translation_dict:
        print("没有加载到任何翻译数据，退出")
        return
    
    # 确定输出文件路径
    if len(sys.argv) > 1:
        # 命令行参数模式：保存到txt文件所在目录
        txt_dir = os.path.dirname(txt_file)
        txt_filename = os.path.basename(txt_file)
        name_part, ext = os.path.splitext(txt_filename)
        output_file = os.path.join(txt_dir, f"{name_part}_translated{ext}")
    else:
        # 自动检测模式：保存到当前目录
        txt_filename = os.path.basename(txt_file)
        name_part, ext = os.path.splitext(txt_filename)
        output_file = f"{name_part}_translated{ext}"
    
    # 执行替换
    replaced_count = replace_text_in_txt(txt_file, translation_dict, output_file)
    
    if replaced_count > 0:
        print(f"\n成功替换了 {replaced_count} 个文本！")
    else:
        print("\n没有找到可替换的文本。")

if __name__ == "__main__":
    main()