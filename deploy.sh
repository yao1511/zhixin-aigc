#!/bin/bash

# 智心AIGC检测系统 - 部署脚本
# 使用方法: ./deploy.sh [环境]
# 环境选项: local (默认), production

ENV=${1:-local}
echo "🚀 开始部署智心AIGC检测系统 - 环境: $ENV"

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: Docker未安装"
    echo "请先安装Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误: Docker Compose未安装"
    echo "请先安装Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

# 创建必要目录
echo "📁 创建必要目录..."
mkdir -p backend/uploads
mkdir -p backend/reports

# 根据环境选择配置
if [ "$ENV" = "production" ]; then
    echo "🔧 生产环境部署"
    COMPOSE_FILE="docker-compose.yml"
else
    echo "🔧 本地环境部署"
    COMPOSE_FILE="docker-compose.yml"
fi

# 停止旧服务
echo "🛑 停止旧服务..."
docker-compose -f $COMPOSE_FILE down

# 构建并启动服务
echo "🏗️ 构建并启动服务..."
docker-compose -f $COMPOSE_FILE up --build -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ 服务启动成功!"
    echo ""
    echo "📱 访问地址:"
    echo "   - 前端: http://localhost"
    echo "   - 后端API: http://localhost:8000"
    echo "   - API文档: http://localhost:8000/docs"
    echo ""
    echo "📊 查看日志:"
    echo "   docker-compose logs -f"
    echo ""
    echo "🛑 停止服务:"
    echo "   docker-compose down"
else
    echo "❌ 服务启动失败，请检查日志:"
    echo "   docker-compose logs"
    exit 1
fi
