# -*- coding: utf-8 -*-
import os
import json
import time
import base64
import requests
from typing import Dict, Any, Optional
import PyPDF2


def read_local_pdf(path: str) -> Dict[str, Any]:
    try:
        if not os.path.exists(path):
            return {
                "success": False,
                "error": f"PDF文件不存在: {path}"
            }
        
        with open(path, 'rb') as file:
            try:
                reader = PyPDF2.PdfReader(file)
            except Exception as e:
                # 处理常见的依赖或加密相关错误，给出可操作的提示
                msg = str(e)
                if 'PyCryptodome' in msg or 'Crypto' in msg:
                    return {"success": False, "error": "PyCryptodome 未安装或不可用，请运行: pip install pycryptodome"}
                return {"success": False, "error": msg}

            # 如果文件被加密，尝试无密码解密或返回提示
            try:
                if getattr(reader, 'is_encrypted', False):
                    try:
                        # 尝试使用空密码解密常见的没有密码的加密PDF
                        reader.decrypt("")
                    except Exception:
                        return {"success": False, "error": "PDF 加密，且无法使用空密码解密。若需处理受保护的PDF，请提供密码或解密后再处理。"}

                text = ""
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                text = text.strip()

                # 获取PDF元信息并安全序列化为原生类型
                metadata = reader.metadata
                metadata_dict = {}
                if metadata:
                    try:
                        # metadata 可能是 Mapping-like，也可能是 PdfObject，使用 items() 更稳健
                        for k, v in dict(metadata).items():
                            if v is None:
                                metadata_dict[str(k)] = None
                            else:
                                # 将 PyPDF2 的 ByteStringObject 等转换为普通字符串
                                try:
                                    metadata_dict[str(k)] = str(v)
                                except Exception:
                                    metadata_dict[str(k)] = repr(v)
                    except Exception:
                        # 兜底：尝试读取常见属性
                        for attr in ('title', 'author', 'subject', 'creator'):
                            val = getattr(metadata, attr, None)
                            metadata_dict[attr] = str(val) if val is not None else None

                # 同步保留常用字段，方便后续使用
                common_meta = {
                    'title': metadata_dict.get('/Title') or metadata_dict.get('Title') or metadata_dict.get('title'),
                    'author': metadata_dict.get('/Author') or metadata_dict.get('Author') or metadata_dict.get('author'),
                    'subject': metadata_dict.get('/Subject') or metadata_dict.get('Subject') or metadata_dict.get('subject'),
                    'creator': metadata_dict.get('/Creator') or metadata_dict.get('Creator') or metadata_dict.get('creator')
                }

                return {
                    "success": True,
                    "data": {
                        "text": text,
                        "page_count": len(reader.pages),
                        "metadata": metadata_dict,
                        "common_metadata": common_meta
                    }
                }
            except Exception as e:
                return {"success": False, "error": str(e)}
    except FileNotFoundError:
        return {
            "success": False,
            "error": f"PDF文件不存在: {path}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def read_pdf_with_umi_ocr(path: str, umi_ocr_url: str = "http://127.0.0.1:1224") -> Dict[str, Any]:
    """
    使用 Umi-OCR HTTP 接口识别 PDF 文件
    
    Args:
        path: PDF文件路径
        umi_ocr_url: Umi-OCR 服务地址，默认为 http://127.0.0.1:1224
        
    Returns:
        与 read_local_pdf 格式一致的字典结果
    """
    try:
        if not os.path.exists(path):
            return {
                "success": False,
                "error": f"PDF文件不存在: {path}"
            }
        
        # 检查 Umi-OCR 服务是否可用
        try:
            response = requests.get(f"{umi_ocr_url}/api/ocr/get_options", timeout=5)
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"Umi-OCR 服务不可用，请确保 Umi-OCR 已启动并开启了 HTTP 服务"
                }
        except requests.exceptions.RequestException:
            return {
                "success": False,
                "error": f"无法连接到 Umi-OCR 服务 ({umi_ocr_url})，请确保 Umi-OCR 已启动并开启了 HTTP 服务"
            }
        
        # 获取PDF页数（使用PyPDF2）
        page_count = 0
        metadata_dict = {}
        common_meta = {}
        try:
            with open(path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                page_count = len(reader.pages)
                # 获取元信息
                metadata = reader.metadata
                if metadata:
                    for k, v in dict(metadata).items():
                        if v is not None:
                            try:
                                metadata_dict[str(k)] = str(v)
                            except Exception:
                                metadata_dict[str(k)] = repr(v)
                common_meta = {
                    'title': metadata_dict.get('/Title') or metadata_dict.get('Title') or metadata_dict.get('title'),
                    'author': metadata_dict.get('/Author') or metadata_dict.get('Author') or metadata_dict.get('author'),
                    'subject': metadata_dict.get('/Subject') or metadata_dict.get('Subject') or metadata_dict.get('subject'),
                    'creator': metadata_dict.get('/Creator') or metadata_dict.get('Creator') or metadata_dict.get('creator')
                }
        except Exception:
            pass

        
        # 将PDF转为图片后逐页OCR
        print(f"  尝试使用逐页图片 OCR 方法...")
        text = _ocr_pdf_by_pages(path, umi_ocr_url)
        if text:
            return {
                "success": True,
                "data": {
                    "text": text,
                    "page_count": page_count,
                    "metadata": metadata_dict,
                    "common_metadata": common_meta,
                    "ocr_method": "umi-ocr-image"
                }
            }
        
        return {
            "success": False,
            "error": "Umi-OCR 识别失败，请检查: 1) Umi-OCR 是否已启动 2) PDF 文件是否有效 3) 是否安装了 PyMuPDF (pip install pymupdf)"
        }
        
    except FileNotFoundError:
        return {
            "success": False,
            "error": f"PDF文件不存在: {path}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }



def _extract_text_from_umi_result(data) -> str:
    """
    从 Umi-OCR 识别结果中提取文本
    """
    if isinstance(data, str):
        return data
    
    if isinstance(data, dict):
        # 尝试获取文本字段
        text = data.get('text', '') or data.get('result', '')
        if text:
            return text
        
        # 尝试从 data 列表中提取
        data_list = data.get('data', [])
        if isinstance(data_list, list):
            texts = []
            for item in data_list:
                if isinstance(item, dict):
                    t = item.get('text', '')
                    if t:
                        texts.append(t)
                elif isinstance(item, str):
                    texts.append(item)
            return '\n'.join(texts)
    
    if isinstance(data, list):
        texts = []
        for item in data:
            if isinstance(item, dict):
                t = item.get('text', '')
                if t:
                    texts.append(t)
            elif isinstance(item, str):
                texts.append(item)
        return '\n'.join(texts)
    
    return ''


def _ocr_pdf_by_pages(path: str, umi_ocr_url: str) -> str:

    #  使用 PyMuPDF (fitz) - 更轻量，不需要额外安装 poppler
    try:
        import fitz  # PyMuPDF
        
        doc = fitz.open(path)
        all_text = []
        ocr_url = f"{umi_ocr_url}/api/ocr"
        
        print(f"  使用 PyMuPDF 转换 PDF 为图片，共 {len(doc)} 页...")
        
        for i, page in enumerate(doc):
            # 将页面渲染为图片 (默认 DPI 为 72，放大2倍获得更好的OCR效果)
            mat = fitz.Matrix(2, 2)
            pix = page.get_pixmap(matrix=mat)
            img_bytes = pix.tobytes("png")
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            
            # 调用 OCR 接口
            payload = {
                'base64': img_base64,
                'options': {}
            }
            
            try:
                response = requests.post(ocr_url, json=payload, timeout=120)
                if response.status_code == 200:
                    result = response.json()
                    if result.get('code') == 100:
                        page_text = _extract_text_from_umi_result(result.get('data', {}))
                        if page_text:
                            all_text.append(page_text)
                            print(f"    第 {i+1} 页 OCR 完成")
                        else:
                            print(f"    第 {i+1} 页 无文本内容")
                    else:
                        print(f"    第 {i+1} 页 OCR 返回错误: {result}")
                else:
                    print(f"    第 {i+1} 页 OCR 请求失败: HTTP {response.status_code}")
            except Exception as e:
                print(f"    第 {i+1} 页 OCR 异常: {e}")
                continue
        
        doc.close()
        
        if all_text:
            return '\n\n'.join(all_text)
        
    except ImportError:
        print("  PyMuPDF (fitz) 未安装，尝试使用 pdf2image...")
    except Exception as e:
        print(f"  PyMuPDF 处理失败: {e}")
    



def get_pdf_files(folder_path: str) -> list:
    """
    获取指定文件夹下的所有PDF文件
    
    Args:
        folder_path: 文件夹路径
        
    Returns:
        PDF文件路径列表
    """
    pdf_files = []
    
    if not os.path.exists(folder_path):
        print(f"文件夹不存在: {folder_path}")
        return pdf_files
    
    for file_name in os.listdir(folder_path):
        if file_name.lower().endswith('.pdf'):
            pdf_files.append(os.path.join(folder_path, file_name))
    
    return pdf_files


if __name__ == "__main__":
    # 测试代码
    test_path = r"C:\Users\j1383\Desktop\test.pdf"
    
    print("=== 测试 PyPDF2 直接读取 ===")
    result = read_local_pdf(test_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    print("\n=== 测试 Umi-OCR HTTP 接口读取 ===")
    result_umi = read_pdf_with_umi_ocr(test_path)
    print(json.dumps(result_umi, ensure_ascii=False, indent=2))
