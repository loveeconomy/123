# -*- coding: utf-8 -*-
"""
TXT文件处理模块
用于生成GB/T 7714-2015格式的参考文献文件
"""

import os
from typing import Dict, Any


def format_gbt7714_citation(paper_info: Dict[str, Any]) -> str:
    """
    生成GB/T 7714-2015格式的引文
    根据论文语言生成对应的中文或英文引用格式
    
    标准格式：
    中文: 作者1,作者2,作者3,等.标题[J].期刊名,年份.
    英文: Author1, Author2, Author3, et al. Title[J]. Journal Name, Year.
    
    Args:
        paper_info: 论文信息字典
        
    Returns:
        格式化后的GB/T 7714-2015引文
    """
    import re
    
    # 判断论文语言
    language = paper_info.get("abstract_language", "未知")
    is_chinese = (language == "中文")
    
    citation_parts = []
    
    # 1. 处理作者
    if paper_info.get("authors"):
        authors = paper_info["authors"]
        # 如果有分号，分割作者
        if ";" in authors:
            author_list = authors.split(";")
            # 去除空格
            author_list = [a.strip() for a in author_list if a.strip()]
            
            if is_chinese:
                # 中文格式：用逗号分隔，最多显示3个作者，超过3个用"等"
                if len(author_list) <= 3:
                    formatted_authors = ",".join(author_list)
                else:
                    formatted_authors = ",".join(author_list[:3]) + ",等"
            else:
                # 英文格式：用逗号+空格分隔，超过3个用", et al."
                if len(author_list) <= 3:
                    formatted_authors = ", ".join(author_list)
                else:
                    formatted_authors = ", ".join(author_list[:3]) + ", et al."
        else:
            formatted_authors = authors.strip()
            
        citation_parts.append(formatted_authors)
    
    # 2. 标题[J]
    if paper_info.get("title"):
        title = paper_info["title"].strip()
        citation_parts.append(f"{title}[J]")
    
    # 3. 期刊名
    journal = ""
    if paper_info.get("journal"):
        journal = paper_info["journal"].strip()
    
    # 4. 提取纯年份数字（从publish_date中提取）
    year = ""
    if paper_info.get("publish_date"):
        pub_date = paper_info["publish_date"].strip()
        # 提取4位数年份
        year_match = re.search(r'(\d{4})', pub_date)
        if year_match:
            year = year_match.group(1)
    
    # 5. 获取卷号、期号、页码
    volume = paper_info.get("volume", "").strip() if paper_info.get("volume") != "未找到" else ""
    issue = paper_info.get("issue", "").strip() if paper_info.get("issue") != "未找到" else ""
    pages = paper_info.get("pages", "").strip() if paper_info.get("pages") != "未找到" else ""
    
    # 6. 组合期刊、年份、卷(期):页码
    journal_info_parts = []
    if journal:
        journal_info_parts.append(journal)
    if year:
        journal_info_parts.append(year)
    
    # 添加卷(期):页码格式
    volume_issue_pages = ""
    if volume and issue and pages:
        # 格式：45(08):2753-2772
        volume_issue_pages = f"{volume}({issue}):{pages}"
    elif volume and issue:
        volume_issue_pages = f"{volume}({issue})"
    elif volume and pages:
        volume_issue_pages = f"{volume}:{pages}"
    elif pages:
        volume_issue_pages = pages
    
    if volume_issue_pages:
        journal_info_parts.append(volume_issue_pages)
    
    # 组合期刊信息
    if journal_info_parts:
        if is_chinese:
            citation_parts.append(",".join(journal_info_parts))
        else:
            citation_parts.append(", ".join(journal_info_parts))
    
    # 6. DOI不包含在标准引文中（根据GB/T 7714-2015，DOI不是必需的）
    # 如果需要，可以单独处理
    
    # 拼接成完整引文
    if is_chinese:
        # 中文格式：用句号连接（无空格）
        citation = ".".join(citation_parts) + "."
    else:
        # 英文格式：用句号+空格连接
        citation = ". ".join(citation_parts) + "."
    
    return citation


def format_reference_entry(index: int, paper_info: Dict[str, Any]) -> str:
    """
    格式化单篇论文的参考文献条目
    
    Args:
        index: 序号
        paper_info: 论文信息字典
        
    Returns:
        格式化后的参考文献条目
    """
    lines = []
    
    # RT - 文献类型 (Journal Article)
    lines.append("RT Journal Article")
    
    # SR - 序号
    lines.append(f"SR {index}")
    
    # A1 - 作者
    if paper_info.get("authors"):
        lines.append(f"A1 {paper_info['authors']}")
    
    # AD - 作者单位
    if paper_info.get("affiliations"):
        lines.append(f"AD {paper_info['affiliations']}")
    
    # T1 - 论文标题
    if paper_info.get("title"):
        lines.append(f"T1 {paper_info['title']}")
    
    # JF - 期刊名称
    if paper_info.get("journal"):
        lines.append(f"JF {paper_info['journal']}")
    
    # YR - 年份
    if paper_info.get("publish_date"):
        # 提取年份
        try:
            year = paper_info["publish_date"].split("年")[0]
            lines.append(f"YR {year}")
        except:
            pass
    
    # OP - 页码 (如果有)
    if paper_info.get("pages"):
        lines.append(f"OP {paper_info['pages']}")
    
    # K1 - 关键词
    if paper_info.get("keywords"):
        lines.append(f"K1 {paper_info['keywords']}")
    
    # AB - 摘要 
    abstract = paper_info.get("abstract", "")
    if abstract:
        lines.append(f"AB {abstract}")
    
    # SN - ISSN
    if paper_info.get("issn"):
        lines.append(f"SN {paper_info['issn']}")
    
    # CN - CN号
    if paper_info.get("cn"):
        lines.append(f"CN {paper_info['cn']}")
    
    # LA - 语言
    lang = "中文" if paper_info.get("abstract_language") == "中文" else "英文"
    lines.append(f"LA {lang}")
    
    # DS - 数据源
    lines.append("DS CNKI")
    
    # LK - 链接 (基于DOI构建)
    if paper_info.get("doi"):
        doi = paper_info["doi"]
        if doi.startswith("10."):
            link = f"https://link.cnki.net/doi/{doi}"
            lines.append(f"LK {link}")
    
    # DO - DOI
    if paper_info.get("doi"):
        lines.append(f"DO {paper_info['doi']}")
    
    return "\n".join(lines)


def append_to_txt(file_path: str, paper_info: Dict[str, Any], index: int) -> bool:
    """
    将论文信息追加到TXT文件
    
    Args:
        file_path: TXT文件路径
        paper_info: 论文信息字典
        index: 序号
        
    Returns:
        是否成功
    """
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 格式化参考文献条目
        entry = format_reference_entry(index, paper_info)
        
        # 追加到文件
        mode = 'a' if os.path.exists(file_path) else 'w'
        with open(file_path, mode, encoding='utf-8') as f:
            if mode == 'a':
                f.write("\n\n")  # 在条目之间添加空行
            f.write(entry)
        
        return True
        
    except Exception as e:
        print(f"保存TXT文件失败: {str(e)}")
        return False


def create_txt_file(file_path: str) -> bool:
    """
    创建空的TXT文件（如果不存在）
    
    Args:
        file_path: TXT文件路径
        
    Returns:
        是否成功
    """
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        if not os.path.exists(file_path):
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("")  # 创建空文件
        
        return True
        
    except Exception as e:
        print(f"创建TXT文件失败: {str(e)}")
        return False


if __name__ == "__main__":
    # 测试代码
    test_file = r"C:\Users\j1383\Desktop\脚本\pdf_processor\output\test_references.txt"
    
    test_paper = {
        "title": "测试论文标题",
        "authors": "作者1;作者2",
        "affiliations": "单位1;单位2",
        "journal": "测试期刊",
        "publish_date": "2025年01月",
        "keywords": "关键词1;关键词2;关键词3",
        "abstract": "这是测试摘要内容",
        "chinese_abstract": "这是中文摘要内容",
        "abstract_language": "中文",
        "issn": "1234-5678",
        "cn": "11-1234/G",
        "doi": "10.1234/test.2025.01.001"
    }
    
    append_to_txt(test_file, test_paper, 1)
    print("测试完成")
