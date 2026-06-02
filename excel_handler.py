# -*- coding: utf-8 -*-
"""
Excel操作模块
用于将处理结果保存到Excel文件
"""

import os
from typing import List, Dict, Any
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter


def create_excel_with_headers(file_path: str) -> Workbook:
    """
    创建带有表头的Excel工作簿
    
    Args:
        file_path: Excel文件路径
        
    Returns:
        Workbook对象
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "论文分析结果"
    
    # 定义表头
    headers = [
        "序号",
        "论文题目",
        "摘要",
        "中文摘要",
        "期刊",
        "作者",
        "作者单位",
        "发表时间",
        "关键词",
        "ISSN",
        "CN",
        "DOI",
        "主要内容",
        "主要观点",
        "主要方法",
        "不足之处",
        "结论",
        "GB/T 7714-2015引文",
        "处理状态",
        "备注"
    ]
    
    # 设置表头样式
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # 写入表头
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # 设置列宽
    column_widths = [6, 35, 60, 60, 25, 30, 40, 15, 30, 12, 12, 20, 50, 50, 40, 40, 40, 50, 12, 30]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width
    
    # 冻结首行
    ws.freeze_panes = "A2"
    
    # 保存文件
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    wb.save(file_path)
    
    return wb


def append_result_to_excel(file_path: str, result_data: Dict[str, Any]) -> bool:
    """
    将处理结果追加到Excel文件
    
    Args:
        file_path: Excel文件路径
        result_data: 结果数据字典
        
    Returns:
        是否成功
    """
    try:
        # 如果文件不存在，先创建
        if not os.path.exists(file_path):
            create_excel_with_headers(file_path)
        
        wb = load_workbook(file_path)
        ws = wb.active
        
        # 获取下一行号
        next_row = ws.max_row + 1
        
        # 准备数据
        row_data = [
            result_data.get("index", next_row - 1),
            result_data.get("title", ""),
            result_data.get("abstract", ""),
            result_data.get("chinese_abstract", ""),
            result_data.get("journal", ""),
            result_data.get("authors", ""),
            result_data.get("affiliations", ""),
            result_data.get("publish_date", ""),
            result_data.get("keywords", ""),
            result_data.get("issn", ""),
            result_data.get("cn", ""),
            result_data.get("doi", ""),
            result_data.get("main_content", ""),
            result_data.get("main_viewpoint", ""),
            result_data.get("main_method", ""),
            result_data.get("limitation", ""),
            result_data.get("conclusion", ""),
            result_data.get("citation", ""),
            result_data.get("status", ""),
            result_data.get("remarks", "")
        ]
        
        # 设置单元格样式
        cell_alignment = Alignment(vertical="top", wrap_text=True)
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # 写入数据
        for col, value in enumerate(row_data, 1):
            cell = ws.cell(row=next_row, column=col, value=value)
            cell.alignment = cell_alignment
            cell.border = thin_border
        
        # 设置行高（根据内容自动调整）
        ws.row_dimensions[next_row].height = None  # 自动高度
        
        # 保存文件
        wb.save(file_path)
        return True
        
    except Exception as e:
        print(f"保存Excel失败: {str(e)}")
        return False


def save_all_results_to_excel(file_path: str, results: List[Dict[str, Any]]) -> bool:
    """
    将所有结果保存到Excel文件
    
    Args:
        file_path: Excel文件路径
        results: 结果列表
        
    Returns:
        是否成功
    """
    try:
        # 创建新的工作簿
        wb = create_excel_with_headers(file_path)
        ws = wb.active
        
        # 设置单元格样式
        cell_alignment = Alignment(vertical="top", wrap_text=True)
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # 写入所有数据
        for idx, result_data in enumerate(results, 1):
            row_data = [
                idx,
                result_data.get("file_name", ""),
                result_data.get("process_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                result_data.get("page_count", ""),
                result_data.get("doc_title", ""),
                result_data.get("doc_author", ""),
                result_data.get("ai_summary", ""),
                result_data.get("status", ""),
                result_data.get("remarks", "")
            ]
            
            row_num = idx + 1  # 加1是因为第一行是表头
            for col, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_num, column=col, value=value)
                cell.alignment = cell_alignment
                cell.border = thin_border
        
        # 保存文件
        wb.save(file_path)
        print(f"Excel文件已保存: {file_path}")
        return True
        
    except Exception as e:
        print(f"保存Excel失败: {str(e)}")
        return False


if __name__ == "__main__":
    # 测试代码
    test_file = r"C:\Users\j1383\Desktop\脚本\pdf_processor\output\test_results.xlsx"
    
    # 测试创建Excel
    create_excel_with_headers(test_file)
    
    # 测试追加数据
    test_data = {
        "index": 1,
        "file_name": "测试文件.pdf",
        "process_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "page_count": 10,
        "doc_title": "测试标题",
        "doc_author": "测试作者",
        "ai_summary": "这是AI生成的总结内容...",
        "status": "成功",
        "remarks": ""
    }
    append_result_to_excel(test_file, test_data)
    print("测试完成")
