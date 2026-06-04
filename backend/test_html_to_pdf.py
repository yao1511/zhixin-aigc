import os
import sys

# 创建一个测试HTML
test_html = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8">
    <title>测试报告</title>
    <style>
        body { font-family: "Microsoft YaHei", sans-serif; }
        .title { color: #1890ff; font-size: 24px; font-weight: bold; }
        .section { margin-top: 20px; }
        .highlight { background-color: #f5222d; color: white; padding: 2px 4px; }
    </style>
</head>
<body>
    <div class="title">智心AI检测系统</div>
    <div class="section">基本信息</div>
    <div>检测文献：测试论文.docx</div>
    <div>字符数：1234</div>
    <div>检测时间：2024-01-01 12:00:00</div>
    <div class="section">检测结论</div>
    <div>AIGC率：<span class="highlight">16.5%</span></div>
    <div class="section">原文内容</div>
    <div>这是一段测试文本，用于验证PDF生成功能是否正常工作。</div>
    <div><span class="highlight">这是疑似AI生成的内容。</span></div>
</body>
</html>
'''

# 保存测试HTML
html_path = "test_report.html"
pdf_path = "test_report.pdf"

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(test_html)
print(f"测试HTML已保存: {html_path}")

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
            
            # 验证是否是真正的PDF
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
