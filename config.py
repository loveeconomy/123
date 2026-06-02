# -*- coding: utf-8 -*-
"""
配置文件
"""

import os

# PDF文件夹路径 - 请修改为你的PDF文件夹路径
PDF_FOLDER = r"C:\Users"

# 项目根目录（自动检测本文件所在目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 输出目录（基于项目根目录）
OUTPUT_FOLDER = os.path.join(BASE_DIR, "output")

# JSON输出目录
JSON_OUTPUT_FOLDER = os.path.join(OUTPUT_FOLDER, "json")

# Excel输出文件路径
EXCEL_OUTPUT_PATH = os.path.join(OUTPUT_FOLDER, "paper_analysis_results.xlsx")

# TXT输出文件路径
TXT_OUTPUT_PATH = os.path.join(OUTPUT_FOLDER, "paper_references.txt")


# deepseek官网
# DeepSeek API配置
DEEPSEEK_API_KEY = "sk-************************"  # 请替换为你的DeepSeek API Key
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"


'''
# 硅基流动
# DeepSeek API配置
DEEPSEEK_API_KEY = "sk-************************"  # 请替换为你的DeepSeek API Key
DEEPSEEK_API_URL = "https://api.siliconflow.cn/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-ai/DeepSeek-V3"  # 或 deepseek-coder
'''

# 论文信息提取提示词
PAPER_EXTRACTION_PROMPT = """请从以下PDF论文内容中，精确提取以下信息（务必保证准确性）：

1. **论文题目**：完整的论文标题
2. **摘要**：原文摘要（必须完整、准确、逐字提取，不要修改任何内容）
3. **摘要语言**：判断摘要是中文还是英文（回答"中文"或"英文"）
4. **期刊**：发表期刊名称
5. **作者**：所有作者，用分号分隔
6. **作者单位**：作者所属单位
7. **发表时间**：具体时间（格式：YYYY年MM月）
8. **卷号**：期刊卷号（如：45）
9. **期号**：期刊期号（如：08 或 8）
10. **页码**：起止页码（格式：起始页-结束页，如：2753-2772）
11. **关键词**：论文关键词，用分号分隔
12. **ISSN**：期刊ISSN号
13. **CN**：期刊CN号
14. **DOI**：论文DOI号
15. **文章主要工作**：
    - 主要内容（3-5行）
    - 主要观点（3-5行）
    - 主要方法（2-3行）
    - 不足之处（2-3行）
    - 结论（2-3行）

论文全文内容如下：
{content}

请严格按照JSON格式返回，格式如下：
{{
  "title": "论文标题",
  "abstract": "完整摘要内容（必须逐字提取原文）",
  "abstract_language": "中文或英文",
  "journal": "期刊名称",
  "authors": "作者1;作者2;作者3",
  "affiliations": "单位1;单位2",
  "publish_date": "YYYY年MM月",
  "volume": "卷号",
  "issue": "期号",
  "pages": "起始页-结束页",
  "keywords": "关键词1;关键词2;关键词3",
  "issn": "ISSN号",
  "cn": "CN号",
  "doi": "DOI号",
  "main_work": {{
    "content": "主要内容...",
    "viewpoint": "主要观点...",
    "method": "主要方法...",
    "limitation": "不足之处...",
    "conclusion": "结论..."
  }}
}}

如果某些信息在论文中未找到，请填写"未找到"。
"""

# 英文摘要翻译提示词
ABSTRACT_TRANSLATION_PROMPT = """请将以下英文摘要翻译成中文，要求：
1. 准确、专业
2. 符合学术论文风格
3. 保持原文的完整性和准确性

英文摘要：
{abstract}

请只返回翻译后的中文摘要，不要有其他内容。
"""
