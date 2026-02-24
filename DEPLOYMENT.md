# 错题本系统 - 部署文档

## 最后更新
2026-02-23

## 部署环境
- 操作系统：macOS (Darwin 25.2.0)
- Python版本：3.13
- Node.js版本：已安装
- MySQL版本：9.6.0

## 部署步骤

### 1. 数据库安装与配置 ✅
- 使用Homebrew安装MySQL 9.6.0
- 启动MySQL服务
- 创建数据库 `mistake_notebook`

### 2. 后端部署 ✅
- 安装Python依赖（FastAPI, SQLAlchemy, PyMySQL, OpenAI等）
- 配置环境变量（.env文件）
- 修复bcrypt兼容性问题（从passlib切换到直接使用bcrypt）
- 初始化数据库表结构
- 创建初始用户：xuran / 123456
- 启动后端服务（运行在 http://0.0.0.0:8000）

### 3. 前端部署 ✅
- 安装npm依赖（Vue3, Element Plus等）
- 修复图片上传表单验证问题
- 启动前端开发服务器（运行在 http://localhost:3000）

## 功能测试

### API测试结果

#### 1. 健康检查 ✅
```bash
curl http://127.0.0.1:8000/health
# 响应: {"status":"ok"}
```

#### 2. 用户登录 ✅
```bash
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"xuran","password":"123456"}'
# 响应: {"access_token":"...","token_type":"bearer"}
```

#### 3. 获取科目列表 ✅
```bash
curl http://127.0.0.1:8000/api/subjects
# 响应: 11个科目（语文、数学、英语、物理、化学、生物、历史、地理、政治、信息技术、体育）
```

## 系统访问信息

### 前端访问
- URL: http://localhost:3000
- 默认账号：xuran
- 默认密码：123456

### 后端API
- URL: http://localhost:8000
- API文档: http://localhost:8000/docs

### 数据库
- 主机：localhost
- 端口：3306
- 数据库名：mistake_notebook
- 用户：root
- 密码：无

## 已实现功能

### 后端功能
✅ 用户认证系统（JWT）
✅ 错题管理API
✅ 图片上传功能
✅ OCR识别接口（智谱GLM-4V视觉模型）
✅ AI分析接口（智谱GLM-4.6v）
✅ 重做功能
✅ 练习题生成
✅ 知识薄弱点分析
✅ 统计报表

### 前端功能
✅ 登录页面
✅ 首页仪表盘
✅ 错题列表
✅ 添加错题（已修复图片上传验证问题）
✅ 错题详情
✅ 知识薄弱点
✅ 统计报表

## AI模型配置

### 智谱GLM配置（OpenAI兼容模式）
系统已配置使用智谱GLM模型，通过OpenAI兼容接口调用。

编辑 `/Users/sofali/mistake_notebook/backend/.env` 文件：
```env
# AI模型配置 (智谱GLM - OpenAI兼容模式)
AI_API_KEY=your_zhipu_api_key_here
AI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
AI_MODEL=glm-4.6v
```

**模型说明：**
- OCR识别：使用 `glm-4v` 视觉模型
- AI分析：使用 `glm-4.6v` 或 `glm-4-flash` 模型
- 接口模式：OpenAI兼容模式，便于切换其他模型

**获取API密钥：**
1. 访问 https://open.bigmodel.cn/
2. 注册并登录智谱AI开放平台
3. 创建API密钥
4. 将密钥填入 `.env` 文件的 `AI_API_KEY` 字段

### 服务管理

**停止服务：**
```bash
# 停止后端
lsof -ti:8000 | xargs kill -9

# 停止前端
lsof -ti:3000 | xargs kill -9

# 停止MySQL
brew services stop mysql
```

**启动服务：**
```bash
# 启动MySQL
brew services start mysql

# 启动后端
cd /Users/sofali/mistake_notebook/backend
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &

# 启动前端
cd /Users/sofali/mistake_notebook/frontend
npm run dev
```

**查看后端日志：**
```bash
tail -f /Users/sofali/mistake_notebook/backend/backend.log
```

## 问题排查

### 日志系统

系统使用分层日志记录，所有日志文件位于 `backend/logs/` 目录：

**日志文件说明：**
- `app.log` - 应用主日志，记录所有INFO级别以上的日志
- `error.log` - 错误日志，只记录ERROR级别的日志
- `access.log` - 访问日志，记录所有HTTP请求
- `ai.log` - AI调用日志，记录OCR识别、错题分析等AI操作

**日志轮转：**
- 每个日志文件最大10MB
- 保留最近5个备份文件
- 自动压缩旧日志

### 查看日志

**实时监控后端日志：**
```bash
# 查看应用主日志
tail -f backend/logs/app.log

# 查看最近100行日志
tail -100 backend/logs/app.log

# 只查看错误日志
tail -f backend/logs/error.log

# 查看访问日志
tail -f backend/logs/access.log

# 查看AI调用日志
tail -f backend/logs/ai.log

# 只查看AI相关日志（从主日志）
tail -f backend/logs/app.log | grep "AI\|OCR"

# 查看特定时间段的日志
grep "2026-02-23" backend/logs/app.log

# 查看特定用户的访问日志
grep "user:1" backend/logs/access.log

# 查看慢请求（超过1秒）
grep -E "[1-9]\.[0-9]{3}s" backend/logs/access.log
```

**检查服务状态：**
```bash
# 检查后端进程
ps aux | grep uvicorn

# 检查端口占用
lsof -i :8000
lsof -i :3000

# 检查MySQL服务
brew services list | grep mysql
```

### 常见问题

#### 1. 数据库连接失败

**症状：**
- 后端启动失败
- 日志显示 "Can't connect to MySQL server"

**排查步骤：**
```bash
# 1. 检查MySQL服务是否运行
brew services list | grep mysql

# 2. 尝试手动连接数据库
mysql -u root -p mistake_notebook

# 3. 检查数据库配置
cat backend/.env | grep DATABASE_URL

# 4. 查看详细错误日志
tail -50 backend/logs/error.log

# 5. 查看AI调用日志
tail -50 backend/logs/ai.log | grep -i "database\|mysql"
```

**解决方案：**
- 启动MySQL服务：`brew services start mysql`
- 检查数据库名称、用户名、密码是否正确
- 确认数据库已创建：`CREATE DATABASE mistake_notebook;`

#### 2. AI调用失败

**症状：**
- OCR识别失败
- AI分析返回空结果
- 日志显示 "AI调用失败"

**排查步骤：**
```bash
# 1. 检查API密钥配置
cat backend/.env | grep AI_API_KEY

# 2. 查看AI调用错误日志
tail -100 backend/logs/ai.log | grep -i "error\|failed"

# 也可以查看错误日志文件
tail -50 backend/logs/error.log | grep -i "ai\|ocr"

# 3. 测试API连接
curl -X POST https://open.bigmodel.cn/api/paas/v4/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-4-flash","messages":[{"role":"user","content":"test"}]}'
```

**解决方案：**
- 检查API密钥是否正确
- 确认API额度是否充足
- 检查网络连接是否正常
- 查看智谱AI控制台的调用记录

#### 3. 图片上传失败

**症状：**
- 前端提示上传失败
- 图片无法显示

**排查步骤：**
```bash
# 1. 检查uploads目录权限
ls -la backend/uploads

# 2. 检查磁盘空间
df -h

# 3. 查看上传相关日志
tail -100 backend/logs/app.log | grep -i "upload\|image"

# 也可以查看访问日志中的上传请求
grep "POST.*mistakes" backend/logs/access.log | tail -20

# 4. 检查文件大小限制
cat backend/app/config.py | grep MAX_UPLOAD_SIZE
```

**解决方案：**
- 创建uploads目录：`mkdir -p backend/uploads`
- 设置目录权限：`chmod 755 backend/uploads`
- 检查文件大小是否超过10MB限制
- 确认文件格式是否支持（jpg, jpeg, png, gif）

#### 4. 前端无法访问后端

**症状：**
- 前端显示网络错误
- API请求失败

**排查步骤：**
```bash
# 1. 检查后端是否运行
curl http://localhost:8000/health

# 2. 检查CORS配置
curl -I http://localhost:8000/api/subjects

# 3. 查看网络请求日志
# 在浏览器开发者工具的Network标签中查看

# 4. 检查防火墙设置
sudo pfctl -s rules | grep 8000
```

**解决方案：**
- 确认后端服务正常运行
- 检查前端API配置（src/api/index.js）
- 确认CORS配置正确
- 检查防火墙是否阻止了端口

#### 5. 服务启动后立即退出

**症状：**
- 启动命令执行后服务立即停止
- 无法访问服务

**排查步骤：**
```bash
# 1. 前台运行查看错误
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 2. 查看Python导入错误
python -c "from app.main import app"

# 3. 检查依赖是否完整
pip list | grep -E "fastapi|sqlalchemy|openai"

# 4. 查看完整错误堆栈
tail -200 backend/logs/error.log
```

**解决方案：**
- 重新安装依赖：`pip install -r requirements.txt`
- 检查Python版本是否兼容
- 修复代码语法错误
- 确认所有配置文件存在

#### 6. 数据库表不存在

**症状：**
- 日志显示 "Table doesn't exist"
- API返回500错误

**排查步骤：**
```bash
# 1. 检查数据库表
mysql -u root mistake_notebook -e "SHOW TABLES;"

# 2. 查看表结构
mysql -u root mistake_notebook -e "DESCRIBE users;"

# 3. 检查初始化脚本
cat backend/init_db.py
```

**解决方案：**
```bash
# 重新初始化数据库
cd backend
python init_db.py
```

### 性能监控

**监控后端性能：**
```bash
# 查看进程资源占用
ps aux | grep uvicorn

# 查看内存使用
top -pid $(lsof -ti:8000)

# 查看请求响应时间（从访问日志）
tail -f backend/logs/access.log

# 统计平均响应时间
awk '{print $(NF-1)}' backend/logs/access.log | grep -o '[0-9.]*s' | sed 's/s//' | awk '{sum+=$1; count++} END {print "平均响应时间:", sum/count, "秒"}'

# 查看慢请求（超过2秒）
grep -E "[2-9]\.[0-9]{3}s|[0-9]{2,}\.[0-9]{3}s" backend/logs/access.log

# 统计API调用次数
awk '{print $6, $7}' backend/logs/access.log | sort | uniq -c | sort -rn | head -10
```

**监控数据库性能：**
```bash
# 连接MySQL查看慢查询
mysql -u root mistake_notebook

# 在MySQL中执行
SHOW PROCESSLIST;
SHOW STATUS LIKE 'Threads_connected';
```

### 日志级别调整

如需更详细的日志，可以修改日志级别：

**临时调整（重启后失效）：**
```python
# 在 backend/app/logger.py 中修改
root_logger.setLevel(logging.DEBUG)  # 改为DEBUG级别
```

**查看DEBUG级别日志：**
```bash
# DEBUG日志会包含更详细的信息，如AI API调用的详细参数
tail -f backend/logs/app.log | grep DEBUG
```

**日志级别说明：**
- `DEBUG` - 详细的调试信息（包括AI API参数、数据库查询等）
- `INFO` - 一般信息（默认级别，记录正常操作）
- `WARNING` - 警告信息（潜在问题）
- `ERROR` - 错误信息（需要关注的问题）
- `CRITICAL` - 严重错误（系统级问题）

### 日志分析示例

**分析AI调用性能：**
```bash
# 统计OCR识别平均耗时
grep "OCR识别成功" backend/logs/ai.log | grep -o "耗时: [0-9.]*s" | sed 's/耗时: //;s/s//' | awk '{sum+=$1; count++} END {print "OCR平均耗时:", sum/count, "秒"}'

# 查看失败的AI调用
grep "失败" backend/logs/ai.log | tail -20

# 统计各类AI操作的数量
grep -E "开始(OCR|分析|生成|判断)" backend/logs/ai.log | awk '{print $NF}' | sort | uniq -c
```

**分析用户访问模式：**
```bash
# 统计每个用户的请求数
grep "user:" backend/logs/access.log | awk '{print $4}' | sort | uniq -c | sort -rn

# 查看最常访问的API
awk '{print $6, $7}' backend/logs/access.log | sort | uniq -c | sort -rn | head -10

# 统计错误请求
grep "status:5" backend/logs/access.log | wc -l
```

### 备份与恢复

**备份数据库：**
```bash
mysqldump -u root mistake_notebook > backup_$(date +%Y%m%d).sql
```

**恢复数据库：**
```bash
mysql -u root mistake_notebook < backup_20260223.sql
```

**备份上传的图片：**
```bash
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz backend/uploads/
```

**备份日志文件：**
```bash
tar -czf logs_backup_$(date +%Y%m%d).tar.gz backend/logs/
```

**清理旧日志（保留最近7天）：**
```bash
find backend/logs/ -name "*.log.*" -mtime +7 -delete
```

## 技术栈

### 后端
- FastAPI 0.109+
- SQLAlchemy 2.0+
- PyMySQL 1.1+
- OpenAI SDK 1.12+ (用于智谱GLM兼容调用)
- Python-Jose (JWT认证)
- Passlib + Bcrypt (密码加密)

### 前端
- Vue 3
- Element Plus
- Vue Router
- Axios

### 数据库
- MySQL 9.6.0

## 已修复问题

1. **AI模型迁移** ✅
   - 从MiniMax迁移到智谱GLM
   - 使用OpenAI兼容模式，便于后续切换模型
   - 支持自定义配置

2. **图片上传验证问题** ✅
   - 修复了添加错题时，上传图片后仍提示"请上传图片"的bug
   - 移除了表单验证规则中不存在的 `images` 字段
   - 保留手动检查 `fileList` 的逻辑

3. **npm安全警告**
   - 状态：2个中等严重性漏洞
   - 影响：开发环境，不影响功能
   - 解决：可运行 `npm audit fix` 修复

## 下一步建议

1. **配置智谱GLM API** ✅
   - 已配置API密钥
   - 模型已切换到 glm-4.6v

2. **功能测试**
   - 访问 http://localhost:3000
   - 使用 xuran/123456 登录
   - 测试错题录入、OCR识别、AI分析等功能

3. **生产部署准备**
   - 修改JWT密钥为随机字符串
   - 配置HTTPS
   - 设置Nginx反向代理
   - 配置数据库备份
   - 设置日志轮转

## 部署成功 ✅

系统已成功部署并通过基础功能测试。前后端服务正常运行，数据库连接正常，API接口响应正常。AI模型已配置为智谱GLM，支持OpenAI兼容模式调用。
