# 智心AIGC检测系统

一个专业的论文AIGC（AI生成内容）检测平台，支持PDF、Word、TXT等多种格式文档检测，生成详细的PDF检测报告。

## 核心特性

- **智能检测**：基于深度学习的AI生成内容识别技术
- **多格式支持**：支持PDF、Word(.doc/.docx)、TXT格式
- **专业报告**：生成详细的PDF检测报告，包含疑似片段分析
- **可视化展示**：直观的检测结果展示和数据分析
- **安全保密**：文档本地处理，保障用户隐私

## 技术栈

- **前端**：Vue 3 + Element Plus + ECharts
- **后端**：Python + FastAPI
- **PDF生成**：ReportLab
- **文档解析**：PyPDF2 + python-docx

## 项目结构

```
智心aigc检测/
├── backend/                 # Python后端
│   ├── app/
│   │   ├── main.py         # FastAPI入口
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心逻辑
│   │   │   ├── detector.py  # AIGC检测引擎
│   │   │   └── parser.py    # 文档解析器
│   │   └── utils/          # 工具函数
│   │       └── pdf_generator.py  # PDF报告生成
│   ├── uploads/            # 上传文件存储
│   ├── reports/            # 生成的PDF报告
│   ├── requirements.txt    # Python依赖
│   └── start.py           # 启动脚本
│
├── frontend/               # Vue前端
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   │   ├── Home.vue    # 首页/上传页
│   │   │   └── Result.vue  # 结果展示页
│   │   ├── api/            # API接口
│   │   ├── router/         # 路由配置
│   │   └── App.vue         # 根组件
│   ├── package.json        # Node依赖
│   └── vue.config.js       # Vue配置
│
└── README.md
```

## 快速开始

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动后端服务

```bash
python start.py
```

后端服务将在 http://localhost:8000 启动

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 启动前端开发服务器

```bash
npm run serve
```

前端将在 http://localhost:8080 启动

### 5. 访问系统

打开浏览器访问 http://localhost:8080

## API接口

### 上传检测

```http
POST /api/detect
Content-Type: multipart/form-data

file: <文件>
```

### 获取结果

```http
GET /api/result/{detection_id}
```

### 下载报告

```http
GET /api/report/{detection_id}
```

## 检测报告内容

生成的PDF报告包含以下内容：

1. **检测结果概览**：AIGC率、置信度、风险等级
2. **详细检测指标**：困惑度、突发性、语义连贯性等
3. **AI模型相似度对比**：与主流AI模型的相似度分析
4. **疑似AI生成片段**：标记疑似AI生成的具体文本片段
5. **修改建议**：根据检测结果提供针对性的修改建议

## 注意事项

- 系统仅用于学术研究和参考，检测结果不代表最终判定
- 建议结合人工审核进行综合判断
- 上传的文档仅用于检测分析，系统不会保存用户文档

## 许可证

MIT License
