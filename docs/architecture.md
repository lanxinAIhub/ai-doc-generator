# AI Agent 文档自动生成系统 — 架构设计文档

> 版本: 0.1.0 | 更新日期: 2026-04-11

---

## 1. 系统概述

### 1.1 背景与动机

在实际产品开发流程中，从一个模糊的产品想法到产出完整的技术文档，通常需要产品、技术、架构多个角色反复讨论。这个过程耗时长、沟通成本高、文档风格不统一。

本系统旨在解决这个问题：用户只需输入一句模糊的产品想法，AI Agent 系统自动完成用户需求说明（URS）、功能规格说明（FSD）、产品需求文档（PRD）、概要设计（HLD）、详细设计（LLD）的全流程，输出专业级结构化文档。

### 1.2 系统定位

- **自研、可部署**: 不依赖任何外部 SaaS 平台，支持 Docker 一键部署
- **知识增强**: 通过 RAG 从已有项目文档中学习技术偏好和历史模式
- **多模型支持**: 支持 OpenAI、Anthropic Claude、DeepSeek、阿里云、智谱、本地 Ollama 及自定义服务
- **完整文档集**: 一次生成 URS + FSD + PRD + HLD + LLD 共 6 份结构化文档
- **Web 图形界面**: React SPA 提供可视化操作，替代 CLI

### 1.3 目标用户

| 用户类型 | 使用场景 |
|---------|---------|
| 产品经理 | 通过 Web UI 快速将模糊想法转化为结构化 PRD |
| 技术负责人 | 基于 PRD 自动生成技术架构方案，管理团队知识库 |
| 开发团队 | 获取完整的技术设计文档，CLI 快速生成 |
| 创业团队 | 小团队无专职文档人员时通过 Web UI 快速产出专业文档 |

---

## 2. 技术架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        用户入口层                            │
│   Web UI (React SPA)    CLI (Typer)    REST API (FastAPI)   │
└──────────────────────┬──────────────────────┬───────────────┘
                       │                      │
                       ▼                      ▼
┌─────────────────────────────────────────────────────────────┐
│                     配置层 (config.py)                       │
│         pydantic-settings + YAML + 环境变量三层合并           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   流水线编排器 (Orchestrator)                │
│                    顺序执行 5 个专业 Agent                     │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                   │
│  │ URS 生成  │→│ FSD 生成  │→│ PRD 生成  │                   │
│  └──────────┘  └──────────┘  └──────────┘                   │
│                               ↓                              │
│                    ┌──────────────────┐                      │
│                    │  技术方案设计      │                      │
│                    └────────┬─────────┘                      │
│                             ↓                                │
│                    ┌──────────────────┐                      │
│                    │  文档生成         │                      │
│                    │ (API/部署/测试)   │                      │
│                    └──────────────────┘                      │
└───────────────────┬────────────────┬────────────────────────┘
                    │                │
         ┌──────────▼──────┐  ┌─────▼──────────────┐
         │  LLM 抽象层     │  │  RAG 知识库         │
         │                 │  │                     │
         │  ┌───────────┐  │  │  ┌───────────────┐  │
         │  │ OpenAI    │  │  │  │ Embedder      │  │
         │  │ Anthropic │  │  │  │ ChromaDB      │  │
         │  │ DeepSeek  │  │  │  │ Retriever     │  │
         │  │ 阿里云    │  │  │  └───────────────┘  │
         │  │ 智谱      │  │  └──────────────────────┘
         │  │ Ollama    │  │             │
         │  │ 自定义    │  │      ┌──────▼──────┐
         │  └───────────┘  │      │ 数据源接入   │
         └─────────────────┘      │             │
                                  │ 本地文件    │
                                  │ Git 仓库    │
                                  │ Confluence  │
                                  │ Notion      │
                                  │ 飞书        │
                                  └─────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    文档输出层                                │
│         Markdown 渲染 → PDF (WeasyPrint) → HTML (Jinja2)    │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    Web UI (React SPA)                        │
│  Dashboard │ Progress │ Documents │ Knowledge │ Settings    │
│  前端通过 /api 前缀调用后端 REST API                          │
│  Vite 开发代理 / FastAPI 生产静态挂载                        │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 模块职责

| 模块 | 职责 | 关键设计决策 |
|------|------|-------------|
| `config.py` | 配置加载与验证 | pydantic-settings 三层合并（YAML + ENV + CLI） |
| `llm/` | LLM 后端统一抽象 | 自定义 Protocol 接口，OpenAI 兼容协议复用，Prompt Caching 支持 |
| `rag/` | 知识库检索增强 | ChromaDB 进程内运行，零外部依赖，按分类过滤 |
| `agents/` | 5 个专业 Agent 流水线 | 顺序执行，PromptManager YAML 集成，三语 prompt 支持 |
| `prompts/` | 提示词模板管理 | YAML 外部模板，6 步优先级解析，LRU 缓存，LLM 优化器 |
| `projects/` | 项目版本管理 | 项目 CRUD，版本历史，增量/全量生成，diff 对比 |
| `output/` | 文档渲染与导出 | Markdown 为主格式，支持 PDF/HTML 扩展，中英文文件名 |
| `api/` | REST API 服务 | FastAPI + 后台线程执行 + /api 前缀，提示词管理 API |
| `task_manager.py` | 任务状态管理 | 进程内 dict + ThreadPoolExecutor |
| `webui/` | 前端 SPA | React + Ant Design + TanStack Query |

### 2.3 数据流

```
用户输入 "做一个远程团队的任务管理应用"
        │
        ▼
┌─ RequirementAnalyzer ──────────────────────────────────┐
│  输入: 原始想法 + (可选)RAG 上下文                       │
│  输出: 用户需求说明（URS）                               │
│  LLM 调用: 1 次                                         │
└───────────────────────┬─────────────────────────────────┘
                        │ 传递给下一个 Agent
                        ▼
┌─ ResearchAgent ────────────────────────────────────────┐
│  输入: 原始想法 + URS                                   │
│  动作: 将需求关键词向量化 → 查询 ChromaDB → 获取相关文档片段 │
│  输出: 功能规格说明（FSD）                               │
│  LLM 调用: 1 次 + RAG 查询                              │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─ PRDGenerator ─────────────────────────────────────────┐
│  输入: 原始想法 + URS + FSD                            │
│  输出: 产品需求文档（PRD）                               │
│  LLM 调用: 1 次（长文本生成）                             │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─ TechDesignAgent ──────────────────────────────────────┐
│  输入: URS + FSD + PRD                                 │
│  输出: 概要设计（HLD）                                   │
│  LLM 调用: 1 次                                          │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─ DocsAgent ────────────────────────────────────────────┐
│  输入: URS + FSD + PRD + HLD                           │
│  输出: 详细设计（LLD）                                   │
│  LLM 调用: 1 次                                          │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─ Output Module ────────────────────────────────────────┐
│  渲染: 将各 Agent 输出写入独立 .md 文件                    │
│  导出: Markdown → HTML (Jinja2) → PDF (WeasyPrint)       │
└─────────────────────────────────────────────────────────┘

总计: 5 次 LLM 调用 + 1 次 RAG 查询（可选）
```

---

## 3. 关键设计决策

### 3.1 自定义 LLM 抽象 vs LangChain

**决策: 自定义 Protocol 接口（~50 行代码）**

理由：
- LangChain 的 Agent/Chain 框架面向动态工具调用场景，本系统是固定流水线，不需要
- LangChain 引入 50+ 传递依赖，API 变动频繁，增加维护负担
- 自定义接口仅需 `complete()` 和 `stream()` 两个方法，完全可控
- 如果未来需要 LangChain 的特性，可以分层叠加而不需重写

```python
class LLMClient(Protocol):
    def complete(self, messages: list[Message], **kwargs) -> str: ...
    def stream(self, messages: list[Message], **kwargs) -> Iterator[str]: ...
```

### 3.2 顺序流水线 vs 并行 Agent

**决策: 顺序执行**

理由：
- 每个 Agent 的输入依赖前一个 Agent 的输出（URS → FSD → PRD → HLD → LLD）
- 并行执行需要解决冲突仲裁和状态同步，复杂度高
- 顺序执行天然支持进度追踪和断点续传
- 确定性高，便于调试和复现问题

### 3.3 ChromaDB vs Pinecone/Weaviate/Qdrant

**决策: ChromaDB**

理由：
- 零基础设施：进程内运行或持久化到本地目录，无需部署外部服务
- 适合小团队自部署场景（知识库文档量通常 < 100 万条）
- API 简洁，与 Qdrant 相似，未来迁移成本低
- Python 原生支持，无需额外 SDK

### 3.4 ThreadPoolExecutor vs Celery

**决策: ThreadPoolExecutor**

理由：
- LLM 调用是 I/O 密集型（网络等待），线程即可有效利用
- Celery 需要 Redis/RabbitMQ 作为消息代理，增加部署复杂度
- 对于自部署单机场景，线程池足以应对并发需求
- 接口设计预留了扩展点，未来可无缝切换到 Redis 后端

### 3.5 Prompt 管理策略

**决策: YAML 外部模板 + PromptManager 集中管理**

理由：
- 提示词从代码抽离到 `config/prompts/{agent}.yaml`，支持 Jinja2 变量插值
- 同一 Agent 可为不同模型维护独立变体（GPT/Claude/DeepSeek/Qwen/GLM 最优提示词）
- PromptManager 提供统一 CRUD API，支持运行时修改提示词
- 6 步优先级解析确保最佳匹配：优化模板 > 精确匹配 > 前缀匹配 > 分组匹配 > 默认 > 硬编码
- 无 YAML 文件时自动回退到硬编码，实现完全向后兼容

### 3.6 Agent 输出解析

**决策: 自由文本 Markdown + 结构化传递**

理由：
- 不强制 JSON 输出格式，减少 LLM 格式化失败的概率
- 每个 Agent 将输出存入 `AgentContext` 的对应字段，后续 Agent 按需引用
- 最终由 Renderer 负责格式统一，Agent 只关心内容质量

### 3.7 LLM 提供商扩展策略

**决策: OpenAI 兼容协议复用**

DeepSeek、阿里云 DashScope、智谱 GLM 均兼容 OpenAI Chat Completions API。通过 `OpenAIClient` + 不同 `base_url` 实现零新增代码的提供商扩展。

```python
# factory.py — 新增提供商只需添加 elif 分支
elif provider == "deepseek":
    return OpenAIClient(base_url="https://api.deepseek.com/v1", ...)
elif provider == "alibaba":
    return OpenAIClient(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", ...)
```

### 3.8 Web UI 技术选型

**决策: React 18 + Vite + Ant Design**

理由：
- Ant Design 的 Steps、Table、Form 组件与后台管理需求高度匹配
- TanStack Query 的 `refetchInterval` 一行配置实现任务轮询
- 前后端分离开发，独立迭代
- 构建产物集成到 Docker，不增加部署复杂度

---

## 4. 核心数据结构

### 4.1 AgentContext — Agent 间共享上下文

```python
@dataclass
class AgentContext:
    idea: str = ""                           # 原始想法
    language: str = "zh"                     # 输出语言: zh / en
    urs: str = ""                            # 用户需求说明（URS）
    fsd: str = ""                            # 功能规格说明（FSD）
    prd: str = ""                            # 产品需求文档（PRD）
    hld: str = ""                            # 概要设计（HLD）
    lld: str = ""                            # 详细设计（LLD）
    rag_context: str = ""                    # RAG 检索到的上下文
    incremental_idea: str = ""                # 增量模式的补充想法
    previous_docs: dict[str, str] = {}       # 历史版本的文档
    project_summary: str = ""                # 项目 README 内容
```

数据在流水线中单向流动，每个 Agent 只往自己负责的字段写入，后续 Agent 按需读取。

### 4.2 PipelineResult — 流水线执行结果

```python
@dataclass
class PipelineResult:
    success: bool = True
    context: AgentContext = AgentContext()
    outputs: dict[str, str] = {}             # agent_name -> markdown_text
    errors: list[str] = []
```

### 4.3 配置模型层次

```
AppConfig
├── LLMConfig
│   ├── provider: str
│   ├── model: str
│   ├── temperature: float
│   ├── openai: LLMProviderConfig
│   ├── anthropic: LLMProviderConfig
│   ├── deepseek: LLMProviderConfig
│   ├── alibaba: LLMProviderConfig
│   ├── zhipu: LLMProviderConfig
│   ├── ollama: LLMProviderConfig
│   └── custom: LLMProviderConfig
├── RAGConfig
│   ├── embedding: EmbeddingConfig
│   ├── vector_store: VectorStoreConfig
│   ├── chunking: ChunkingConfig
│   └── retriever: RetrieverConfig
├── agents: dict
├── output: OutputConfig
├── api: APIConfig
└── knowledge_sources: list[KnowledgeSourceConfig]
```

---

## 5. Agent Prompt 设计策略

### 5.1 通用原则

1. **角色明确**: 每个 Agent 的 system_prompt 第一句话定义其角色（"You are a senior product manager..."）
2. **输出格式约束**: 明确指定 Markdown 结构（标题层级、表格格式、必填字段）
3. **上下文注入**: 通过 user_prompt 传递前序 Agent 的输出，让 LLM 基于已有分析继续工作
4. **质量标准**: 要求 "specific and actionable"，避免泛泛而谈
5. **YAML 外部模板**: 所有提示词从代码抽离到 `config/prompts/{agent}.yaml`，支持 Jinja2 变量插值
6. **模型适配**: 同一 Agent 可为不同模型（GPT/Claude/DeepSeek/Qwen/GLM）维护独立提示词变体

### 5.2 各 Agent Prompt 要点

| Agent | 输出文档 | Prompt 核心约束 |
|-------|---------|---------------|
| RequirementAnalyzer | 用户需求说明（URS） | 必须输出：问题描述、目标用户、功能（P0/P1/P2 优先级）、非功能需求、约束、用户故事 |
| ResearchAgent | 功能规格说明（FSD） | 必须输出：技术栈建议（前后端/数据库/基础设施）、架构模式、参考文献、已知坑 |
| PRDGenerator | 产品需求文档（PRD） | 必须输出：执行摘要、用户画像、功能规格（含验收标准）、成功指标、时间线、风险矩阵 |
| TechDesignAgent | 概要设计（HLD） | 必须输出：系统架构（含 Mermaid 图）、数据模型（ER 图 + Schema）、API 设计（端点规格）、安全策略 |
| DocsAgent | 详细设计（LLD） | 必须输出：详细的技术实现说明、接口定义、数据结构 |

### 5.3 容错机制

- 每个 Agent 最多重试 2 次（可配置 `max_retries`）
- 单个 Agent 失败不中断流水线，后续 Agent 继续执行
- 失败的 Agent 输出标记为 `<!-- Generation failed: ... -->`，便于后续检查
- 流水线整体 `success` 标记为 `False`，但依然产出可用的部分文档

---

## 6. RAG 知识库设计

### 6.1 数据源接入架构

```
┌─────────────────────────────────────────┐
│           BaseIngestor (Protocol)        │
│   def ingest() -> Iterator[Document]     │
└─────────┬───┬───┬───┬───┬───────────────┘
          │   │   │   │   │
    ┌─────┘   │   │   │   └─────┐
    ▼         ▼   ▼   ▼         ▼
 LocalFile  Git  Confluence  Notion  Feishu
```

每个 Ingestor 只负责文本提取，不处理切分和嵌入。数据流：

```
Ingestor → Document(content, metadata)
             → Chunker (RecursiveCharacterTextSplitter)
               → Embedder (OpenAI / sentence-transformers)
                 → ChromaDB (upsert)
```

### 6.2 文本切分策略

- **默认**: RecursiveCharacterTextSplitter，chunk_size=1000，overlap=200
- **分隔符优先级**: `\n\n` → `\n` → `. ` → ` ` → ``
- 每个 Chunk 附加元数据：source、title、chunk_index
- 支持按需切换为语义切分（基于句子边界）

### 6.3 检索策略

- 查询向量化 → ChromaDB cosine similarity → top_k=5
- 可配置 `score_threshold`（默认 0.3）过滤低相关度结果
- 返回格式：`[Reference 1 (score=0.85, source=xxx)]\n{chunk_text}`

---

## 7. API 设计

### 7.1 端点列表

所有端点位于 `/api` 前缀下。

| 方法 | 路径 | 功能 |
|------|------|------|
| POST | `/api/generate` | 触发文档生成流水线（支持 language + knowledge_category） |
| GET | `/api/tasks` | 列出所有任务 |
| GET | `/api/tasks/{task_id}` | 查询任务状态和进度 |
| GET | `/api/documents/{task_id}/{format}` | 下载完整文档（markdown/html/pdf） |
| GET | `/api/tasks/{task_id}/files` | 列出任务的所有输出文件 |
| GET | `/api/tasks/{task_id}/files/{filename}/content` | 预览文件内容（text/plain） |
| GET | `/api/tasks/{task_id}/files/{filename}/download` | 下载单个文件 |
| POST | `/api/knowledge/ingest` | 导入知识库数据源（支持 category 分类） |
| GET | `/api/knowledge/sources` | 列出已配置的知识源 |
| GET | `/api/knowledge/stats` | 知识库统计（chunk 数量） |
| GET | `/api/knowledge/categories` | 列出知识库分类 |
| DELETE | `/api/knowledge/{source}` | 删除指定数据源的全部内容 |
| DELETE | `/api/knowledge/categories/{category_name}` | 删除知识库分类 |
| GET | `/api/config` | 获取当前配置（API Key 脱敏） |
| PUT | `/api/config` | 更新配置（写入 overrides.yaml + .env） |
| POST | `/api/projects` | 创建项目 |
| GET | `/api/projects` | 列出所有项目 |
| GET | `/api/projects/{id}` | 获取项目详情 |
| GET | `/api/projects/{id}/readme` | 获取项目 README 内容 |
| DELETE | `/api/projects/{id}` | 删除项目 |
| POST | `/api/projects/{id}/generate` | 在项目上运行生成（支持 full/incremental 模式） |
| GET | `/api/projects/{id}/versions` | 列出项目所有版本 |
| GET | `/api/projects/{id}/versions/{v}` | 获取指定版本详情 |
| GET | `/api/projects/{id}/versions/{v}/models` | 列出版本下的所有模型 |
| GET | `/api/projects/{id}/versions/{v}/{model}/files` | 列出版本+模型下的文件 |
| GET | `/api/projects/{id}/versions/{v}/{model}/files/{filename}/content` | 预览版本文件内容 |
| GET | `/api/projects/{id}/versions/compare` | 对比两个版本差异 |
| GET | `/api/prompts` | 列出所有 Agent 的可用模板 |
| GET | `/api/prompts/{agent}` | 获取解析后的模板（支持 ?model=xxx） |
| GET | `/api/prompts/{agent}/raw` | 获取原始模板文本 |
| POST | `/api/prompts/render` | 用变量渲染模板预览 |
| PUT | `/api/prompts` | 创建或更新模板 |
| POST | `/api/prompts/optimize` | 用 meta-LLM 优化提示词 |
| DELETE | `/api/prompts/{agent}/optimized/{model}/{language}` | 删除优化后的模板 |
| POST | `/api/prompts/reload` | 强制重载所有模板 |
| GET | `/api/health` | 健康检查 |

### 7.2 生成流程

```
POST /api/generate {"idea": "Build a chat app"}
  → 返回 {"task_id": "abc123", "status": "running"}
  → 后台 ThreadPoolExecutor 执行 Pipeline

客户端轮询:
GET /api/tasks/abc123
  → {"status": "running", "progress": "PRD 生成 (3/5)", "step": 3, "total_steps": 5}
  → ...
  → {"status": "completed", "progress": "Complete"}

下载文档:
GET /api/documents/abc123/pdf
  → 返回 full_document.pdf
```

---

## 8. 部署架构

### 8.1 Docker 部署

```
docker-compose.yml
├── ai-docgen (Python 3.12-slim + 前端静态文件)
│   ├── 端口: 8000
│   ├── 挂载: ./data, ./output, ./config
│   ├── 环境变量: LLM 配置、API Key
│   └── Web UI: http://localhost:8000
└── ollama (可选，GPU 加速)
    └── 端口: 11434
```

Dockerfile 三阶段构建：
1. **Node 阶段**: 构建 React SPA → `webui/dist`
2. **Python 阶段**: 安装 Python 依赖
3. **运行阶段**: 复制所有产物，FastAPI 挂载前端静态文件

### 8.2 环境要求

| 资源 | 最低配置 | 推荐配置 |
|------|---------|---------|
| CPU | 2 核 | 4 核 |
| 内存 | 2GB | 4GB |
| 磁盘 | 10GB | 50GB（含知识库） |
| GPU | 不需要 | 如使用本地模型需要 |

### 8.3 配置管理

- 密钥通过 `.env` 文件注入，不进入版本控制
- 配置文件 `config/default.yaml` 可覆盖默认值
- CLI 参数优先级最高，适合临时覆盖
- Web UI 设置页面写入 `config/overrides.yaml`

---

## 9. 测试策略

| 测试层级 | 覆盖范围 | 工具 |
|---------|---------|------|
| 单元测试 | config 加载、LLM 工厂、文本切分、向量存储 | pytest |
| 集成测试 | Agent 流水线（Mock LLM）、API 端点 | pytest + httpx |
| 端到端测试 | CLI 输入想法 → 输出文档文件 | 手动 / pytest |
| 前端构建 | TypeScript 编译 + Vite build | tsc + vite |

当前 29 个测试覆盖了所有核心模块的正常路径和异常路径。

---

## 10. 未来扩展方向

1. **流式输出**: CLI 和 API 支持 SSE 流式返回 Agent 生成过程，Web UI 实时显示生成内容
2. ~~**Prompt 自定义**~~: 已实现 YAML 外部模板 + API 在线管理
3. ~~**文档版本管理**~~: 已实现 Harness Engineering（项目+版本历史+diff 对比）
4. ~~**多语言支持**~~: 已实现中文/英文两种模式
5. ~~**知识库分类管理**~~: 已实现按项目分类存储和检索
6. ~~**动态提示词优化**~~: 已实现 YAML 模板 + LLM 优化器 + Prompt Caching
7. **知识库自动更新**: 监听 Git 仓库变更，自动触发增量索引
8. **Agent 反馈循环**: 后续 Agent 可向前序 Agent 发起追问
9. **前端文档编辑**: Web UI 中直接编辑生成的文档内容
10. **多用户支持**: 用户认证、权限管理、团队协作
