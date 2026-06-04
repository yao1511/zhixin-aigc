import PyPDF2
from docx import Document
import os
import re

class DocumentParser:
    """文档解析器 - 支持PDF、Word、TXT格式"""
    
    def parse(self, file_path: str, file_ext: str) -> str:
        """
        根据文件类型解析文档内容
        """
        if file_ext == '.pdf':
            return self._parse_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self._parse_docx(file_path)
        elif file_ext == '.txt':
            return self._parse_txt(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    def _parse_pdf(self, file_path: str) -> str:
        """解析PDF文件"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"PDF解析失败: {str(e)}")
        
        return self._clean_text(text)
    
    def _parse_docx(self, file_path: str) -> str:
        """解析Word文件"""
        try:
            doc = Document(file_path)
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            
            # 也读取表格中的文本
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
        except Exception as e:
            raise Exception(f"Word解析失败: {str(e)}")
        
        return self._clean_text(text)
    
    def _parse_txt(self, file_path: str) -> str:
        """解析TXT文件"""
        try:
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        text = file.read()
                        return self._clean_text(text)
                except UnicodeDecodeError:
                    continue
            raise Exception("无法识别文件编码")
        except Exception as e:
            raise Exception(f"TXT解析失败: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """清理文本内容"""
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 移除特殊字符但保留中文标点
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s，。！？、；：""''（）【】《》]', '', text)
        return text.strip()
    
    def get_word_count(self, text: str) -> int:
        """获取字数统计"""
        # 中文字符
        chinese_chars = len(re.findall(r'[\u4e00-\u9fa5]', text))
        # 英文单词
        english_words = len(re.findall(r'[a-zA-Z]+', text))
        # 数字
        numbers = len(re.findall(r'\d+', text))
        
        return chinese_chars + english_words + numbers
