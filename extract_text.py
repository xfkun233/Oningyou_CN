import json
import pandas as pd
import os
import re
from pathlib import Path

def is_japanese_text(text):
    """判断文本是否包含日语字符"""
    if not text or text.strip() == "":
        return False
    
    # 检查是否包含日语字符（平假名、片假名、汉字）
    japanese_pattern = r'[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FAF]'
    return bool(re.search(japanese_pattern, text))

def is_command_or_parameter(text):
    """判断是否是命令或参数"""
    if not text:
        return True
    # 常见的命令和参数关键词
    command_keywords = [
        'Command', 'Arg1', 'Arg2', 'Arg3', 'Arg4', 'Arg5', 'Arg6',
        'WaitType', 'Text', 'PageCtrl', 'Voice', 'WindowType',
        'Bg', 'BgEvent', 'StopBgm', 'InputBr', 'black', 'ED_01', 'Next'
    ]
  
    # 如果文本完全匹配命令关键词，则排除
    if text.strip() in command_keywords:
        return True
    # 如果文本只包含英文字母、数字、下划线，可能是参数
    if re.match(r'^[a-zA-Z0-9_]+$', text.strip()):
        return True
    return False

def is_pure_english(text):
    """判断文本是否为纯英文（字母、数字、常见符号）"""
    if not text or text.strip() == "":
        return True
    
    # 检查是否只包含英文字符、数字、空格和常见符号
    import string
    allowed_chars = string.ascii_letters + string.digits + string.punctuation + string.whitespace
    return all(char in allowed_chars for char in text)

def remove_ruby_tags(text):
    """移除ruby标签"""
    if not text:
        return text
    # 移除<ruby=*>和</ruby>标签
    ruby_pattern = r'<ruby=[^>]*>([^<]*)</ruby>'
    # 用捕获组1替换整个标签
    cleaned_text = re.sub(ruby_pattern, r'\1', text)
    return cleaned_text

def extract_text_from_json(json_file_path):
    """从JSON文件中提取文本"""
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        extracted_texts = []
        
        # 遍历importGridList中的所有行
        if 'importGridList' in data:
            for grid in data['importGridList']:
                if 'rows' in grid:
                    for row in grid['rows']:
                        if 'strings' in row and len(row['strings']) >= 2:
                            strings = row['strings']
                            
                            # 检查倒数第一和倒数第二个元素
                            last_text = strings[-1] if strings else ""
                            second_last_text = strings[-2] if len(strings) >= 2 else ""
                            
                            # 检查倒数第一个元素
                            if (last_text and 
                                last_text.strip() != "" and 
                                not is_pure_english(last_text) and
                                is_japanese_text(last_text)):
                                # 移除ruby标签，保留转义字符，只去除首尾空白
                                cleaned_text = remove_ruby_tags(last_text).strip()
                                if cleaned_text:
                                    extracted_texts.append(cleaned_text)
                            
                            # 检查倒数第二个元素
                            elif (second_last_text and 
                                  second_last_text.strip() != "" and 
                                  not is_pure_english(second_last_text) and
                                  is_japanese_text(second_last_text)):
                                # 移除ruby标签，保留转义字符，只去除首尾空白
                                cleaned_text = remove_ruby_tags(second_last_text).strip()
                                if cleaned_text:
                                    extracted_texts.append(cleaned_text)
        
        return extracted_texts
    
    except Exception as e:
        print(f"处理文件 {json_file_path} 时出错: {e}")
        return []

def main():
    # 获取当前目录下的所有JSON文件
    current_dir = Path('.')
    json_files = list(current_dir.glob('*.json'))
    
    if not json_files:
        print("当前目录下没有找到JSON文件")
        return
    
    print(f"找到 {len(json_files)} 个JSON文件")
    
    # 为每个JSON文件生成对应的Excel文件
    for json_file in json_files:
        print(f"正在处理: {json_file.name}")
        
        # 提取文本
        texts = extract_text_from_json(json_file)
        
        if texts:
            # 创建DataFrame
            df = pd.DataFrame({'Original Text': texts})
            
            # 生成Excel文件名
            excel_filename = json_file.stem + '.xlsx'
            
            # 保存为Excel文件
            df.to_excel(excel_filename, index=False, engine='openpyxl')
            print(f"已生成: {excel_filename} (包含 {len(texts)} 条文本)")
        else:
            print(f"在 {json_file.name} 中没有找到符合条件的文本")
    
    print("处理完成！")

if __name__ == "__main__":
    main()