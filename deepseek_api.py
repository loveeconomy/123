# -*- coding: utf-8 -*-
"""
DeepSeek API调用模块
用于调用DeepSeek大模型提取论文信息和翻译摘要
"""

import requests
import json
import re
from typing import Dict, Any, Optional
from config import (
    DEEPSEEK_API_KEY, 
    DEEPSEEK_API_URL, 
    DEEPSEEK_MODEL, 
    PAPER_EXTRACTION_PROMPT,
    ABSTRACT_TRANSLATION_PROMPT
)


def call_deepseek_api(user_prompt: str, system_prompt: str = None, max_tokens: int = 4000) -> Dict[str, Any]:
    """
    调用DeepSeek API
    
    Args:
        user_prompt: 用户提示词
        system_prompt: 系统提示词（可选）
        max_tokens: 最大返回token数
        
    Returns:
        包含成功状态和AI回复的字典
    """
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})
        
        payload = {
            "model": DEEPSEEK_MODEL,
            "messages": messages,
            "temperature": 0.3,  # 降低温度以提高准确性
            "max_tokens": max_tokens
        }
        
        response = requests.post(
            DEEPSEEK_API_URL,
            headers=headers,
            json=payload,
            timeout=180,  # 设置超时时间为180秒
            proxies={"http": None, "https": None}  # 禁用代理
        )
        
        response.raise_for_status()
        result = response.json()
        
        if "choices" in result and len(result["choices"]) > 0:
            ai_response = result["choices"][0]["message"]["content"]
            return {
                "success": True,
                "data": {
                    "response": ai_response,
                    "model": DEEPSEEK_MODEL,
                    "usage": result.get("usage", {})
                }
            }
        else:
            return {
                "success": False,
                "error": "API返回结果格式异常"
            }
            
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "API请求超时"
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"API请求失败: {str(e)}"
        }
    except json.JSONDecodeError:
        return {
            "success": False,
            "error": "API返回数据解析失败"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"未知错误: {str(e)}"
        }


def extract_paper_info(pdf_text: str) -> Dict[str, Any]:
    """
    从PDF全文中提取论文信息
    
    Args:
        pdf_text: PDF完整文本内容
        
    Returns:
        提取的论文信息字典
    """
    # 限制文本长度，但尽可能保留完整内容
    max_content_length = 60000  # 增加到60000字符以确保完整性
    if len(pdf_text) > max_content_length:
        # 优先保留前半部分（包含标题、摘要、关键词等关键信息）
        pdf_text = pdf_text[:max_content_length] + "\n\n[内容已截断，已保留关键部分...]"
    
    # 构建完整提示
    prompt = PAPER_EXTRACTION_PROMPT.format(content=pdf_text)
    
    system_prompt = "你是一个专业的学术论文分析助手，擅长从论文中准确提取关键信息。请务必保证摘要的完整性和准确性，逐字提取原文。"
    
    result = call_deepseek_api(prompt, system_prompt, max_tokens=4000)
    
    if not result["success"]:
        return result
    
    # 解析AI返回的JSON
    try:
        response_text = result["data"]["response"]
        
        # 尝试提取JSON部分（AI可能会在JSON前后添加说明文字）
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            json_str = json_match.group(0)
            paper_info = json.loads(json_str)
        else:
            return {
                "success": False,
                "error": "无法从AI响应中提取JSON格式数据"
            }
        
        return {
            "success": True,
            "data": paper_info
        }
        
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "error": f"解析论文信息失败: {str(e)}\n原始响应: {response_text[:500]}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"处理论文信息时出错: {str(e)}"
        }


def translate_abstract(english_abstract: str) -> Dict[str, Any]:
    """
    将英文摘要翻译成中文
    
    Args:
        english_abstract: 英文摘要
        
    Returns:
        翻译结果
    """
    prompt = ABSTRACT_TRANSLATION_PROMPT.format(abstract=english_abstract)
    
    system_prompt = "你是一个专业的学术翻译助手，擅长将英文学术论文摘要准确翻译成中文。"
    
    result = call_deepseek_api(prompt, system_prompt, max_tokens=2000)
    
    if result["success"]:
        chinese_abstract = result["data"]["response"].strip()
        return {
            "success": True,
            "data": {
                "chinese_abstract": chinese_abstract
            }
        }
    else:
        return result


if __name__ == "__main__":
    # 测试代码
    test_content = """
    Title: Green Computing in Data Centers
    Abstract: This paper presents a comprehensive study on green computing practices...
    """
    
    print("=== 测试论文信息提取 ===")
    result = extract_paper_info(test_content)
    print(json.dumps(result, ensure_ascii=False, indent=2))

