# AI Doc Generator

输入一句模糊的产品想法，AI 自动生成完整的产品与技术文档集（用户需求说明、功能规格说明、PRD、概要设计、详细设计）。

## 功能特性

- **5 Agent 流水线** — URS → FSD → PRD → HLD → LLD，串联生成完整文档集
- **多语言支持** — 中文 / English 两种输出模式，文件名跟随语言自动切换
- **RAG 知识库** — 支持本地文件、Git 仓库、Confluence、Notion、飞书等数据源导入
- **7 种 LLM 提供商** — OpenAI、Anthropic Claude、DeepSeek、阿里云通义千问、智谱 GLM、Ollama（本地）、自定义（OpenAI 协议）
- **Web UI** — React + Ant Design 前端，支持生成、实时进度、文档预览/下载、知识库管理、配置编辑
- **多格式导出** — Markdown、HTML、PDF
- **CLI 命令行** — 支持 `generate`、`ingest`、`chat`、`info` 命令
- **Docker 部署** — 三阶段构建，一键启动

## 项目结构

```
├── src/ai_docgen/           # Python 后端
│   ├── agents/              # 5 个 Agent（URS、FSD、PRD、HLD、LLD）
│   │   ├── base.py          # BaseAgent 基类 + AgentContext 共享状态
│   │   ├── orchestrator.py  # 流水线编排器
│   │   ├── requirement_analyzer.py
│   │   ├── research_agent.py
│   │   ├── prd_generator.py
│   │   ├── tech_design_agent.py
│   │   └── docs_agent.py
│   ├── api/                 # FastAPI 接口
│   │   ├── app.py           # 应用入口 + 静态文件服务
│   │   ├── schemas.py       # Pydantic 请求/响应模型
│   │   └── routes/
│   │       ├── generate.py  # 文档生成 + 任务管理
│   │       ├── documents.py # 文档下载/预览
│   │       ├── knowledge.py # 知识库管理
│   │       └── config.py    # 配置读写
│   ├── llm/                 # LLM 客户端
│   │   ├── base.py          # LLMClient 协议 + Message
│   │   ├── factory.py       # 工厂函数，按提供商分发
│   │   ├── openai_client.py # OpenAI 兼容客户端（DeepSeek/阿里/智谱/自定义复用）
│   │   ├── anthropic_client.py
│   │   └── ollama_client.py
│   ├── rag/                 # RAG 检索增强生成
│   │   ├── embedder.py      # 嵌入器（OpenAI / 本地 sentence-transformers）
│   │   ├── chunker.py       # 文本分块
│   │   ├── store.py         # ChromaDB 向量存储
│   │   ├── retriever.py     # 检索器
│   │   └── ingestors/       # 数据源采集器（本地/Git/Confluence/Notion/飞书）
│   ├── prompts/            # 提示词模板管理
│   │   ├── manager.py      # PromptManager：YAML 加载/解析/渲染/CRUD，LRU 缓存
│   │   └── optimizer.py    # PromptOptimizer：LLM 提示词优化器
│   ├── projects/           # 项目版本管理
│   │   ├── models.py      # Project / ProjectVersion 数据模型
│   │   ├── registry.py    # ProjectRegistry：项目注册与版本 CRUD
│   │   └── differ.py      # 版本 diff 对比逻辑
│   ├── output/              # 文档渲染与导出
│   │   ├── renderer.py      # Markdown 文件渲染（支持中英文文件名）
│   │   ├── html_exporter.py # HTML 导出
│   │   └── pdf_exporter.py  # PDF 导出（WeasyPrint）
│   ├── config.py            # 配置系统（pydantic-settings）
│   ├── task_manager.py      # 任务管理器（线程池）
│   └── cli.py               # CLI 入口（Typer）
├── webui/                   # React 前端
│   └── src/
│       ├── pages/           # 页面组件
│       │   ├── Dashboard.tsx          # 主页：输入想法 + 参数选择
│       │   ├── GenerationProgress.tsx # 实时进度
│       │   ├── DocumentViewer.tsx     # 文档预览/下载
│       │   ├── KnowledgeBase.tsx      # 知识库管理
│       │   ├── Settings.tsx           # 配置编辑
│       │   └── TaskHistory.tsx        # 历史记录
│       ├── components/      # 通用组件
│       ├── api/             # Axios API 封装
│       ├── hooks/           # 自定义 Hooks（轮询等）
│       └── types/           # TypeScript 类型定义
├── config/
│   ├── default.yaml         # 默认配置
│   ├── overrides.yaml       # 运行时覆盖（UI 修改后写入）
│   ├── .env.example         # 环境变量模板
│   └── prompts/             # 提示词 YAML 模板（按 Agent 命名）
│       ├── _global.yaml     # 模型分组别名（gpt/claude/deepseek/qwen/glm）
│       ├── _optimized/      # LLM 自动优化的提示词变体
│       └── *.yaml           # 各 Agent 提示词模板
├── templates/               # Jinja2 HTML 模板 + PDF 样式
├── tests/                   # 测试套件（29 个测试）
├── Dockerfile               # 三阶段构建
├── docker-compose.yml       # Docker Compose 编排
└── pyproject.toml           # Python 包定义
```

## Agent 流水线

```
输入产品想法
    │
    ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│ RequirementAnalyzer │──▶│  ResearchAgent  │──▶│  PRDGenerator   │
│  生成用户需求说明（URS） │  生成功能规格说明（FSD）│  生成产品需求文档（PRD）│
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
                        ┌─────────────────┐     ┌─────────────────┐
                        │ TechDesignAgent │──▶│   DocsAgent     │
                        │  生成概要设计（HLD） │  生成详细设计（LLD）  │
                        └─────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
                                              ┌─────────────────┐
                                              │   Output Files  │
                                              │  6 个 Markdown  │
                                              └─────────────────┘
```

每个 Agent 将输出写入 `AgentContext` 共享状态，后续 Agent 可以读取前置结果。

## 快速开始

### 环境要求

- Python >= 3.11
- Node.js >= 18（前端开发/构建）
- 至少一个 LLM API Key

### 1. 安装依赖

```bash
# 后端
pip install -e .

# 前端
cd webui
npm install
```

### 2. 配置 API Key

```bash
cp config/.env.example .env
# 编辑 .env，填入你的 API Key
```

`.env` 示例：

```env
DEEPSEEK_API_KEY=sk-your-key-here
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-...
```

### 3. 配置模型

编辑 `config/default.yaml` 或通过 Web UI 设置页面修改：

```yaml
llm:
  provider: deepseek
  model: deepseek-reasoner
  temperature: 0.7
```

### 4. 启动服务

```bash
# 后端（端口 8000）
python -m uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000 --reload

# 前端（端口 5173，开发模式）
cd webui
npm run dev
```

访问 http://localhost:5173

### 5. CLI 使用

```bash
# 生成文档
ai-docgen generate "做一个远程团队协作的任务管理应用"

# 导入知识库
ai-docgen ingest ./my-project --type local

# 查看配置
ai-docgen info
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/health` | 健康检查 |
| `POST` | `/api/generate` | 启动文档生成 |
| `GET` | `/api/tasks` | 列出所有任务 |
| `GET` | `/api/tasks/{task_id}` | 查询任务状态 |
| `GET` | `/api/tasks/{task_id}/files` | 列出任务生成的文件 |
| `GET` | `/api/tasks/{task_id}/files/{filename}/content` | 预览文件内容 |
| `GET` | `/api/tasks/{task_id}/files/{filename}/download` | 下载单个文件 |
| `GET` | `/api/documents/{task_id}/{format}` | 下载完整文档（markdown/html/pdf） |
| `POST` | `/api/knowledge/ingest` | 导入知识库数据 |
| `GET` | `/api/knowledge/sources` | 列出知识库数据源 |
| `GET` | `/api/knowledge/stats` | 知识库统计 |
| `GET` | `/api/knowledge/categories` | 列出知识库分类 |
| `DELETE` | `/api/knowledge/{source_name}` | 删除数据源 |
| `DELETE` | `/api/knowledge/categories/{category_name}` | 删除知识库分类 |
| `GET` | `/api/config` | 获取配置（API Key 脱敏） |
| `PUT` | `/api/config` | 更新配置 |
| `POST` | `/api/projects` | 创建项目 |
| `GET` | `/api/projects` | 列出所有项目 |
| `GET` | `/api/projects/{id}` | 获取项目详情 |
| `GET` | `/api/projects/{id}/readme` | 获取项目 README 内容 |
| `DELETE` | `/api/projects/{id}` | 删除项目 |
| `POST` | `/api/projects/{id}/generate` | 在项目上运行生成（full/incremental） |
| `GET` | `/api/projects/{id}/versions` | 列出项目所有版本 |
| `GET` | `/api/projects/{id}/versions/compare` | 对比两个版本差异 |
| `GET` | `/api/projects/{id}/versions/{v}` | 获取指定版本详情 |
| `GET` | `/api/projects/{id}/versions/{v}/models` | 列出版本下的所有模型 |
| `GET` | `/api/projects/{id}/versions/{v}/{model}/files` | 列出版本+模型下的文件 |
| `GET` | `/api/projects/{id}/versions/{v}/{model}/files/{filename}/content` | 预览文件内容 |
| `GET` | `/api/prompts` | 列出所有 Agent 模板 |
| `GET` | `/api/prompts/{agent}` | 获取模板内容 |
| `GET` | `/api/prompts/{agent}/raw` | 获取原始模板文本 |
| `POST` | `/api/prompts/render` | 渲染提示词模板 |
| `PUT` | `/api/prompts` | 创建/更新模板 |
| `POST` | `/api/prompts/optimize` | LLM 优化提示词 |
| `DELETE` | `/api/prompts/{agent}/optimized/{model}/{language}` | 删除优化后的模板 |
| `POST` | `/api/prompts/reload` | 重载所有模板 |

## 配置系统

配置加载优先级（从高到低）：

1. CLI 参数
2. 环境变量（`AIDOCS_` 前缀，`__` 分隔嵌套，如 `AIDOCS_LLM__PROVIDER=deepseek`）
3. `config/overrides.yaml`（Web UI 设置页修改后写入）
4. 自定义 YAML（`--config` 参数）
5. `config/default.yaml`

### LLM 提供商

| 提供商 | 环境变量 | 说明 |
|--------|----------|------|
| OpenAI | `OPENAI_API_KEY` | GPT-4o 等 |
| Anthropic | `ANTHROPIC_API_KEY` | Claude 系列 |
| DeepSeek | `DEEPSEEK_API_KEY` | DeepSeek Chat/Reasoner |
| 阿里云 | `ALIBABA_API_KEY` | 通义千问 |
| 智谱 | `ZHIPU_API_KEY` | GLM-4 |
| Ollama | — | 本地模型，无需 API Key |
| 自定义 | 视实现而定 | 任何 OpenAI 兼容 API |

### RAG 知识库

支持的数据源类型：

- **local** — 本地文件/目录（支持 40+ 种文本文件格式）
- **git** — Git 仓库（自动 clone/pull）
- **confluence** — Confluence 空间
- **notion** — Notion 数据库
- **feishu** — 飞书知识空间

## 输出文件

生成的文档（以中文为例）：

| 文件 | 说明 |
|------|------|
| `01_用户需求说明.md` | 问题描述、目标用户、核心功能、非功能需求（URS） |
| `02_产品需求文档.md` | 完整 PRD：用户画像、功能规格、时间线（PRD） |
| `03_功能规格说明.md` | 技术栈推荐、相关模式、风险分析（FSD） |
| `04_概要设计说明.md` | 系统架构、数据模型、API 设计、基础设施（HLD） |
| `05_详细设计说明.md` | 详细的技术实现说明（LLD） |
| `完整文档.md` | 以上所有内容合并 |

英文模式下文件名为 `01_user_requirement_specification.md`、`02_product_requirement_document.md` 等。

## Docker 部署

```bash
# 构建并启动
docker compose up -d

# 自定义提供商
LLM_PROVIDER=deepseek LLM_MODEL=deepseek-chat docker compose up -d
```

Docker 镜像采用三阶段构建：
1. Node 20 构建前端
2. Python 3.12 安装后端依赖
3. Python 3.12-slim 运行时（含 WeasyPrint 系统依赖）

数据持久化：`./data`（ChromaDB）、`./output`（生成文档）、`./config`（配置文件）通过 volume 挂载。

## 测试

```bash
python -m pytest tests/ -v
```

29 个测试覆盖：Agent 流水线、API 接口、LLM 工厂、输出渲染、RAG 分块/存储/采集。

## 语言选项

| 选项 | 说明 |
|------|------|
| 中文 | Agent 全中文 prompt，中文文件名，中文文档内容 |
| English | Agent 全英文 prompt，英文文件名，英文文档内容 |
