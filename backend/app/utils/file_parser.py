import os
from typing import Optional

# 根据文件类型自动选择解析方式
def parse_file(file_path:str,file_type:str) -> Optional[str]:
    if file_type == "pdf":
        return parse_pdf(file_path)
    elif file_type == "docx":
        return parse_docx(file_path)
    elif file_type in ["txt", "md"]:
        return parse_text(file_path)
    else:
        return None

# 解析PDF文件
def parse_pdf(file_path: str) -> Optional[str]:
    try:
        from PyPDF2 import PdfReader

        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        print(f"PDF解析错误: {e}")
        return None

# 解析Word文档
def parse_docx(file_path: str) -> Optional[str]:
    try:
        from docx import Document

        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        print(f"Word解析错误: {e}")
        return None

# 解析文本文件
def parse_text(file_path: str) -> Optional[str]:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, "r", encoding="gbk") as f:
                return f.read()
        except Exception as e:
            print(f"文本解析错误: {e}")
            return None
    except Exception as e:
        print(f"文件读取错误: {e}")
        return None

# 根据文件名获取文件类型
def get_file_type(filename: str) -> str:
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    if ext == ".pdf":
        return "pdf"
    elif ext == ".docx":
        return "docx"
    elif ext in [".txt", ".md"]:
        return "txt" if ext == ".txt" else "md"
    else:
        return ""
