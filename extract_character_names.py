import json
import os
import re
from pathlib import Path

def is_chinese_or_japanese(text):
    """检查文本是否包含中文或日文字符"""
    if not text or not text.strip():
        return False
    
    # 中文字符范围
    chinese_pattern = r'[\u4e00-\u9fff]'
    # 日文平假名范围
    hiragana_pattern = r'[\u3040-\u309f]'
    # 日文片假名范围
    katakana_pattern = r'[\u30a0-\u30ff]'
    
    # 检查是否包含中文或日文字符
    return bool(re.search(chinese_pattern, text) or 
                re.search(hiragana_pattern, text) or 
                re.search(katakana_pattern, text))

def extract_character_names_from_json(json_file_path):
    """从JSON文件中提取角色名字"""
    try:
        with open(json_file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        character_names = set()  # 使用set自动去重
        debug_count = 0
        
        # 检查数据结构
        if 'importGridList' in data:
            import_grid_list = data['importGridList']
            
            for grid_item in import_grid_list:
                if isinstance(grid_item, dict) and 'rows' in grid_item:
                    rows = grid_item['rows']
                    
                    for row in rows:
                        if isinstance(row, dict) and 'strings' in row:
                            strings = row['strings']
                            
                            # 检查第二个索引（index 1）
                            if len(strings) >= 2:
                                second_element = strings[1]
                                
                                # 调试：显示前几个检查的元素
                                if debug_count < 10:
                                    print(f"  调试 - 第二个元素: '{second_element}', 是否中日文: {is_chinese_or_japanese(second_element)}")
                                    debug_count += 1
                                
                                # 检查是否为中文或日文，且不为空
                                if (second_element and 
                                    second_element.strip() != "" and 
                                    is_chinese_or_japanese(second_element)):
                                    
                                    # 清理文本并添加到集合中
                                    cleaned_name = second_element.strip()
                                    if cleaned_name:
                                        character_names.add(cleaned_name)
        
        return character_names
    
    except Exception as e:
        print(f"处理文件 {json_file_path} 时出错: {e}")
        return set()

def main():
    # 获取当前目录下的所有JSON文件
    json_files = [f for f in os.listdir('.') if f.endswith('.json') and f.startswith('Oni_')]
    json_files.sort()
    
    print(f"找到 {len(json_files)} 个JSON文件")
    
    all_character_names = set()
    
    # 处理每个JSON文件
    for json_file in json_files:
        print(f"正在处理: {json_file}")
        names = extract_character_names_from_json(json_file)
        all_character_names.update(names)
        print(f"从 {json_file} 提取了 {len(names)} 个角色名字")
    
    # 将所有角色名字排序
    sorted_names = sorted(list(all_character_names))
    
    # 写入txt文件
    output_file = 'character_names.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        for name in sorted_names:
            f.write(name + '\n')
    
    print(f"\n提取完成！")
    print(f"总共提取了 {len(sorted_names)} 个不重复的角色名字")
    print(f"已保存到: {output_file}")
    
    # 显示前20个角色名字作为预览
    print("\n前20个角色名字预览:")
    for i, name in enumerate(sorted_names[:20], 1):
        print(f"  {i}. {name}")
    
    if len(sorted_names) > 20:
        print(f"  ... 还有 {len(sorted_names) - 20} 个角色名字")

if __name__ == "__main__":
    main()