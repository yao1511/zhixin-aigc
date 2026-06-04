import sys
import os
sys.path.insert(0, 'app')

from utils.html_generator import HtmlReportGenerator

# 创建测试数据
detection_result = {
    'aigc_rate': 16.5,
    'filename': '测试论文.docx',
    'word_count': 4178,
    'detection_time': '2024-01-01 12:00:00',
    'suspicious_segments': [
        {'text': '人工智能赋能教育', 'probability': 0.85},
        {'text': '深度学习算法', 'probability': 0.72},
        {'text': '大数据分析', 'probability': 0.65},
    ]
}

text_content = """这是一篇关于人工智能教育应用的论文。人工智能赋能教育已经成为当前教育领域的热点话题。
深度学习算法在教育数据分析中发挥着重要作用。大数据分析技术可以帮助教师更好地了解学生的学习情况。
通过智能化的教学系统，学生可以获得更加个性化的学习体验。"""

# 生成HTML
generator = HtmlReportGenerator()
html_content = generator.generate(detection_result, text_content, 'test123')

# 保存HTML
html_path = "test_real.html"
pdf_path = "test_real.pdf"

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)
print(f"实际HTML已保存: {html_path}")

# 尝试转换
try:
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        abs_path = os.path.abspath(html_path)
        file_url = f"file:///{abs_path.replace(os.sep, '/')}"
        print(f"加载文件: {file_url}")
        
        page.goto(file_url, wait_until='networkidle')
        page.wait_for_timeout(2000)
        
        page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True
        )
        
        browser.close()
        
        if os.path.exists(pdf_path):
            size = os.path.getsize(pdf_path)
            print(f"PDF生成成功！文件大小: {size} 字节")
            
            with open(pdf_path, 'rb') as f:
                header = f.read(4)
                if header == b'%PDF':
                    print("这是一个有效的PDF文件")
                else:
                    print("警告：文件头不正确")
        else:
            print("PDF文件不存在")
            
except Exception as e:
    import traceback
    print(f"转换失败: {e}")
    print(traceback.format_exc())
