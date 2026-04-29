# 使用教程

---

## 快速开始：5 分钟生成你的第一份文档

### 第 1 步：安装并配置

```bash
# 安装
pip install -e .

# 配置 API Key（二选一）
cp config/.env.example .env
# 编辑 .env 填入你的 API Key
```

支持的 LLM 提供商：

| 提供商 | 环境变量 | 默认模型 |
|--------|---------|---------|
| OpenAI | `OPENAI_API_KEY` | gpt-4o |
| Anthropic | `ANTHROPIC_API_KEY` | claude-sonnet-4-20250514 |
| DeepSeek | `DEEPSEEK_API_KEY` | deepseek-chat |
| 阿里云 | `ALIBABA_API_KEY` | qwen-max |
| 智谱 | `ZHIPU_API_KEY` | glm-4 |
| Ollama | 无需 Key | llama3 |
| 自定义 | `CUSTOM_API_KEY` | 用户指定 |

### 第 2 步：生成文档

**方式一：Web UI（推荐）**

```bash
# 启动后端
uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000

# 启动前端（另一个终端）
cd webui && npm run dev
```

浏览器打开 `http://localhost:5173`，在首页输入产品想法，选择模型，点击「生成文档」。

**方式二：CLI**

```bash
python -m ai_docgen generate "做一个远程团队协作的任务管理应用"
```

系统会依次执行 5 个 Agent：

```
[1/5] RequirementAnalyzer (用户需求说明 URS)...
[2/5] ResearchAgent (功能规格说明 FSD)...
[3/5] PRDGenerator (产品需求文档 PRD)...
[4/5] TechDesignAgent (概要设计 HLD)...
[5/5] DocsAgent (详细设计 LLD)...
```

完成后在 `./output` 目录下会生成 6 个文件：

英文模式（`--language en`）：
```
output/
├── 01_user_requirement_specification.md  # 用户需求说明（URS）
├── 02_product_requirement_document.md   # 产品需求文档（PRD）
├── 03_functional_specification.md      # 功能规格说明（FSD）
├── 04_high_level_design.md             # 概要设计（HLD）
├── 05_low_level_design.md              # 详细设计（LLD）
└── full_document.md                    # 合并完整文档
```

中文模式（默认）：
```
output/
├── 01_用户需求说明.md
├── 02_产品需求文档.md
├── 03_功能规格说明.md
├── 04_概要设计说明.md
├── 05_详细设计说明.md
└── 完整文档.md
```

### 第 3 步：查看结果

```bash
# 在终端查看
cat output/03_prd.md

# 或用你喜欢的 Markdown 编辑器打开
code output/full_document.md
```

---

## Web UI 使用指南

Web UI 提供了完整的图形界面，替代所有 CLI 操作。

### 启动 Web UI

**开发模式：**

```bash
# 终端 1：启动后端
uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000

# 终端 2：启动前端
cd webui
npm install
npm run dev
```

浏览器打开 `http://localhost:5173`

**生产模式：**

```bash
# 构建前端
cd webui && npm run build && cd ..

# 启动服务（自动挂载前端静态文件）
uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000
```

浏览器打开 `http://localhost:8000`

**Docker 模式：**

```bash
docker compose up -d
# 前端构建已集成在 Dockerfile 中
# 浏览器打开 http://localhost:8000
```

### 页面说明

**首页 (Dashboard)**
- 输入产品想法（支持模糊描述）
- 选择 LLM 提供商和模型
- 选择输出格式（Markdown / PDF / HTML / 全部）
- 选择输出语言（中文 / English）
- 点击「生成文档」启动流水线

**进度页 (Generation Progress)**
- 实时显示 5 步流水线进度（每 2 秒轮询）
- 显示当前 Agent 名称和状态
- 完成后自动跳转到文档查看页
- 失败时显示错误信息和重试按钮

**文档查看 (Document Viewer)**
- 左侧文件列表，点击预览单个文件内容
- 右侧 Markdown 实时渲染
- 每个文件旁有独立下载按钮
- 底部支持下载完整文档（Markdown / PDF / HTML）

**知识库管理 (Knowledge Base)**
- 查看知识库统计（chunk 数量、集合名）
- 管理数据源（本地目录 / Git 仓库）
- 导入新数据源，删除已有数据源

**配置 (Settings)**
- 查看和编辑 LLM 提供商、模型、温度、最大 Token 数
- 查看和编辑输出格式、输出目录
- 保存后写入 `config/overrides.yaml`

**任务历史 (Task History)**
- 查看所有历史任务
- 按状态筛选（运行中 / 已完成 / 失败）
- 直接跳转查看进度或文档

---

## 项目管理与迭代

### `project create` — 创建项目

```bash
python -m ai_docgen project create --name "任务管理系统" --description "远程团队任务管理应用"
```

项目创建后会分配唯一 ID，关联一个知识库分类。

### `project list` — 列出所有项目

```bash
python -m ai_docgen project list
```

输出示例：
```
proj-abc123  任务管理系统  (V3)  远程团队任务管理应用
proj-def456  CRM 系统      (V1)  中小企业 CRM
```

### `project generate` — 在项目上运行生成

```bash
python -m ai_docgen project generate proj-abc123 "增加一个统计报表功能" --mode full
```

- `--mode full`：全量重生成，参考上一版本文档
- `--mode incremental`：增量补充，仅更新缺失的文档
- `--provider deepseek`：指定 LLM 提供商
- `--output ./output`：指定输出目录

### `project versions` — 查看版本历史

```bash
python -m ai_docgen project versions proj-abc123
```

输出示例：
```
V3  OK    incremental  2026-04-11T10:30:00  增加一个统计报表功能
V2  OK    full         2026-04-10T15:20:00  优化技术架构设计
V1  OK    full         2026-04-09T09:00:00  初始版本
```

### `project compare` — 对比两个版本

```bash
python -m ai_docgen project compare proj-abc123 --a 2 --b 3
```

输出两个版本之间的逐文档差异，新增行显示为绿色，删除行显示为红色。

---

## CLI 命令详解

### `generate` — 生成文档

**基本用法**：

```bash
python -m ai_docgen generate "你的产品想法"
```

**可选参数**：

```bash
python -m ai_docgen generate "你的想法" \
  --provider deepseek \              # 指定 LLM 提供商
  --model deepseek-chat \            # 指定模型
  --format pdf \                      # 输出格式: markdown / pdf / html / all
  --output ./my-output \              # 输出目录
  --category my-project \             # 知识库分类（不指定则不使用知识库）
  --config ./my-config.yaml           # 自定义配置文件
```

**示例场景**：

```bash
# 用 DeepSeek 生成
python -m ai_docgen generate "做一个在线教育平台" \
  --provider deepseek \
  --model deepseek-chat

# 用阿里云通义千问生成
python -m ai_docgen generate "做一个电商后台管理系统" \
  --provider alibaba \
  --model qwen-max

# 用智谱 GLM 生成
python -m ai_docgen generate "做一个医院预约挂号系统" \
  --provider zhipu \
  --model glm-4

# 用本地 Ollama 生成，不花 API 费用
python -m ai_docgen generate "做一个智能客服系统" \
  --provider ollama \
  --model llama3

# 用自定义 OpenAI 兼容服务
python -m ai_docgen generate "做一个工单管理系统" \
  --provider custom \
  --model my-model
```

**想法可以怎么写**：

不需要写得很精确，越模糊系统越能展示它的价值：

```bash
# 一句话就够
python -m ai_docgen generate "做一个类似飞书的协作工具"

# 稍微具体一些
python -m ai_docgen generate "做一个面向中小企业的 CRM 系统，需要客户管理、销售漏斗、报表功能"

# 甚至可以很口语化
python -m ai_docgen generate "老板说要做一个能管理工单的东西，给客服团队用的"
```

---

### `ingest` — 导入知识库

将已有项目文档导入 RAG 知识库，这样 Agent 在做技术调研时会参考你的历史经验。

**导入本地目录**：

```bash
python -m ai_docgen ingest --source ./my-project-docs --type local
```

系统会自动扫描目录下的文本文件（.md / .py / .js / .ts / .yaml / .json 等），切分成 chunk 后向量化存储。

**导入 Git 仓库**：

```bash
python -m ai_docgen ingest --source https://github.com/your-org/your-repo --type git
```

系统会自动 clone 仓库并索引其中的代码和文档。

**查看知识库状态**：

```bash
# 通过 API
curl http://localhost:8000/api/knowledge/stats
# {"total_chunks": 2340, "collection": "knowledge_base"}

# 查看已配置的知识源
curl http://localhost:8000/api/knowledge/sources
```

---

### `chat` — 交互式对话

用于测试 LLM 连接是否正常，或者直接和 LLM 对话。

```bash
python -m ai_docgen chat

# 或指定模型
python -m ai_docgen chat --provider deepseek --model deepseek-chat
```

输入消息后会收到回复，输入 `quit` 退出。

---

### `info` — 查看系统配置

```bash
python -m ai_docgen info
```

输出示例：

```json
{
  "llm_provider": "deepseek",
  "llm_model": "deepseek-chat",
  "rag_embedding": "openai",
  "rag_store": "./data/chroma",
  "output_format": "all",
  "output_dir": "./output",
  "knowledge_sources": 2
}
```

---

## REST API 使用教程

### 启动 API 服务

```bash
# 本地启动
uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000

# 或 Docker 启动
docker compose up -d
```

启动后可以访问 Swagger 交互式文档：`http://localhost:8000/docs`

所有 API 端点均位于 `/api` 前缀下。

### 通过 API 生成文档

**第 1 步：触发生成**

```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"idea": "做一个远程团队的任务管理应用", "language": "zh"}'
```

支持的 `language` 值：`zh`（中文）、`en`（英文）。

响应：

```json
{
  "task_id": "a1b2c3d4",
  "status": "running",
  "message": "Pipeline started. Poll /api/tasks/a1b2c3d4 for status."
}
```

**第 2 步：查询进度**

```bash
curl http://localhost:8000/api/tasks/a1b2c3d4
```

响应（运行中）：

```json
{
  "task_id": "a1b2c3d4",
  "status": "running",
  "progress": "PRD 生成 (3/5)",
  "step": 3,
  "total_steps": 5
}
```

响应（完成）：

```json
{
  "task_id": "a1b2c3d4",
  "status": "completed",
  "progress": "Complete",
  "step": 5,
  "total_steps": 5
}
```

**第 3 步：下载文档**

```bash
# 下载 Markdown
curl -o document.md http://localhost:8000/api/documents/a1b2c3d4/markdown

# 下载 PDF
curl -o document.pdf http://localhost:8000/api/documents/a1b2c3d4/pdf

# 下载 HTML
curl -o document.html http://localhost:8000/api/documents/a1b2c3d4/html

# 列出所有输出文件
curl http://localhost:8000/api/tasks/a1b2c3d4/files

# 预览单个文件内容
curl http://localhost:8000/api/tasks/a1b2c3d4/files/01_requirements.md/content

# 下载单个文件
curl -o requirements.md http://localhost:8000/api/tasks/a1b2c3d4/files/01_requirements.md/download
```

### 通过 API 管理知识库

```bash
# 导入本地文档
curl -X POST http://localhost:8000/api/knowledge/ingest \
  -H "Content-Type: application/json" \
  -d '{"source": "./docs", "type": "local"}'

# 查看知识库统计
curl http://localhost:8000/api/knowledge/stats

# 查看已配置的知识源
curl http://localhost:8000/api/knowledge/sources

# 删除某个数据源
curl -X DELETE http://localhost:8000/api/knowledge/old-docs
```

### 通过 API 管理配置

```bash
# 查看当前配置
curl http://localhost:8000/api/config

# 更新配置（写入 config/overrides.yaml）
curl -X PUT http://localhost:8000/api/config \
  -H "Content-Type: application/json" \
  -d '{"llm": {"provider": "deepseek", "model": "deepseek-chat"}}'
```

### 通过 API 管理提示词模板

```bash
# 列出所有 Agent 的可用模板
curl http://localhost:8000/api/prompts

# 获取 requirement_analyzer 的默认模板
curl http://localhost:8000/api/prompts/requirement_analyzer?model=default

# 获取渲染后的模板（带变量）
curl "http://localhost:8000/api/prompts/requirement_analyzer/render?model=default" \
  -X POST -H "Content-Type: application/json" \
  -d '{"date": "2026-04-11", "project_name": "测试项目", "language": "zh"}'

# 更新或创建模板
curl http://localhost:8000/api/prompts \
  -X PUT -H "Content-Type: application/json" \
  -d '{"agent_name": "requirement_analyzer", "model_key": "gpt-4o", "prompt_text": "You are..."}'

# 用 meta-LLM 优化单个 Agent 的提示词
curl http://localhost:8000/api/prompts/optimize \
  -X POST -H "Content-Type: application/json" \
  -d '{"agent_name": "requirement_analyzer", "target_model": "gpt-4o"}'

# 用 meta-LLM 优化所有 Agent 的提示词
curl http://localhost:8000/api/prompts/optimize \
  -X POST -H "Content-Type: application/json" \
  -d '{"target_model": "claude-sonnet-4"}'

# 删除优化后的模板
curl -X DELETE http://localhost:8000/api/prompts/requirement_analyzer/optimized/gpt-4o

# 强制重载所有模板（从磁盘重新读取）
curl -X POST http://localhost:8000/api/prompts/reload
```

### 通过 API 管理项目

```bash
# 创建项目
curl http://localhost:8000/api/projects \
  -X POST -H "Content-Type: application/json" \
  -d '{"name": "任务管理系统", "description": "远程团队任务管理"}'

# 列出所有项目
curl http://localhost:8000/api/projects

# 在项目上运行生成（full 模式）
curl http://localhost:8000/api/projects/proj-xxx/generate \
  -X POST -H "Content-Type: application/json" \
  -d '{"idea": "增加统计报表功能", "mode": "full", "language": "zh"}'

# 在项目上运行生成（incremental 模式）
curl http://localhost:8000/api/projects/proj-xxx/generate \
  -X POST -H "Content-Type: application/json" \
  -d '{"idea": "修复登录 bug", "mode": "incremental", "language": "zh"}'

# 列出项目版本
curl http://localhost:8000/api/projects/proj-xxx/versions

# 对比两个版本
curl "http://localhost:8000/api/projects/proj-xxx/versions/compare?a=2&b=3"
```

---

## Python SDK 使用

如果你在 Python 代码中调用：

```python
from ai_docgen.config import load_config
from ai_docgen.llm.factory import get_llm_client
from ai_docgen.agents.orchestrator import Orchestrator
from ai_docgen.output.renderer import render_all

# 加载配置
cfg = load_config()

# 创建 LLM 客户端
client = get_llm_client(cfg.llm)

# 创建并运行流水线
orchestrator = Orchestrator(llm=client)
result = orchestrator.run("做一个在线教育平台")

# 渲染输出
files = render_all(result, output_dir="./output")
print(f"Generated {len(files)} documents")

# 检查结果
if result.success:
    print("All agents completed successfully")
else:
    print(f"Some agents failed: {result.errors}")
```

---

## 使用 RAG 知识增强

### 典型工作流

```
第 1 次使用：
  导入团队技术文档 → 系统对你的技术栈一无所知 → 生成通用技术建议

第 2 次使用：
  知识库已有内容 → Agent 查询到你团队偏好 Python + FastAPI → 生成的技术方案自动贴合你的技术栈

随着使用积累：
  知识库越来越丰富 → 生成的技术建议越来越贴合团队实际
```

### 推荐导入的内容

| 内容类型 | 为什么导入 |
|---------|-----------|
| 项目 README | 让 Agent 了解团队的技术栈选择 |
| 架构设计文档 | 学习团队的架构风格和模式偏好 |
| API 规范文档 | 保持 API 设计风格一致 |
| 编码规范 | 理解团队的代码风格 |
| 部署文档 | 学习团队的部署流程和基础设施 |
| 历史 PRD | 学习团队的文档格式和深度要求 |

---

## 配置参考

### config/default.yaml 完整配置

```yaml
# LLM 配置
llm:
  provider: "openai"          # openai / anthropic / deepseek / alibaba / zhipu / ollama / custom
  model: "gpt-4o"             # 模型名称
  temperature: 0.3            # 生成随机性（0-1）
  max_tokens: 4096            # 最大输出长度
  openai:
    api_key_env: "OPENAI_API_KEY"
    base_url: null             # 兼容 API 的第三方地址
  anthropic:
    api_key_env: "ANTHROPIC_API_KEY"
  deepseek:
    api_key_env: "DEEPSEEK_API_KEY"
    base_url: "https://api.deepseek.com/v1"
  alibaba:
    api_key_env: "ALIBABA_API_KEY"
    base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
  zhipu:
    api_key_env: "ZHIPU_API_KEY"
    base_url: "https://open.bigmodel.cn/api/paas/v4"
  ollama:
    base_url: "http://localhost:11434"
    model: "llama3"
  custom:
    api_key_env: "CUSTOM_API_KEY"
    base_url: null             # 用户自行配置

# RAG 知识库配置
rag:
  embedding:
    provider: "openai"         # openai / local
    model: "text-embedding-3-small"
  vector_store:
    path: "./data/chroma"
    collection: "knowledge_base"
  chunking:
    strategy: "recursive"
    chunk_size: 1000
    chunk_overlap: 200
  retriever:
    top_k: 5                   # 返回最相关的 5 个片段
    score_threshold: 0.3       # 最低相似度阈值

# Agent 配置
agents:
  temperature: 0.2
  max_iterations: 3            # 单个 Agent 失败重试次数

# 输出配置
output:
  format: "all"                # markdown / pdf / html / all
  output_dir: "./output"

# API 配置
api:
  host: "0.0.0.0"
  port: 8000
  cors_origins: ["*"]

# 预配置的知识源
knowledge_sources: []

# 提示词模板配置
prompts:
  templates_dir: "config/prompts"
  cache:
    enabled: false               # 是否启用渲染缓存
    anthropic:
      enabled: false
      min_cacheable_chars: 1500  # Anthropic cache_control 最小字符数
    openai:
      enabled: false              # OpenAI prompt_cache_key
  optimizer:
    enabled: true
    meta_provider: null          # 优化时使用的 LLM 提供商（默认使用当前配置的）
    meta_model: null             # 优化时使用的模型
    auto_optimize: false         # 是否在生成时自动优化提示词
    temperature: 0.2

# 项目持久化目录
projects_dir: "./data/projects"
```

### 环境变量覆盖

任何配置都可以通过环境变量覆盖，使用 `AIDOCS_` 前缀 + `__` 分隔嵌套：

```bash
# 覆盖 LLM 提供商
export AIDOCS_LLM__PROVIDER=deepseek

# 覆盖模型
export AIDOCS_LLM__MODEL=deepseek-chat

# 覆盖输出目录
export AIDOCS_OUTPUT__OUTPUT_DIR=/data/output

# 启用提示词渲染缓存
export AIDOCS_PROMPTS__CACHE__ENABLED=true

# 启用 Anthropic Prompt Caching
export AIDOCS_PROMPTS__CACHE__ANTHROPIC__ENABLED=true

# 覆盖 API 端口
export AIDOCS_API__PORT=9000
```
