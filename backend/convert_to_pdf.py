"""
独立的PDF转换脚本 - 通过subprocess调用
避免FastAPI异步环境的问题
"""
import sys
import os

def convert_html_to_pdf(html_path, pdf_path):
    """将HTML转换为PDF"""
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            abs_html_path = os.path.abspath(html_path)
            file_url = f"file:///{abs_html_path.replace(os.sep, '/')}"
            
            page.goto(file_url, wait_until='networkidle')
            page.wait_for_timeout(3000)
            
            page.pdf(
                path=pdf_path,
                format="A4",
                print_background=True,
                margin={"top": "20px", "bottom": "20px", "left": "20px", "right": "20px"}
            )
            
            browser.close()
        
        # 验证
        if os.path.exists(pdf_path):
            with open(pdf_path, 'rb') as f:
                header = f.read(4)
                if header == b'%PDF':
                    print(f"SUCCESS: PDF generated, size={os.path.getsize(pdf_path)}")
                    return True
        
        print("FAILED: PDF validation failed")
        return False
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: python convert_to_pdf.py <html_path> <pdf_path>")
        sys.exit(1)
    
    html_path = sys.argv[1]
    pdf_path = sys.argv[2]
    
    success = convert_html_to_pdf(html_path, pdf_path)
    sys.exit(0 if success else 1)
