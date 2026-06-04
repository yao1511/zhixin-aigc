import os
import subprocess
import sys
from .html_generator import HtmlReportGenerator


class ReportGenerator:
    """PDF报告生成器 - 使用HTML+Playwright"""

    def __init__(self):
        self.html_generator = HtmlReportGenerator()

    def generate(self, detection_result: dict, text_content: str, detection_id: str, watermark_name: str = "智心") -> str:
        """生成PDF报告"""
        # 生成HTML，支持自定义水印
        html_content = self.html_generator.generate(
            detection_result, text_content, detection_id, watermark_name
        )

        # 保存HTML临时文件
        html_path = f"reports/{detection_id}_report.html"
        pdf_path = f"reports/{detection_id}_report.pdf"

        # 确保reports目录存在
        os.makedirs("reports", exist_ok=True)

        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"[PDF] HTML文件已保存: {html_path}")
        print(f"[PDF] HTML文件大小: {os.path.getsize(html_path)} 字节")

        # 使用subprocess调用独立的转换脚本
        success = self._convert_with_subprocess(html_path, pdf_path)
        
        if success:
            print(f"[PDF] PDF文件已生成: {pdf_path}")
            if os.path.exists(pdf_path):
                print(f"[PDF] PDF文件大小: {os.path.getsize(pdf_path)} 字节")
        else:
            print(f"[PDF] PDF生成失败")

        return pdf_path

    def _convert_with_subprocess(self, html_path: str, pdf_path: str) -> bool:
        """使用subprocess调用独立脚本转换"""
        try:
            # 获取Python解释器路径
            python_exe = sys.executable
            
            # 构建命令
            cmd = [python_exe, "convert_to_pdf.py", html_path, pdf_path]
            
            print(f"[PDF] 执行命令: {' '.join(cmd)}")
            
            # 执行转换脚本，设置超时60秒
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            )
            
            print(f"[PDF] 返回码: {result.returncode}")
            print(f"[PDF] 输出: {result.stdout}")
            if result.stderr:
                print(f"[PDF] 错误: {result.stderr}")
            
            # 验证PDF文件
            if os.path.exists(pdf_path):
                with open(pdf_path, 'rb') as f:
                    header = f.read(4)
                    if header == b'%PDF':
                        print(f"[PDF] 验证成功")
                        return True
                    else:
                        print(f"[PDF] 验证失败，文件头: {header}")
            else:
                print(f"[PDF] PDF文件不存在")
            
            return False
            
        except subprocess.TimeoutExpired:
            print("[PDF] 转换超时")
            return False
        except Exception as e:
            import traceback
            print(f"[PDF] 转换失败: {e}")
            print(traceback.format_exc())
            return False
