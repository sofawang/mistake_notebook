# 错题本系统

一个基于 FastAPI + Vue3 + MySQL 的智能错题管理系统，支持图片上传、OCR识别、AI分析等功能。

## 功能特性

### 核心功能
- ✅ 用户登录及资料管理（年级信息）
- ✅ 按科目整理与收录错题
- ✅ 拍照上传错题，自动OCR识别
- ✅ AI自动分析知识点、章节、题型
- ✅ AI生成正确答案和错因分析
- ✅ 错题三状态管理（待订正、待巩固、已巩固）
- ✅ 重做功能（拍照上传答案，AI判断正确性）
- ✅ AI生成相似练习题
- ✅ 知识薄弱点分析与展示
- ✅ 统计报表（按科目、知识点）
- ✅ 支持批量上传多张图片

### 技术栈

**后端**
- Python 3.13
- FastAPI - 现代化的Web框架
- SQLAlchemy 2.0+ - ORM
- MySQL 9.6 - 数据库
- 智谱GLM (OpenAI兼容模式) - OCR识别和AI分析
- JWT - 身份认证

**前端**
- Vue 3 - 渐进式框架
- Vite - 构建工具
- Element Plus - UI组件库
- Vue Router - 路由管理
- Axios - HTTP客户端

## 项目结构

```
mistake_notebook/
├── backend/                    # 后端项目
│   ├── app/
│   │   ├── api/               # API路由
│   │   │   ├── auth.py        # 认证
│   │   │   ├── mistakes.py    # 错题管理
│   │   │   ├── practice.py    # 练习与重做
│   │   │   └── statistics.py  # 统计报表
│   │   ├── middleware/        # 中间件
│   │   │   └── logging.py     # 日志中间件
│   │   ├── models.py          # 数据库模型
│   │   ├── schemas/           # Pydantic模型
│   │   ├── services/          # 业务逻辑
│   │   │   ├── ai_service.py  # AI服务（智谱GLM）
│   │   │   └── image_service.py # 图片处理
│   │   ├── utils/             # 工具函数
│   │   ├── config.py          # 配置
│   │   ├── database.py        # 数据库连接
│   │   ├── logger.py          # 日志配置
│   │   └── main.py            # 应用入口
│   ├── logs/                  # 日志目录
│   │   ├── app.log           # 应用日志
│   │   ├── error.log         # 错误日志
│   │   ├── access.log        # 访问日志
│   │   └── ai.log            # AI调用日志
│   ├── uploads/               # 图片存储
│   ├── requirements.txt       # Python依赖
│   ├── init_db.py            # 数据库初始化
│   ├── backend.log           # uvicorn日志
│   └── .env                  # 环境变量
├── frontend/                  # 前端项目
│   ├── src/
│   │   ├── api/              # API封装
│   │   ├── components/       # 组件
│   │   ├── router/           # 路由
│   │   ├── views/            # 页面
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
├── README.md                 # 项目说明
└── DEPLOYMENT.md            # 部署文档
```

## 快速开始

### 1. 环境准备

- Python 3.8+
- Node.js 16+
- MySQL 5.7+
- 智谱AI API账号

### 2. 数据库配置

创建MySQL数据库：

```sql
CREATE DATABASE mistake_notebook CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 后端配置

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 编辑 .env 文件，配置数据库和智谱GLM API
# DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/mistake_notebook
# AI_API_KEY=your_zhipu_api_key
# AI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
# AI_MODEL=glm-4.6v

# 初始化数据库
python init_db.py

# 启动后端服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

后端服务将运行在 http://localhost:8000

### 4. 前端配置

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将运行在 http://localhost:3000

### 5. 访问系统

打开浏览器访问 http://localhost:3000

默认账号：
- 用户名：xuran
- 密码：123456
- 年级：7年级下学期

## API文档

启动后端服务后，访问 http://localhost:8000/docs 查看完整的API文档。

### 主要接口

**认证**
- POST /api/auth/login - 用户登录
- GET /api/auth/me - 获取当前用户信息

**错题管理**
- POST /api/mistakes - 创建错题（上传图片）
- GET /api/mistakes - 获取错题列表
- GET /api/mistakes/{id} - 获取错题详情
- PUT /api/mistakes/{id} - 更新错题
- DELETE /api/mistakes/{id} - 删除错题

**练习与重做**
- POST /api/mistakes/{id}/redo - 重做错题
- POST /api/mistakes/{id}/generate-practice - 生成练习题
- POST /api/practice/{id}/submit - 提交练习答案

**统计报表**
- GET /api/statistics/overview - 总体统计
- GET /api/statistics/by-subject - 按科目统计
- GET /api/weak-points - 获取知识薄弱点

## 使用流程

### 1. 添加错题
1. 点击"添加错题"
2. 选择科目
3. 上传错题图片（支持多张）
4. 可选填写来源和日期
5. 提交后系统自动OCR识别和AI分析

### 2. 查看错题
1. 在错题列表中查看所有错题
2. 可按科目、状态筛选
3. 点击"查看"进入详情页
4. 查看AI分析的知识点、正确答案、错因分析

### 3. 重做错题
1. 在错题详情页点击"重做"
2. 上传答案图片
3. AI自动判断正确性
4. 正确后状态变为"待巩固"

### 4. 练习巩固
1. 待巩固状态后，点击"生成练习题"
2. AI生成3道相似题目
3. 上传答案图片
4. 全部正确后状态变为"已巩固"

### 5. 查看薄弱点
1. 进入"知识薄弱点"页面
2. 查看各知识点的错题统计
3. 可查看相关错题或生成练习

### 6. 统计分析
1. 进入"统计报表"页面
2. 查看按科目、知识点的统计数据
3. 了解学习进度和薄弱环节

## 配置说明

### 智谱GLM API配置

需要在 `.env` 文件中配置：

```env
# AI模型配置 (智谱GLM - OpenAI兼容模式)
AI_API_KEY=your_zhipu_api_key_here
AI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
AI_MODEL=glm-4.6v
```

**获取API密钥：**
1. 访问 https://open.bigmodel.cn/
2. 注册并登录智谱AI开放平台
3. 创建API密钥
4. 将密钥填入 `.env` 文件的 `AI_API_KEY` 字段

**模型说明：**
- OCR识别：使用 `glm-4v` 视觉模型
- AI分析：使用 `glm-4.6v` 或 `glm-4-flash` 模型
- 接口模式：OpenAI兼容模式，便于切换其他模型

### 数据库配置

```env
DATABASE_URL=mysql+pymysql://用户名:密码@主机:端口/数据库名
```

### JWT密钥

生产环境请修改为随机字符串：

```env
SECRET_KEY=your-random-secret-key
```

## 开发说明

### 添加新功能

1. 后端：在 `app/api/` 下创建新的路由文件
2. 前端：在 `src/views/` 下创建新的页面组件
3. 在路由中注册新页面

### 数据库迁移

修改模型后需要重新初始化数据库：

```bash
python init_db.py
```

注意：这会删除所有数据，生产环境请使用 Alembic 进行迁移。

## 部署

详细部署说明请参考 [DEPLOYMENT.md](DEPLOYMENT.md)

### 后端部署

```bash
# 使用 uvicorn 后台运行
cd backend
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &
```

### 前端部署

```bash
# 构建生产版本
cd frontend
npm run build

# 将 dist 目录部署到 Nginx 或其他静态服务器
```

### Nginx配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 图片访问
    location /uploads {
        proxy_pass http://localhost:8000;
    }
}
```

## 服务管理

### 启动服务

```bash
# 启动MySQL
brew services start mysql

# 启动后端
cd backend
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &

# 启动前端
cd frontend
npm run dev
```

### 停止服务

```bash
# 停止后端
lsof -ti:8000 | xargs kill -9

# 停止前端
lsof -ti:3000 | xargs kill -9

# 停止MySQL
brew services stop mysql
```

### 查看日志

```bash
# 查看应用日志
tail -f backend/logs/app.log

# 查看错误日志
tail -f backend/logs/error.log

# 查看访问日志
tail -f backend/logs/access.log

# 查看AI调用日志
tail -f backend/logs/ai.log

# 实时监控错误
tail -f backend/logs/error.log
```

## 故障排查

详细的故障排查方法请参考 [DEPLOYMENT.md](DEPLOYMENT.md) 中的"问题排查"章节。

常见问题：
1. **数据库连接失败** - 检查MySQL服务是否启动，数据库配置是否正确
2. **AI调用失败** - 检查API密钥是否正确，查看后端日志
3. **图片上传失败** - 检查uploads目录权限，查看文件大小限制
4. **前端无法访问后端** - 检查CORS配置，确认后端服务正常运行

## 注意事项

1. 智谱GLM API调用需要消耗额度，请注意控制使用
2. 图片文件会占用存储空间，建议定期清理
3. 生产环境请修改默认密码和JWT密钥
4. 建议配置HTTPS保证数据安全
5. 定期备份数据库数据

## 更新日志

### v1.0.1 (2026-02-23)
- ✅ 添加完整的日志系统
- ✅ 分层日志记录（应用、错误、访问、AI）
- ✅ 日志轮转和自动备份
- ✅ 详细的请求/响应日志
- ✅ AI调用性能监控

### v1.0.0 (2026-02-23)
- ✅ 完成基础功能开发
- ✅ 从MiniMax迁移到智谱GLM
- ✅ 使用OpenAI兼容模式
- ✅ 修复图片上传表单验证问题
- ✅ 完善部署文档

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提Issue。
