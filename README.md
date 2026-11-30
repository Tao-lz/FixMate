# FixMate

**FixMate** 是面向设备售后工程师的全栈知识问答与故障排查平台。用户可以按
设备型号、固件版本和手册版本管理售后资料，通过 Hybrid RAG 查询故障码、
安全须知、维修步骤和备件信息，并追溯到具体文档。

> 查手册、排故障、追溯依据。

## 功能

- 用户注册、登录和 JWT 身份认证
- 设备资料库创建、编辑和删除
- PDF、DOCX、TXT、Markdown 文档上传
- 10MB 文件大小限制
- BGE 向量检索、BM25 关键词检索和 RRF 混合召回
- 设备型号、固件版本、手册版本和售后资料分类
- DeepSeek RAG 问答
- SSE 流式回答
- 回答来源引用
- 回答反馈和待改进问题沉淀
- 对话创建、改名、删除和历史记录
- 响应式 Vue 3 管理界面

## 技术栈

### 前端

- Vue 3 + TypeScript
- Vite
- Element Plus
- Pinia
- Vue Router
- Axios

### 后端

- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- JWT
- pwdlib + Argon2

### RAG

- LangChain
- Chroma
- `BAAI/bge-small-zh-v1.5`
- BM25 + RRF 混合检索
- DeepSeek `deepseek-chat`

## 项目结构

```text
FixMate/
├─ backend/
│  ├─ app/
│  │  ├─ models/          # SQLAlchemy 数据模型
│  │  ├─ rag/             # 向量存储、DeepSeek 和 RAG 链
│  │  ├─ routers/         # FastAPI 路由
│  │  ├─ schemas/         # Pydantic 数据结构
│  │  ├─ services/        # 业务逻辑
│  │  ├─ utils/           # 安全、文档解析等工具
│  │  ├─ main.py          # FastAPI 应用入口
│  │  └─ settings.py      # 环境配置
│  ├─ .env.example        # 后端环境变量示例
│  ├─ requirements.txt
│  └─ run.py
├─ frontend/
│  ├─ src/
│  │  ├─ api/             # HTTP 和 SSE 请求
│  │  ├─ components/      # 页面组件
│  │  ├─ router/          # 前端路由
│  │  ├─ stores/          # Pinia 状态管理
│  │  └─ type/            # TypeScript 类型
│  └─ package.json
└─ README.md
```

## 环境要求

| 依赖 | 建议版本 | 已验证版本 |
| --- | --- | --- |
| Python | 3.11 或更高 | 3.13.2 |
| Node.js | 20.19+、22.12+ 或更高 | 24.15.0 |
| npm | 10 或更高 | 11.12.1 |

还需要一个可用的 DeepSeek API Key。首次上传文档时会下载中文嵌入模型，
需要能够访问配置的 Hugging Face 镜像，并预留足够的磁盘空间。

## 本地开发

以下命令均从项目根目录开始执行。

### 1. 配置后端

进入后端目录并创建虚拟环境：

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

如果 PowerShell 阻止激活脚本，可以仅对当前终端放开限制：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

macOS 或 Linux 使用：

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

复制环境变量模板：

```powershell
Copy-Item .env.example .env
```

macOS 或 Linux：

```bash
cp .env.example .env
```

编辑 `backend/.env`：

```dotenv
DATABASE_URL=sqlite:///./app.db
DEEPSEEK_API_KEY=sk-your-deepseek-api-key
JWT_SECRET_KEY=replace-with-a-random-secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
UPLOAD_DIR=./uploads
HF_ENDPOINT=https://hf-mirror.com
HF_HUB_DISABLE_XET=true
```

可以用 Python 生成随机 JWT 密钥：

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

环境变量说明：

| 变量 | 作用 |
| --- | --- |
| `DATABASE_URL` | SQLite 数据库连接地址 |
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 |
| `JWT_SECRET_KEY` | JWT 签名密钥，生产环境必须随机生成 |
| `JWT_ALGORITHM` | JWT 签名算法，默认 `HS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Access Token 有效分钟数 |
| `UPLOAD_DIR` | 原始文档和 Chroma 数据的保存目录 |
| `HF_ENDPOINT` | Hugging Face 模型下载镜像 |
| `HF_HUB_DISABLE_XET` | 禁用 Xet 下载，避免部分网络环境出现 401 |
| `RETRIEVAL_STRATEGY` | `hybrid` 或 `dense`，默认使用混合检索 |
| `RETRIEVAL_CANDIDATE_K` | Dense 和 BM25 每路候选数，默认 20 |
| `RRF_K` | RRF 排名平滑常数，默认 60 |
| `QUERY_REWRITE_ENABLED` | 是否启用多轮追问改写，当前默认关闭 |
| `CHUNK_SIZE_TOKENS` | BGE token 分块大小，默认 400 |
| `CHUNK_OVERLAP_TOKENS` | token 重叠大小，默认 60 |

不要把 `backend/.env` 提交到 Git。

### 2. 启动后端

确保当前目录为 `backend` 且虚拟环境已激活：

```powershell
python run.py
```

也可以直接使用 Uvicorn：

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

启动后可访问：

- API 根地址：<http://localhost:8000>
- Swagger 文档：<http://localhost:8000/docs>
- OpenAPI JSON：<http://localhost:8000/openapi.json>

数据库表会在首次启动时自动创建。

### 3. 启动前端

新开一个终端：

```powershell
cd frontend
npm install
npm run dev
```

浏览器访问终端显示的地址，通常为：

```text
http://localhost:5173
```

当前开发版的后端地址配置在 `frontend/src/api/index.ts`：

```typescript
baseURL: 'http://localhost:8000/api/v1'
```

如果后端使用其他域名或端口，需要在构建前修改该地址。

## 首次运行说明

1. 打开前端注册用户并登录。
2. 创建设备售后资料库，填写设备型号、固件版本和手册版本。
3. 上传 PDF、DOCX、TXT 或 Markdown 售后资料并选择资料类型。
4. 首次上传会下载 `BAAI/bge-small-zh-v1.5`，耗时取决于网络。
5. 文档状态变为 `vectorized` 后创建故障排查会话。
6. 选择对应设备资料库并发送问题。

DeepSeek API Key 缺失时，登录和知识库管理仍可使用，但 RAG 回答会失败。

## 构建前端

```powershell
cd frontend
npm run build
```

构建产物位于 `frontend/dist`。本地检查生产构建：

```powershell
npm run preview
```

## Linux 生产部署示例

下面示例使用 Uvicorn、systemd 和 Nginx。路径和域名需要替换为实际值。

### 1. 运行后端

当前项目使用 SQLite 和本地 Chroma，建议只启动一个 Uvicorn Worker：

```bash
cd /opt/fixmate/backend
source venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

systemd 服务示例 `/etc/systemd/system/fixmate.service`：

```ini
[Unit]
Description=FixMate Equipment Service Knowledge API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/fixmate/backend
ExecStart=/opt/fixmate/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

加载并启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now fixmate
sudo systemctl status fixmate
```

### 2. 构建前端

同域名反向代理部署时，建议先把 `frontend/src/api/index.ts` 中的地址改为：

```typescript
baseURL: '/api/v1'
```

然后构建：

```bash
cd /opt/fixmate/frontend
npm install
npm run build
```

### 3. 配置 Nginx

```nginx
server {
    listen 80;
    server_name example.com;

    root /opt/fixmate/frontend/dist;
    index index.html;

    client_max_body_size 12m;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # SSE 流式回答需要关闭代理缓冲。
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 300s;
    }
}
```

检查并重载 Nginx：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

生产环境还应配置 HTTPS，并将后端 CORS 白名单限制为实际前端域名。

## 数据持久化与备份

默认需要备份以下内容：

```text
backend/app.db
backend/uploads/
```

其中：

- `app.db` 保存用户、知识库、文档记录、对话和消息。
- `uploads/` 保存上传文件。
- `uploads/vector_store/` 保存 Chroma 向量数据。

数据库和向量目录应同时备份，避免记录与向量不一致。恢复时保持原目录结构，
并确保运行后端的系统用户拥有读写权限。

## 验证

检查后端：

```powershell
Invoke-RestMethod http://localhost:8000/
```

预期返回：

```json
{
  "message": "FixMate API is running",
  "service": "FixMate",
  "version": "1.0.0"
}
```

后端自动化测试：

```powershell
cd backend
pip install -r requirements-dev.txt
pytest
```

检查前端类型和生产构建：

```powershell
cd frontend
npm run build
```

完整验收流程：

1. 注册并登录。
2. 创建设备资料库并填写型号/版本。
3. 上传测试资料并等待状态变为 `vectorized`。
4. 创建故障排查会话并发送设备问题。
5. 确认回答逐步显示且包含来源。
6. 刷新页面，确认历史消息仍然存在。
7. 验证知识库、文档和对话的编辑与删除。

## 常见问题

### 模型下载超时

确认 `.env` 包含：

```dotenv
HF_ENDPOINT=https://hf-mirror.com
HF_HUB_DISABLE_XET=true
```

首次下载模型时请保持后端运行，不要重复提交上传请求。

### 登录返回 401

Token 默认 30 分钟过期。重新登录后再请求受保护接口。

### 前端无法连接后端

检查：

- 后端是否监听 `8000` 端口。
- `frontend/src/api/index.ts` 中的 `baseURL` 是否正确。
- 浏览器请求地址是否使用了正确的协议、域名和端口。
- 生产环境 Nginx 是否正确代理 `/api/`。

### 文档上传失败

确认：

- 文件格式为 PDF、DOCX、TXT 或 Markdown。
- 文件大小不超过 10MB。
- `UPLOAD_DIR` 可写。
- Hugging Face 模型已成功下载。

### 端口被占用

Windows PowerShell：

```powershell
Get-NetTCPConnection -LocalPort 8000,5173 -State Listen
```

Linux：

```bash
ss -ltnp | grep -E ':8000|:5173'
```

## 安全说明

- 不要提交 `.env`、数据库、上传文件和向量数据。
- 生产环境必须更换随机 `JWT_SECRET_KEY`。
- 生产环境应限制 CORS 来源，不能继续允许任意来源。
- 使用 HTTPS 保护 Token 和文档内容。
- 当前 SQLite 适合学习和单机部署；多实例部署应迁移到 PostgreSQL，
  并同步调整数据库连接配置和迁移方案。
