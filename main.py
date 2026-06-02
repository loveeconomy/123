# -*- coding: utf-8 -*-
"""
PDF批量处理主程序 - 论文信息提取版本
功能：
1. 获取指定文件夹下所有PDF文件
2. 循环处理每个PDF文件
3. 完整读取PDF内容（不截断）
4. 调用DeepSeek API提取论文信息
5. 如果是英文摘要，调用AI翻译成中文
6. 将结果保存到Excel
7. 生成GB/T 7714-2015格式的参考文献TXT文件
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, Any

# 导入自定义模块
from config import (
    PDF_FOLDER, 
    OUTPUT_FOLDER, 
    JSON_OUTPUT_FOLDER, 
    EXCEL_OUTPUT_PATH,
    TXT_OUTPUT_PATH
)
from pdf_reader import read_local_pdf, get_pdf_files
from deepseek_api import extract_paper_info, translate_abstract
from excel_handler import append_result_to_excel, create_excel_with_headers
from txt_handler import append_to_txt, create_txt_file, format_gbt7714_citation


def ensure_directories():
    """确保输出目录存在"""
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    os.makedirs(JSON_OUTPUT_FOLDER, exist_ok=True)


def save_json_result(file_name: str, data: Dict[str, Any]) -> str:
    """
    将提取结果保存为JSON文件
    
    Args:
        file_name: 原始PDF文件名
        data: 要保存的数据
        
    Returns:
        JSON文件路径
    """
    # 生成JSON文件名
    base_name = os.path.splitext(file_name)[0]
    json_file_name = f"{base_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    json_file_path = os.path.join(JSON_OUTPUT_FOLDER, json_file_name)
    
    try:
        with open(json_file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  → JSON已保存: {json_file_name}")
        return json_file_path
    except Exception as e:
        print(f"  × 保存JSON失败: {str(e)}")
        return ""


def process_single_pdf(pdf_path: str, index: int) -> Dict[str, Any]:
    """
    处理单个PDF文件
    
    Args:
        pdf_path: PDF文件路径
        index: 序号
        
    Returns:
        处理结果字典
    """
    file_name = os.path.basename(pdf_path)
    print(f"\n{'='*70}")
    print(f"[{index}] 开始处理: {file_name}")
    print(f"{'='*70}")
    
    result = {
        "index": index,
        "file_name": file_name,
        "title": "",
        "abstract": "",
        "chinese_abstract": "",
        "abstract_language": "",
        "journal": "",
        "authors": "",
        "affiliations": "",
        "publish_date": "",
        "volume": "",
        "issue": "",
        "pages": "",
        "keywords": "",
        "issn": "",
        "cn": "",
        "doi": "",
        "main_content": "",
        "main_viewpoint": "",
        "main_method": "",
        "limitation": "",
        "conclusion": "",
        "citation": "",
        "status": "",
        "remarks": ""
    }
    
    # 步骤1: 读取完整PDF内容
    print("  [1/4] 正在读取完整PDF文件...")


    #pdf_result = read_pdf_with_umi_ocr(pdf_path)   # 基于OCR的读取
    
    pdf_result = read_local_pdf(pdf_path)   # 基于PyPDF的读取
    
    if not pdf_result["success"]:
        result["status"] = "失败"
        result["remarks"] = f"PDF读取失败: {pdf_result['error']}"
        print(f"  × PDF读取失败: {pdf_result['error']}")
        return result
    
    # 提取PDF完整文本
    pdf_data = pdf_result["data"]
    pdf_text = pdf_data.get("text", "")
    page_count = pdf_data.get("page_count", 0)
    
    print(f"  ✓ PDF读取成功 (共{page_count}页, {len(pdf_text)}字符)")
    
    if not pdf_text.strip():
        result["status"] = "失败"
        result["remarks"] = "PDF内容为空，无法提取信息"
        print("  × PDF内容为空")
        return result
    
    # 步骤2: 调用AI提取论文信息
    print("  [2/4] 正在调用AI提取论文信息...")
    
    try:
        extraction_result = extract_paper_info(pdf_text)
        
        if not extraction_result["success"]:
            result["status"] = "失败"
            result["remarks"] = f"论文信息提取失败: {extraction_result['error']}"
            print(f"  × 论文信息提取失败: {extraction_result['error']}")
            return result
        
        paper_info = extraction_result["data"]
        print("  ✓ 论文信息提取成功")
        
        # 填充结果
        result["title"] = paper_info.get("title", "未找到")
        result["abstract"] = paper_info.get("abstract", "未找到")
        result["abstract_language"] = paper_info.get("abstract_language", "未知")
        result["journal"] = paper_info.get("journal", "未找到")
        result["authors"] = paper_info.get("authors", "未找到")
        result["affiliations"] = paper_info.get("affiliations", "未找到")
        result["publish_date"] = paper_info.get("publish_date", "未找到")
        result["volume"] = paper_info.get("volume", "未找到")
        result["issue"] = paper_info.get("issue", "未找到")
        result["pages"] = paper_info.get("pages", "未找到")
        result["keywords"] = paper_info.get("keywords", "未找到")
        result["issn"] = paper_info.get("issn", "未找到")
        result["cn"] = paper_info.get("cn", "未找到")
        result["doi"] = paper_info.get("doi", "未找到")
        
        # 提取主要工作
        main_work = paper_info.get("main_work", {})
        result["main_content"] = main_work.get("content", "未找到")
        result["main_viewpoint"] = main_work.get("viewpoint", "未找到")
        result["main_method"] = main_work.get("method", "未找到")
        result["limitation"] = main_work.get("limitation", "未找到")
        result["conclusion"] = main_work.get("conclusion", "未找到")
        
    except Exception as e:
        result["status"] = "失败"
        result["remarks"] = f"处理论文信息时出错: {str(e)}"
        print(f"  × 处理出错: {str(e)}")
        return result
    
    # 步骤3: 如果是英文摘要，翻译成中文（根据需求，不做翻译）
    print("  [3/4] 检查摘要语言...")
    
    if result["abstract_language"] == "中文":
        result["chinese_abstract"] = ""
        print("  ✓ 检测到中文摘要")
    else:
        # 非中文摘要：调用翻译接口，将英文摘要翻译成中文并一一对应保存
        if not result["abstract"] or result["abstract"] == "未找到":
            result["chinese_abstract"] = ""
            print("  ! 未找到摘要，跳过翻译")
        else:
            print("  → 检测到非中文摘要，正在翻译为中文...")
            try:
                tr = translate_abstract(result["abstract"])
                if tr.get("success"):
                    result["chinese_abstract"] = tr["data"].get("chinese_abstract", "")
                    print("  ✓ 摘要翻译完成")
                else:
                    result["chinese_abstract"] = ""
                    result["remarks"] += f" 摘要翻译失败: {tr.get('error')}"
                    print(f"  × 摘要翻译失败: {tr.get('error')}")
            except Exception as e:
                result["chinese_abstract"] = ""
                result["remarks"] += f" 摘要翻译异常: {str(e)}"
                print(f"  × 翻译出错: {str(e)}")
    
    # 步骤4: 生成GB/T 7714-2015引文
    print("  [4/5] 正在生成GB/T 7714-2015引文...")
    try:
        paper_citation_info = {
            "title": result["title"],
            "authors": result["authors"],
            "journal": result["journal"],
            "publish_date": result["publish_date"],
            "volume": result["volume"],
            "issue": result["issue"],
            "pages": result["pages"],
            "doi": result["doi"],
            "abstract_language": result["abstract_language"]  # 传递语言信息
        }
        result["citation"] = format_gbt7714_citation(paper_citation_info)
        print("  ✓ 引文生成成功")
    except Exception as e:
        result["citation"] = ""
        result["remarks"] += f" 引文生成失败: {str(e)}"
        print(f"  × 引文生成失败: {str(e)}")
    
    # 步骤5: 保存JSON
    print("  [5/5] 正在保存JSON文件...")
    json_data = {
        "file_name": file_name,
        "extracted_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "page_count": page_count,
        "full_text_length": len(pdf_text),
        "paper_info": {
            "title": result["title"],
            "abstract": result["abstract"],
            "chinese_abstract": result["chinese_abstract"],
            "abstract_language": result["abstract_language"],
            "journal": result["journal"],
            "authors": result["authors"],
            "affiliations": result["affiliations"],
            "publish_date": result["publish_date"],
            "keywords": result["keywords"],
            "issn": result["issn"],
            "cn": result["cn"],
            "doi": result["doi"],
            "main_work": {
                "content": result["main_content"],
                "viewpoint": result["main_viewpoint"],
                "method": result["main_method"],
                "limitation": result["limitation"],
                "conclusion": result["conclusion"]
            }
        }
    }
    save_json_result(file_name, json_data)
    
    result["status"] = "成功"
    print("  ✓ 处理完成")
    
    return result


def main():
    """主函数"""
    print("\n" + "="*80)
    print("  PDF论文信息提取程序")
    print("  功能: 完整读取PDF → AI提取信息 → 保存Excel和TXT")
    print("="*80)
    
    # 确保目录存在
    ensure_directories()
    
    # 获取所有PDF文件
    print(f"\n正在扫描文件夹: {PDF_FOLDER}")
    pdf_files = get_pdf_files(PDF_FOLDER)
    
    if not pdf_files:
        print("未找到任何PDF文件，请检查文件夹路径配置。")
        print(f"当前配置的PDF文件夹: {PDF_FOLDER}")
        return
    
    print(f"共找到 {len(pdf_files)} 个PDF文件")
    
    # 创建Excel和TXT文件
    print(f"\n初始化输出文件...")
    create_excel_with_headers(EXCEL_OUTPUT_PATH)
    create_txt_file(TXT_OUTPUT_PATH)
    print(f"  Excel: {EXCEL_OUTPUT_PATH}")
    print(f"  TXT: {TXT_OUTPUT_PATH}")
    
    # 处理统计
    success_count = 0
    fail_count = 0
    
    # 循环处理每个PDF文件
    for idx, pdf_path in enumerate(pdf_files, 1):
        try:
            # 处理单个PDF
            result = process_single_pdf(pdf_path, idx)
            
            # 保存到Excel
            if append_result_to_excel(EXCEL_OUTPUT_PATH, result):
                print(f"  ✓ 结果已保存到Excel")
            else:
                print(f"  × Excel保存失败")
            
            # 保存到TXT（仅成功的条目）
            if result["status"] == "成功":
                paper_info = {
                    "title": result["title"],
                    "authors": result["authors"],
                    "affiliations": result["affiliations"],
                    "journal": result["journal"],
                    "publish_date": result["publish_date"],
                    "keywords": result["keywords"],
                    "abstract": result["abstract"],
                    "abstract_language": result["abstract_language"],
                    "issn": result["issn"],
                    "cn": result["cn"],
                    "doi": result["doi"]
                }
                
                if append_to_txt(TXT_OUTPUT_PATH, paper_info, idx):
                    print(f"  ✓ 参考文献已保存到TXT")
                else:
                    print(f"  × TXT保存失败")
            
            # 统计
            if result["status"] == "成功":
                success_count += 1
            else:
                fail_count += 1
            
            # 添加延迟，避免API调用过快
            if idx < len(pdf_files):
                wait_time = 3  # 增加等待时间以确保API稳定
                print(f"  等待{wait_time}秒后处理下一个文件...")
                time.sleep(wait_time)
                
        except Exception as e:
            fail_count += 1
            print(f"  × 处理文件时发生异常: {str(e)}")
    
    # 输出统计信息
    print("\n" + "="*80)
    print("  处理完成！")
    print("="*80)
    print(f"  总文件数: {len(pdf_files)}")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"\n  JSON输出目录: {JSON_OUTPUT_FOLDER}")
    print(f"  Excel输出文件: {EXCEL_OUTPUT_PATH}")
    print(f"  TXT输出文件: {TXT_OUTPUT_PATH}")
    print("="*80)


if __name__ == "__main__":
    main()
