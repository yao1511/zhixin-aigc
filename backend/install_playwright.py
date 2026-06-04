import subprocess
import sys

print("正在安装Playwright浏览器...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
    print("Playwright浏览器安装成功！")
except Exception as e:
    print(f"安装失败: {e}")
    print("\n请手动运行:")
    print("pip install playwright")
    print("playwright install chromium")
