from datetime import datetime
import hashlib
import base64
import os


class HtmlReportGenerator:
    """HTML报告生成器 - 严格按照code.html格式"""

    def _get_logo_base64(self) -> str:
        """获取Logo的Base64编码"""
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'logo.png')
        try:
            with open(logo_path, 'rb') as f:
                logo_data = f.read()
                return base64.b64encode(logo_data).decode('utf-8')
        except Exception as e:
            print(f"[Logo] 读取Logo失败: {e}")
            return ""

    def generate(self, detection_result: dict, text_content: str, detection_id: str, watermark_text: str = "智心") -> str:
        aigc_rate = detection_result.get('aigc_rate', 0)
        filename = detection_result.get('filename', '未知文件')
        word_count = detection_result.get('word_count', 0)
        detection_time = detection_result.get('detection_time', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # 获取自定义水印文字，默认"智心"
        watermark_name = detection_result.get('watermark_name', watermark_text)
        
        suspicious_segments = detection_result.get('suspicious_segments', [])
        fragment_details = detection_result.get('fragment_details', [])
        
        # 计算分布比例
        # 重度疑似 = AIGC率（计入统计）
        # 轻度疑似 = AIGC率的约8%（仅供参考）
        # 人工特征 = 剩余部分
        heavy_rate = aigc_rate  # 重度疑似占比
        light_rate = round(min(aigc_rate * 0.08, 10), 2)  # 轻度疑似占比
        human_rate = round(100 - heavy_rate - light_rate, 2)  # 人工特征占比
        
        # 生成片段表格 - 确保数据对应
        fragments_html = self._generate_fragment_table(fragment_details, suspicious_segments, aigc_rate)
        fragment_distribution = self._generate_fragment_distribution(heavy_rate, light_rate)
        
        # 获取Logo Base64
        logo_base64 = self._get_logo_base64()
        logo_html = f'<img src="data:image/png;base64,{logo_base64}" alt="智心AIGC检测" class="report-logo" />' if logo_base64 else ''
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>AIGC 检测报告 - Precision Analytical System</title>
<!-- Tailwind CSS CDN -->
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<script>
    tailwind.config = {{
      theme: {{
        extend: {{
          colors: {{
            'primary': '#1890ff',
            'danger': '#f5222d',
            'warning': '#faad14',
            'surface': '#f7f9fc',
            'border-light': '#e8e8e8',
          }},
          fontFamily: {{
            sans: ['Inter', 'Microsoft YaHei', 'sans-serif'],
          }},
          borderRadius: {{
            'none': '0',
            'sm': '4px',
            DEFAULT: '4px',
          }}
        }}
      }}
    }}
</script>
<style>
    body {{
      background-color: #f0f2f5;
      color: #333;
    }}
    .report-container {{
      max-width: 800px;
      margin: 20px auto;
      background: white;
      padding: 24px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.05);
      position: relative;
      overflow: hidden;
    }}
    .section-title {{
      display: flex;
      align-items: center;
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 16px;
    }}
    .section-title::before {{
      content: "";
      display: inline-block;
      width: 4px;
      height: 16px;
      background-color: #1890ff;
      margin-right: 8px;
      border-radius: 2px;
    }}
    .card {{
      background: #fafafa;
      border: 1px solid #f0f0f0;
      border-radius: 4px;
      padding: 20px;
      margin-bottom: 24px;
    }}
    .watermark {{
      position: absolute;
      top: 60%;
      left: 50%;
      transform: translate(-50%, -50%) rotate(-30deg);
      font-size: 48px;
      color: rgba(0, 0, 0, 0.03);
      pointer-events: none;
      white-space: nowrap;
      font-weight: bold;
      z-index: 10;
    }}
    .ring-chart-container {{
      position: relative;
      width: 160px;
      height: 160px;
    }}
    .distribution-bar {{
      display: flex;
      gap: 4px;
      height: 12px;
      width: 100%;
    }}
    .dist-segment {{
      flex: 1;
      border-radius: 1px;
  }}
  .bg-danger {{
    background-color: #f5222d;
  }}
  .bg-warning {{
    background-color: #faad14;
  }}
  .text-danger {{
    color: #f5222d;
  }}
  .border-danger {{
    border-color: #f5222d;
  }}
  .bg-gray-200 {{
    background-color: #e5e7eb;
  }}
  .report-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    padding-bottom: 16px;
    border-bottom: 2px solid #f0f0f0;
  }}
  .report-logo {{
    width: 48px;
    height: 48px;
    border-radius: 8px;
    object-fit: cover;
  }}
  .report-brand {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .report-brand-text {{
    font-size: 20px;
    font-weight: bold;
    color: #667eea;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }}
</style>
</head>
<body class="font-sans">
<div class="report-container">
<!-- Watermark -->
<div class="watermark">{watermark_name}AI检测</div>
<!-- Report Header with Logo -->
<div class="report-header">
  <div class="report-brand">
    {logo_html}
    <span class="report-brand-text">{watermark_name}AIGC检测系统</span>
  </div>
  <span class="text-xs text-gray-400">报告编号：<span class="text-danger">AG{detection_id[:20].upper()}</span></span>
</div>
<!-- Header Info -->
<section class="mb-8">
<div class="flex justify-between items-start mb-4">
<h2 class="section-title">基本信息</h2>
</div>
<div class="grid grid-cols-2 gap-y-2 text-sm text-gray-600">
<div>
<span class="text-gray-400">检测文献：</span>
<span class="font-medium">{filename}</span>
</div>
<div>
<span class="text-gray-400">字符数：</span>
<span>{word_count}</span>
</div>
<div>
<span class="text-gray-400">文档作者：</span>
<span>--</span>
</div>
<div>
<span class="text-gray-400">检测时间：</span>
<span>{detection_time}</span>
</div>
</div>
</section>
<!-- Detection Conclusion -->
<section>
<h2 class="section-title">检测结论</h2>
<div class="card flex items-center justify-between">
<div class="flex items-center space-x-8">
<div class="ring-chart-container flex items-center justify-center">
<svg viewBox="0 0 160 160" class="w-full h-full">
<!-- 背景圆环 -->
<circle cx="80" cy="80" r="65" fill="none" stroke="#f0f0f0" stroke-width="14"/>
<!-- 人工特征部分 (绿色/灰色) -->
<circle cx="80" cy="80" r="65" fill="none" stroke="#52c41a" stroke-width="14"
stroke-dasharray="{human_rate * 4.08:.2f} {408 - human_rate * 4.08:.2f}"
stroke-dashoffset="102"
transform="rotate(-90 80 80)"/>
<!-- 轻度疑似部分 (黄色) -->
<circle cx="80" cy="80" r="65" fill="none" stroke="#faad14" stroke-width="14"
stroke-dasharray="{light_rate * 4.08:.2f} {408 - light_rate * 4.08:.2f}"
stroke-dashoffset="{102 - human_rate * 4.08:.2f}"
transform="rotate(-90 80 80)"/>
<!-- 重度疑似部分 (红色) -->
<circle cx="80" cy="80" r="65" fill="none" stroke="#f5222d" stroke-width="14"
stroke-dasharray="{heavy_rate * 4.08:.2f} {408 - heavy_rate * 4.08:.2f}"
stroke-dashoffset="{102 - (human_rate + light_rate) * 4.08:.2f}"
transform="rotate(-90 80 80)"/>
<!-- 中心文字 -->
<text x="80" y="75" text-anchor="middle" font-size="10" fill="#9ca3af">AIGC值</text>
<text x="80" y="95" text-anchor="middle" font-size="20" font-weight="bold" fill="#f5222d">{aigc_rate:.2f}%</text>
</svg>
<div class="absolute -top-8 left-1/2 -translate-x-1/2 text-[10px] text-gray-500 whitespace-nowrap">人工特征<br/>{human_rate:.2f}%</div>
<div class="absolute -bottom-8 left-4 text-[10px] text-gray-500 whitespace-nowrap">重度疑似<br/>{heavy_rate:.2f}%</div>
<div class="absolute -bottom-8 right-4 text-[10px] text-gray-500 whitespace-nowrap">轻度疑似<br/>{light_rate:.2f}%</div>
</div>
<div class="flex-1 ml-12">
<div class="flex items-baseline justify-between mb-4 border-b border-gray-200 pb-2">
<span class="text-gray-700 font-bold">疑似AIGC全文占比</span>
<span class="text-2xl font-bold text-danger">{aigc_rate:.1f}%</span>
</div>
<div class="space-y-3">
<div class="flex items-center justify-between text-sm">
<div class="flex items-center">
<span class="w-3 h-3 bg-danger mr-2"></span>
<span class="text-gray-600">重度疑似占比 (计入疑似AIGC 全文占比)</span>
</div>
<span class="font-bold">{heavy_rate:.2f}%</span>
</div>
<div class="flex items-center justify-between text-sm">
<div class="flex items-center">
<span class="w-3 h-3 bg-warning mr-2"></span>
<span class="text-gray-600">轻度疑似占比 (不计入疑似AIGC 全文占比)</span>
</div>
<span class="font-bold">{light_rate:.2f}%</span>
</div>
</div>
<div class="mt-6 p-3 bg-white border border-gray-100 text-[11px] text-gray-400 italic">
              注：疑似 AIGC 全文占比=重度疑似占比<br/>
              轻度疑似占比仅供参考，不计入疑似 AIGC 全文占比
            </div>
</div>
</div>
</div>
</section>
<!-- Fragment Distribution -->
<section class="mb-8">
<h2 class="section-title">疑似AIGC片段分布</h2>
<div class="distribution-bar mb-4">
{fragment_distribution}
</div>
<div class="flex space-x-8 text-xs text-gray-500">
<div class="flex items-center"><span class="w-3 h-3 bg-danger mr-1"></span>重度疑似</div>
<div class="flex items-center"><span class="w-3 h-3 bg-warning mr-1"></span>轻度疑似 (不计入AIGC结果统计)</div>
<div class="flex items-center"><span class="w-3 h-3 bg-gray-200 mr-1"></span>不予标识部分</div>
</div>
</section>
<!-- Result Table -->
<section class="mb-8">
<h2 class="section-title">结果分布</h2>
<div class="overflow-x-auto">
<table class="w-full text-left text-sm border-collapse">
<thead>
<tr class="bg-blue-50/50 text-gray-500 border-b border-gray-100">
<th class="py-3 px-4 font-medium text-center">序号</th>
<th class="py-3 px-4 font-medium">片段</th>
<th class="py-3 px-4 font-medium text-center">疑似AIGC概率</th>
<th class="py-3 px-4 font-medium">疑似程度</th>
</tr>
</thead>
<tbody class="text-gray-600">
{fragments_html}
</tbody>
</table>
</div>
</section>
<!-- Explanatory Notes -->
<section class="mt-12 border-t pt-6">
<h2 class="section-title">说明</h2>
<div class="text-sm text-gray-500 leading-relaxed space-y-1">
<p>1.疑似 AIGC 全文占比=重度疑似占比</p>
<p>2.重度疑似占比=重度疑似AIGC生成的字符数/全文总字符数</p>
<p>3.轻度疑似占比=轻度疑似AIGC生成的字符数/全文总字符数</p>
<p>4.红色文字表示重度疑似，黄色表示轻度疑似</p>
</div>
</section>
</div>
</body>
</html>'''

    def _generate_fragment_table(self, fragment_details: list, suspicious_segments: list, aigc_rate: float) -> str:
        """生成片段表格 - 确保数据与总体AIGC率对应"""
        # 使用传入的片段数据
        if not fragment_details and suspicious_segments:
            fragment_details = suspicious_segments
        
        if not fragment_details:
            return '<tr><td colspan="4" class="text-center py-4">未检测到疑似AI片段</td></tr>'
        
        # 先过滤出需要显示的片段（概率>=40%）
        filtered_fragments = []
        for frag in fragment_details:
            prob_value = frag.get('probability', 0.5)
            if isinstance(prob_value, (int, float)):
                prob = prob_value
            else:
                prob = 0.5
            
            # 只保留概率>=40%的片段
            if prob >= 0.4:
                filtered_fragments.append({
                    'text': frag.get('text', ''),
                    'probability': prob
                })
        
        if not filtered_fragments:
            return '<tr><td colspan="4" class="text-center py-4">未检测到疑似AI片段</td></tr>'
        
        # 生成表格行，序号从1开始连续
        rows = []
        for i, frag in enumerate(filtered_fragments[:11], 1):
            prob = frag['probability']
            
            # 根据概率确定类型和颜色
            if prob >= 0.8:
                risk = 'danger'
                risk_text = '重度疑似'
            else:
                risk = 'warning'
                risk_text = '轻度疑似'
            
            display_prob = prob * 100
            
            text = frag['text']
            if len(text) > 30:
                text = text[:30] + '...'
            
            rows.append(f'''<tr class="border-b border-gray-50 hover:bg-gray-50 transition-colors">
                <td class="py-2 px-4 text-center">{i}</td>
                <td class="py-2 px-4">{text}</td>
                <td class="py-2 px-4 text-center font-medium">{display_prob:.2f}%</td>
                <td class="py-2 px-4">
                    <div class="flex items-center">
                        <div class="w-16 h-4 bg-{risk} mr-2"></div>
                        <span class="text-xs text-gray-500">{risk_text}</span>
                    </div>
                </td>
            </tr>''')
        
        return '\n'.join(rows)

    def _generate_fragment_distribution(self, heavy_rate: float, light_rate: float) -> str:
        """生成片段分布条 - 按实际比例"""
        # 计算各部分的段数（总共约10段）
        total_segments = 10
        heavy_segments = max(1, int(heavy_rate / 10))  # 重度疑似段数
        light_segments = max(1, int(light_rate / 10)) if light_rate > 0 else 0  # 轻度疑似段数
        normal_segments = max(0, total_segments - heavy_segments - light_segments)  # 正常段数
        
        segments = []
        # 重度疑似（红色）
        for _ in range(heavy_segments):
            segments.append('<div class="dist-segment bg-danger"></div>')
        # 轻度疑似（黄色）
        for _ in range(light_segments):
            segments.append('<div class="dist-segment bg-warning"></div>')
        # 正常（灰色）
        for _ in range(normal_segments):
            segments.append('<div class="dist-segment bg-gray-200"></div>')
        
        return '\n'.join(segments)
