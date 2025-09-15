# Oningyou_CN - 鬼ン業 山阿誘魔性 九段坂怪奇叢書弐 中文本地化仓库

该仓库包含了用于处理游戏文本提取、翻译和替换的Python工具。

## 游戏介绍
![3c3941ac7c3afb877af9fe1994784353.jpg](https://s2.loli.net/2025/09/16/9dyUax4er1w52Pm.jpg)

![bg.jpg](https://s2.loli.net/2025/09/16/ec2Rj6kC5SgYIxs.jpg)
### Point

由制作了「Omegaの視界」的ねこバナナ（猫香蕉）工作室制作的全新视觉小说，时隔许久终于登场。

该作品作为前作《わたのそこ》引发关注的怪奇题材视觉小说系列第二弹，以仍深深留存着河童传说的地域为舞台，讲述主人公九段坂山彦被卷入全新事件的故事。

与前作一致，本次仍由みとせのりこ负责创作全新主题曲，进一步烘托作品的独特世界观。

### 概要

『虽具人形，却非人类。』

距离「那一天」已过去半年有余，九段坂山彦即便身上仍残留着种种伤痕，也在逐渐找回往日的平静生活。

而以与自己同住的鹿黒矶良（鹿黒いそら）身体不适为契机，他踏上了向北的旅程，前往那个仍深深留存着河童传说的地方。

在那里，他将再次与离奇诡异的事件相遇 —— 与此同时，新的邂逅也正等待着他。

### 制作人员
企画・制作:ねこバナナ

插画:閂 夜明

剧本:天村血花

BGM:三輪 学

主题曲

『テヲトリアッテイタクテ』

作曲・編曲:三輪 学

作詞・歌唱:みとせのりこ

## 项目结构

```
Oningyou_CN/
├── extract_text.py           # 从JSON文件中提取日语文本
├── extract_character_names.py # 提取角色名字
├── replace_translations.py   # 将翻译替换回JSON文件
├── replace_translations_txt.py # 将翻译替换回TXT文件
├── dump txt/                 # 原始文本文件目录
├── json/                     # JSON格式文件目录
└── xlsx/                     # Excel翻译文件目录
```

## 功能说明

### 1. 文本提取 (extract_text.py)
- 从JSON格式的游戏文件中提取日语文本
- 自动过滤掉命令、参数和纯英文内容
- 移除Ruby标签，保留纯文本
- 输出为Excel格式，方便翻译

**主要功能：**
- 识别日语文本（平假名、片假名、汉字）
- 过滤系统命令和参数
- 处理Ruby注音标签

### 2. 角色名提取 (extract_character_names.py)
- 专门用于提取游戏中的角色名字
- 支持中文和日文角色名识别
- 自动去重，避免重复

### 3. 翻译替换 (replace_translations.py)
- 将Excel中的翻译内容替换回JSON文件
- 保持原有文件结构不变
- 支持批量处理多个文件

### 4. TXT翻译替换 (replace_translations_txt.py)
- 将翻译内容替换到TXT格式文件中
- 处理特殊的句尾标记
- 支持复杂的文本匹配规则

## 使用方法

### 环境要求
```bash
pip install pandas openpyxl
```

### 基本工作流程

1. **提取文本**
   ```bash
   python extract_text.py
   ```
   - 从`json/`目录读取JSON文件
   - 提取日语文本到`xlsx/`目录的Excel文件

2. **翻译文本**
   - 打开生成的Excel文件
   - 在第二列填入对应的中文翻译

3. **替换翻译**
   ```bash
   # 替换到JSON文件
   python replace_translations.py
   
   # 或替换到TXT文件
   python replace_translations_txt.py
   ```

### 文件命名规则
- JSON文件：`Oni_XX.book.json`
- Excel文件：`Oni_XX.book.xlsx`
- TXT文件：`Oni_XX.book-sharedassets0.assets-XXX.txt`

## 特殊功能

### Ruby标签处理
项目能够处理日语中的Ruby注音标签：
```
<ruby=ふりがな>漢字</ruby> → 漢字
```

### 智能文本过滤
- 自动识别并跳过游戏命令（如Command、Arg1等）
- 过滤纯英文参数和系统标识符
- 只提取需要翻译的实际对话和文本内容

### 角色名处理
- 单独提取角色名字，便于统一翻译
- 支持中日文混合的角色名
- 自动去重，提高翻译效率

## 注意事项

1. **文件编码**：所有文件都使用UTF-8编码
2. **Excel格式**：翻译文件的第一列是原文，第二列是译文
3. **备份**：建议在处理前备份原始文件
4. **批量处理**：工具支持批量处理多个文件

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。
