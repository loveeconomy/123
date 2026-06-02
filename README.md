# PDF论文信息提取脚本

## 功能说明

本项目用于批量处理学术论文PDF文件，自动提取论文的关键信息：

1. **完整读取PDF** - 读取PDF全文内容（不截断）
2. **AI信息提取** - 使用DeepSeek AI提取论文的标题、摘要、作者、期刊等信息
3. **摘要处理** - 直接保存原文摘要（中英文均保留原样）
4. **结构化保存** - 将结果保存为Excel和TXT两种格式
5. **参考文献生成** - 按GB/T 7714-2015格式生成参考文献

## 提取的信息

- 论文题目
- 摘要（完整、准确提取原文）
- 中文摘要（如为英文摘要则留空）
- 期刊名称
- 作者
- 作者单位
- 发表时间（YYYY年MM月）
- 关键词
- ISSN、CN、DOI
- 文章主要工作：
  - 主要内容（3-5行）
  - 主要观点（3-5行）
  - 主要方法（2-3行）
  - 不足之处（2-3行）
  - 结论（2-3行）

## 项目结构

```
pdf_processor/
├── main.py              # 主程序入口
├── config.py            # 配置文件
├── pdf_reader.py        # PDF读取模块
├── deepseek_api.py      # DeepSeek API调用模块
├── excel_handler.py     # Excel操作模块
├── txt_handler.py       # TXT文件处理模块
├── requirements.txt     # 依赖包列表
├── README.md            # 说明文档
└── output/              # 输出目录
    ├── json/            # JSON文件输出目录
    ├── paper_analysis_results.xlsx  # Excel结果文件
    └── paper_references.txt         # 参考文献TXT文件
```

## 安装依赖

```bash
pip install -r requirements.txt
```

如果处理加密PDF，还需要安装：
```bash
pip install pycryptodome
```

## 配置说明

在运行前，请修改 `config.py` 中的配置：

1. **PDF_FOLDER**: 设置要处理的PDF文件夹路径（已配置）
2. **DEEPSEEK_API_KEY**: 设置你的DeepSeek API密钥（已配置）

```python
# config.py 示例配置
PDF_FOLDER = r"C:\Users\j1383\Desktop\digital economy"
DEEPSEEK_API_KEY = "sk-xxxxx"  # 你的API Key
```

## 使用方法

```bash
cd c:\Users\j1383\Desktop\脚本\pdf_processor
python main.py
```

## 输出结果

### Excel文件
`output/paper_analysis_results.xlsx` 包含以下列：
- 序号、论文题目、摘要、中文摘要、期刊、作者、作者单位
- 发表时间、关键词、ISSN、CN、DOI
- 主要内容、主要观点、主要方法、不足之处、结论
- 处理状态、备注

### TXT文件
`output/paper_references.txt` 按GB/T 7714-2015格式保存参考文献，例如：
```
RT Journal Article
SR 1
A1 作者1;作者2
AD 单位1;单位2
T1 论文标题
JF 期刊名称
YR 2025
K1 关键词1;关键词2
AB 摘要内容
SN ISSN号
CN CN号
DO DOI号
```

### JSON文件
每个PDF会在 `output/json/` 目录生成对应的JSON文件，包含完整的提取信息。

## 注意事项

1. ✅ 确保DeepSeek API Key已正确配置
2. ✅ PDF文件夹路径需要存在且包含PDF文件
3. ✅ 摘要会完整提取原文，不做任何修改
4. ✅ 英文摘要不会翻译，直接保存原文
5. ✅ 处理大量文件时，程序会自动添加延迟避免API限流
6. ⚠️ 加密PDF需要安装pycryptodome: `pip install pycryptodome`

## DeepSeek API

本项目使用DeepSeek API进行论文信息提取。如需获取API Key，请访问：
https://platform.deepseek.com/

## 许可证

MIT License

