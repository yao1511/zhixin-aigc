# 智心AIGC检测系统 - 云端部署指南

## 📋 部署方式选择

### 方式一：Docker部署（推荐）
适合：所有云平台（阿里云、腾讯云、AWS、Azure等）

### 方式二：手动部署
适合：已有Python/Node环境的云服务器

---

## 🐳 Docker部署（推荐）

### 1. 准备工作

**服务器要求：**
- CPU: 2核+
- 内存: 4GB+
- 磁盘: 20GB+
- 系统: Ubuntu 20.04+ / CentOS 7+ / Debian 10+

**安装Docker：**
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 上传项目

```bash
# 方式1：使用git克隆
git clone <你的仓库地址> zhixin-aigc
cd zhixin-aigc

# 方式2：使用scp上传
scp -r ./zhixin-aigc root@你的服务器IP:/opt/
ssh root@你的服务器IP
cd /opt/zhixin-aigc
```

### 3. 执行部署

```bash
# 添加执行权限
chmod +x deploy.sh

# 部署
./deploy.sh

# 查看日志
docker-compose logs -f
```

### 4. 访问服务

- **前端页面**: http://服务器IP
- **后端API**: http://服务器IP:8000
- **API文档**: http://服务器IP:8000/docs

---

## ☁️ 主流云平台部署

### 阿里云 ECS

1. **创建实例**
   - 选择：2核4G 或更高
   - 镜像：Ubuntu 22.04 LTS
   - 安全组：开放 80, 8000 端口

2. **连接服务器**
   ```bash
   ssh root@你的ECS公网IP
   ```

3. **执行Docker部署**（同上）

4. **配置域名**（可选）
   - 购买域名并解析到ECS IP
   - 申请SSL证书
   - 配置Nginx反向代理

### 腾讯云 CVM

步骤与阿里云类似，安全组配置开放相应端口即可。

### Vercel + Render（免费方案）

**前端部署到Vercel：**
```bash
# 安装Vercel CLI
npm i -g vercel

# 在frontend目录执行
cd frontend
vercel --prod
```

**后端部署到Render：**
1. 注册 [render.com](https://render.com)
2. 创建Web Service
3. 选择Docker部署
4. 上传backend代码

---

## 🔧 手动部署

### 后端部署

```bash
# 1. 安装Python 3.11
sudo apt update
sudo apt install python3.11 python3.11-pip

# 2. 安装依赖
cd backend
pip3 install -r requirements.txt

# 3. 安装Playwright
playwright install chromium
playwright install-deps chromium

# 4. 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 前端部署

```bash
# 1. 安装Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# 2. 构建
cd frontend
npm install
npm run build

# 3. 安装Nginx
sudo apt install nginx

# 4. 复制构建产物
sudo cp -r dist/* /var/www/html/
sudo cp nginx.conf /etc/nginx/sites-available/default

# 5. 重启Nginx
sudo systemctl restart nginx
```

---

## 🔒 安全配置

### 1. 配置HTTPS（Let's Encrypt）

```bash
# 安装Certbot
sudo apt install certbot python3-certbot-nginx

# 申请证书
sudo certbot --nginx -d yourdomain.com

# 自动续期
sudo certbot renew --dry-run
```

### 2. 配置防火墙

```bash
# Ubuntu/Debian (UFW)
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# CentOS (Firewalld)
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

### 3. 配置Nginx反向代理（生产环境）

创建 `/etc/nginx/sites-available/zhixin`：

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # 前端
    location / {
        root /var/www/html;
        try_files $uri $uri/ /index.html;
    }

    # 后端API
    location /api/ {
        proxy_pass http://localhost:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 报告文件
    location /reports/ {
        proxy_pass http://localhost:8000/reports/;
    }
}
```

---

## 📊 监控与维护

### 查看日志

```bash
# Docker方式
docker-compose logs -f backend
docker-compose logs -f frontend

# 手动方式
sudo journalctl -u nginx -f
```

### 备份数据

```bash
# 备份上传的文件和报告
tar -czvf backup-$(date +%Y%m%d).tar.gz backend/uploads backend/reports

# 定时备份（crontab）
0 2 * * * cd /opt/zhixin-aigc && tar -czvf backups/backup-$(date +\%Y\%m\%d).tar.gz backend/uploads backend/reports
```

### 更新部署

```bash
# 拉取最新代码
git pull

# 重新构建
docker-compose down
docker-compose up --build -d
```

---

## 💰 成本估算

| 云平台 | 配置 | 月费用 |
|--------|------|--------|
| 阿里云 ECS | 2核4G | ~100元 |
| 腾讯云 CVM | 2核4G | ~100元 |
| AWS EC2 | t3.medium | ~30美元 |
| Vercel + Render | 免费额度 | 免费 |

---

## 🆘 常见问题

### Q1: Playwright在Docker中启动失败？
确保Dockerfile中安装了所有系统依赖，或尝试使用playwright的官方Docker镜像。

### Q2: 前端无法连接后端？
检查Nginx配置中的proxy_pass是否正确，以及CORS配置。

### Q3: PDF生成失败？
检查Playwright浏览器是否正确安装，以及是否有足够的内存。

### Q4: 上传文件大小限制？
修改Nginx配置中的 `client_max_body_size 20M;`

---

## 📞 技术支持

如有问题，请检查：
1. Docker日志: `docker-compose logs`
2. 服务状态: `docker-compose ps`
3. 端口占用: `netstat -tlnp`
