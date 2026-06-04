import os
import sys

try:
    from playwright.sync_api import sync_playwright
    
    print("Playwright导入成功")
    
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
            print("Chromium浏览器启动成功")
            
            page = browser.new_page()
            page.set_content("<html><body><h1>测试PDF生成</h1><p>这是一个测试页面</p></body></html>")
            
            # 生成测试PDF
            test_pdf_path = "test_output.pdf"
            page.pdf(
                path=test_pdf_path,
                format="A4",
                print_background=True
            )
            
            browser.close()
            
            if os.path.exists(test_pdf_path):
                file_size = os.path.getsize(test_pdf_path)
                print(f"PDF生成成功！文件大小: {file_size} 字节")
            else:
                print("PDF生成失败，文件不存在")
                
        except Exception as e:
            print(f"浏览器操作失败: {e}")
            
except ImportError:
    print("Playwright未安装，请先运行:")
    print("pip install playwright")
    print("playwright install chromium")
except Exception as e:
    print(f"错误: {e}")
