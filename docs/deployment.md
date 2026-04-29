# 部署指南

---

## 方式一：本地开发部署（推荐用于开发和测试）

### 1. 环境要求

- Python 3.11 或更高版本
- Node.js 18+ 和 npm（用于构建 Web UI 前端）
- pip（Python 包管理器）
- 可选：Git（用于导入 Git 仓库作为知识源）

### 2. 克隆项目并安装

```bash
# 进入项目目录
cd ai-doc-generator

# 安装后端依赖（可编辑模式）
pip install -e .

# 如果需要本地嵌入模型（不调用 OpenAI Embedding API）
pip install -e ".[local-embeddings]"

# 如果需要开发/测试工具
pip install -e ".[dev]"

# 安装前端依赖
cd webui
npm install
cd ..
```

### 3. 配置 API Key

```bash
# 复制环境变量模板
cp config/.env.example .env

# 编辑 .env，填入你的 API Key
```

`.env` 文件内容示例：

```
# 使用 OpenAI
OPENAI_API_KEY=sk-your-openai-key

# 或使用 Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# 或使用 DeepSeek
DEEPSEEK_API_KEY=sk-your-deepseek-key

# 或使用阿里云通义千问
ALIBABA_API_KEY=sk-your-alibaba-key

# 或使用智谱 GLM
ZHIPU_API_KEY=your-zhipu-key

# 如果使用 Ollama（本地模型），不需要 API Key
# 如果使用自定义 OpenAI 兼容服务
CUSTOM_API_KEY=sk-your-custom-key
```

### 4. 配置 LLM 提供商

编辑 `config/default.yaml`，修改 LLM 配置：

```yaml
# 使用 OpenAI
llm:
  provider: "openai"
  model: "gpt-4o"

# 使用 Anthropic Claude
llm:
  provider: "anthropic"
  model: "claude-sonnet-4-20250514"

# 使用 DeepSeek
llm:
  provider: "deepseek"
  model: "deepseek-chat"

# 使用阿里云通义千问
llm:
  provider: "alibaba"
  model: "qwen-max"

# 使用智谱 GLM
llm:
  provider: "zhipu"
  model: "glm-4"

# 使用本地 Ollama
llm:
  provider: "ollama"
  model: "llama3"
  ollama:
    base_url: "http://localhost:11434"

# 使用自定义 OpenAI 兼容服务
llm:
  provider: "custom"
  model: "your-model-name"
  custom:
    base_url: "https://your-api-endpoint.com/v1"
    api_key_env: "CUSTOM_API_KEY"
```

也可以不改配置文件，通过环境变量或 CLI 参数覆盖：

```bash
# 环境变量
export AIDOCS_LLM__PROVIDER=deepseek
export AIDOCS_LLM__MODEL=deepseek-chat

# 或 CLI 参数
python -m ai_docgen generate "你的想法" --provider deepseek --model deepseek-chat
```

### 4.1 提示词模板目录结构

提示词模板位于 `config/prompts/`，目录结构：

```
config/prompts/
├── _global.yaml               ← 模型分组别名（gpt/claude/deepseek/qwen/glm）
├── default-zh.yaml           ← 所有 Agent 的默认中文模板
├── default-en.yaml           ← 所有 Agent 的默认英文模板
└── _optimized/               ← LLM 优化的提示词（按 Agent + 模型 + 语言组织）
    ├── requirement_analyzer/
    │   ├── deepseek-reasoner-zh.yaml
    │   └── deepseek-reasoner-en.yaml
    └── ...
```

模板按以下优先级解析：
1. `_optimized/{agent}/{model}-{lang}.yaml` — LLM 优化版本
2. `default-{lang}.yaml` 中的 agent 键 — 默认模板

每个 Agent 的模板在 `default-{lang}.yaml` 中按 agent 名组织：

```yaml
prompts:
  requirement_analyzer: |
    根据以下产品想法，撰写用户需求规格说明书（URS）...
  prd_generator: |
    根据以下信息撰写产品需求文档（PRD）...
  research_agent: |
    根据以下需求信息，进行技术调研...
```

### 4.2 项目持久化目录

项目数据默认存储在 `./data/projects` 目录，可通过 `config/default.yaml` 或环境变量覆盖：

```yaml
projects_dir: "./data/projects"
```

```bash
export AIDOCS_PROJECTS_DIR=/data/projects

# 启用提示词渲染缓存
export AIDOCS_PROMPTS__CACHE__ENABLED=true

# 启用 Anthropic Prompt Caching
export AIDOCS_PROMPTS__CACHE__ANTHROPIC__ENABLED=true

# 指定提示词模板目录
export AIDOCS_PROMPTS__TEMPLATES_DIR=config/prompts
```

### 5. 验证安装

```bash
# 查看系统配置
python -m ai_docgen info

# 测试 LLM 连接
python -m ai_docgen chat
# 输入一条消息，确认能收到回复后输入 quit 退出

# 运行测试
python -m pytest tests/ -v
```

### 6. 启动服务

**启动后端：**

```bash
uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000 --reload
```

**启动前端（另一个终端）：**

```bash
cd webui
npm run dev
```

浏览器打开 `http://localhost:5173` 即可使用 Web UI。前端开发服务器会自动将 API 请求代理到后端 8000 端口。

---

## 方式二：Docker 部署（推荐用于生产环境）

### 1. 环境要求

- Docker
- Docker Compose（通常随 Docker Desktop 一起安装）

### 2. 配置环境变量

```bash
# 创建 .env 文件
cp config/.env.example .env

# 编辑 .env，填入 API Key
```

### 3. 启动服务

```bash
# 构建并启动（包含前端构建）
docker compose up -d

# 查看日志
docker compose logs -f ai-docgen

# 查看运行状态
docker compose ps
```

Docker 构建包含三个阶段：
1. **Node 构建阶段**：安装前端依赖并构建 React SPA
2. **Python 构建阶段**：安装后端 Python 依赖
3. **运行阶段**：复制所有产物，启动 uvicorn 服务

前端静态文件自动挂载在 FastAPI 中，访问 `http://localhost:8000` 即可使用 Web UI。

### 4. 验证服务

```bash
# 健康检查
curl http://localhost:8000/api/health

# 查看 API 文档（Swagger UI）
# 浏览器打开 http://localhost:8000/docs

# 访问 Web UI
# 浏览器打开 http://localhost:8000
```

### 5. 语言配置

通过 API 的 `language` 参数或环境变量控制输出语言：

```bash
# 默认中文
export AIDOCS_LLM__PROVIDER=deepseek

# 通过 API 指定语言
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"idea": "做一个任务管理应用", "language": "en"}'
```

支持的语言值：
- `zh` — 中文（默认）
- `en` — 英文

---

### 6. 可选：启用本地 Ollama

如果你有 GPU 并想使用本地模型，取消 `docker-compose.yml` 中 Ollama 部分的注释：

```yaml
services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
```

然后拉取模型：

```bash
docker compose exec ollama ollama pull llama3
```

并将 LLM 配置改为：

```yaml
llm:
  provider: "ollama"
  model: "llama3"
  ollama:
    base_url: "http://ollama:11434"  # Docker 内部网络地址
```

---

## 方式三：Kubernetes 部署（适用于大规模团队）

### 1. 构建镜像

```bash
docker build -t your-registry/ai-docgen:latest .
docker push your-registry/ai-docgen:latest
```

### 2. Kubernetes 配置示例

```yaml
# ai-docgen-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-docgen
spec:
  replicas: 1
  selector:
    matchLabels:
      app: ai-docgen
  template:
    metadata:
      labels:
        app: ai-docgen
    spec:
      containers:
        - name: ai-docgen
          image: your-registry/ai-docgen:latest
          ports:
            - containerPort: 8000
          envFrom:
            - secretRef:
                name: ai-docgen-secrets
          volumeMounts:
            - name: data
              mountPath: /app/data
            - name: output
              mountPath: /app/output
          readinessProbe:
            httpGet:
              path: /api/health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 30
      volumes:
        - name: data
          persistentVolumeClaim:
            claimName: ai-docgen-data
        - name: output
          persistentVolumeClaim:
            claimName: ai-docgen-output
---
apiVersion: v1
kind: Service
metadata:
  name: ai-docgen
spec:
  selector:
    app: ai-docgen
  ports:
    - port: 80
      targetPort: 8000
  type: ClusterIP
---
apiVersion: v1
kind: Secret
metadata:
  name: ai-docgen-secrets
type: Opaque
stringData:
  OPENAI_API_KEY: "sk-your-key"
  AIDOCS_LLM__PROVIDER: "openai"
  AIDOCS_LLM__MODEL: "gpt-4o"
```

```bash
kubectl apply -f ai-docgen-deployment.yaml
```

---

## 常见问题

### Q: 安装 WeasyPrint 时报错

WeasyPrint 依赖系统级库。不同操作系统的安装方式：

```bash
# Ubuntu/Debian
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev libcairo2

# macOS
brew install pango gdk-pixbuf libffi

# Windows（通常 pip install weasyprint 即可，如失败参考官方文档）
```

### Q: ChromaDB 启动报错

确保 `./data/chroma` 目录存在且有写入权限：

```bash
mkdir -p data/chroma
chmod 755 data/chroma
```

### Q: 如何切换 LLM 提供商？

四种方式（优先级从高到低）：

1. CLI 参数：`--provider deepseek --model deepseek-chat`
2. 环境变量：`export AIDOCS_LLM__PROVIDER=deepseek`
3. 配置文件：编辑 `config/default.yaml` 中的 `llm.provider`
4. Web UI：在设置页面切换提供商和模型

### Q: 支持哪些 LLM 提供商？

| 提供商 | provider 值 | 说明 |
|--------|------------|------|
| OpenAI | `openai` | 官方 API |
| Anthropic | `anthropic` | Claude 系列 |
| DeepSeek | `deepseek` | OpenAI 兼容协议 |
| 阿里云 | `alibaba` | 通义千问，DashScope 兼容模式 |
| 智谱 | `zhipu` | GLM 系列 |
| Ollama | `ollama` | 本地模型，无需 API Key |
| 自定义 | `custom` | 任意 OpenAI 协议兼容服务 |

### Q: 如何导入已有项目文档？

```bash
# 导入本地目录
python -m ai_docgen ingest --source ./my-project-docs --type local

# 导入 Git 仓库
python -m ai_docgen ingest --source https://github.com/org/repo --type git

# 通过 API 导入
curl -X POST http://localhost:8000/api/knowledge/ingest \
  -H "Content-Type: application/json" \
  -d '{"source": "./docs", "type": "local"}'

# 或通过 Web UI 的知识库管理页面导入
```

### Q: 生成速度太慢怎么办？

- 使用更快的模型：`--model gpt-4o-mini` 或 `--model deepseek-chat`
- 使用本地 Ollama（避免网络延迟）
- 减少 `max_tokens`（在 config/default.yaml 中配置）

### Q: 前端构建失败怎么办？

```bash
# 确认 Node.js 版本 >= 18
node -v

# 清除缓存重新安装
cd webui
rm -rf node_modules package-lock.json
npm install
npm run build
```

### Q: Web UI 无法连接后端？

- 确认后端服务已在 8000 端口启动
- 开发模式下确认 Vite dev server 在 5173 端口运行
- 检查浏览器控制台的网络请求是否被代理到 `/api` 路径
- 生产模式下确认 `webui/dist` 目录存在（需要先 `npm run build`）
