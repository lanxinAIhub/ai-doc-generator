# 技术方案设计文档

> 产品: AI Agent 文档自动生成系统
> 版本: 0.1.0
> 更新日期: 2026-04-11

---

## 1. 系统架构

### 1.1 技术架构图

```
                        ┌─────────────────────────────────────┐
                        │            用户层                    │
                        │  Web UI (React)  │  CLI (Typer)     │
                        │  REST API (FastAPI)                  │
                        └──────────────────┬──────────────────┘
                                           │
                        ┌──────────────────▼──────────────────┐
                        │          配置层                      │
                        │  config.py (pydantic)                │
                        │  default.yaml + .env + CLI           │
                        └──────────────────┬──────────────────┘
                                           │
              ┌────────────────────────────▼────────────────────────┐
              │              流水线编排层                            │
              │            Orchestrator                             │
              │                                                     │
              │  RequirementAnalyzer ──→ ResearchAgent              │
              │                            │                        │
              │                     PRDGenerator                    │
              │                            │                        │
              │                     TechDesignAgent                 │
              │                            │                        │
              │                       DocsAgent                     │
              └──────────┬─────────────────┬───────────────────────┘
                         │                 │
           ┌─────────────▼─────┐   ┌───────▼──────────────────────┐
           │    LLM 抽象层     │   │      RAG 知识库               │
           │                   │   │                               │
           │ LLMClient         │   │ Retriever                     │
           │ (Protocol)        │   │  ├── Embedder                 │
           │                   │   │  │   ├── OpenAIEmbedder       │
           │ ├── OpenAI        │   │  │   └── LocalEmbedder        │
           │ ├── Anthropic     │   │  ├── VectorStore              │
           │ ├── DeepSeek      │   │  │   └── ChromaDB             │
           │ ├── 阿里云        │   │  └── Ingestors                │
           │ ├── 智谱          │   │      ├── LocalFile            │
           │ ├── Ollama        │   │      ├── GitRepo              │
           │ └── 自定义        │   │      ├── Confluence           │
           └───────────────────┘   │      ├── Notion               │
                                   │      └── Feishu               │
                                   └───────────────────────────────┘
                                         │
                                   ┌─────▼───────────────────────┐
                                   │    文档输出层                │
                                   │  renderer.py                 │
                                   │  html_exporter.py            │
                                   │  pdf_exporter.py             │
                                   └─────────────────────────────┘
                                         │
                                   ┌─────▼───────────────────────┐
                                   │    Web UI (React SPA)        │
                                   │  Dashboard / Progress /      │
                                   │  Documents / Knowledge /     │
                                   │  Settings / History          │
                                   └─────────────────────────────┘
```

### 1.2 组件关系

```
pyproject.toml
    ├── config.py              ← 所有组件依赖
    ├── task_manager.py        ← 被 api/ 调用
    ├── llm/
    │   ├── base.py            ← 被所有 Agent 和 embedder 依赖
    │   ├── factory.py         ← 被 cli.py 和 api/ 调用
    │   ├── openai_client.py   ← 被 factory 和 embedder 实例化（DeepSeek/阿里/智谱/自定义复用），支持 prompt_cache_key
    │   ├── anthropic_client.py ← 支持 cache_control，min_cacheable_chars
    │   └── ollama_client.py
    ├── rag/
    │   ├── chunker.py         ← 被 ingestors 调用链使用
    │   ├── embedder.py        ← 被 retriever 和 store 依赖
    │   ├── store.py           ← 被 retriever 包装，支持 category 过滤
    │   ├── retriever.py       ← 被 agents 调用，按 category 检索
    │   └── ingestors/         ← 数据源实现（local/git/confluence/notion/feishu）
    ├── agents/
    │   ├── base.py            ← 所有 Agent 继承，PromptManager YAML 集成
    │   ├── orchestrator.py    ← 编排所有 Agent，支持 run/run_full_with_history/run_incremental
    │   └── [5 个 Agent]       ← 各自独立，PromptManager 注入
    ├── prompts/
    │   ├── __init__.py       ← 导出 PromptManager, PromptOptimizer
    │   ├── manager.py         ← YAML 加载/解析/渲染/CRUD，LRU 缓存（256 条上限）
    │   └── optimizer.py       ← LLM 提示词优化器，ThreadPoolExecutor 并发优化
    ├── projects/
    │   ├── models.py          ← Project / ProjectVersion 数据模型
    │   ├── registry.py        ← 项目注册表，版本 CRUD
    │   └── differ.py          ← 版本 diff 对比逻辑
    ├── output/
    │   ├── renderer.py        ← 聚合 Agent 输出，中英文文件名
    │   ├── html_exporter.py   ← 被 renderer 和 cli 调用，支持 lang 参数
    │   └── pdf_exporter.py    ← 被 renderer 和 cli 调用
    └── api/
        ├── app.py             ← FastAPI 工厂 + 静态文件挂载
        ├── schemas.py         ← 请求/响应模型（含 language 字段）
        └── routes/
            ├── generate.py    ← POST /generate + GET /tasks
            ├── documents.py   ← 文档下载/预览/单文件下载
            ├── knowledge.py   ← 知识库 CRUD
            ├── projects.py    ← 项目 CRUD + 生成 + 版本管理 + 对比
            ├── prompts.py     ← 提示词查看/编辑/优化/删除/重载
            └── config.py      ← GET/PUT /config

webui/                         ← React SPA (独立构建)
    ├── src/
    │   ├── App.tsx            ← Router + 主题配置
    │   ├── api/               ← Axios 封装，调用后端 /api/* 路由
    │   ├── pages/             ← 6 个页面组件
    │   ├── components/        ← 布局 + 通用组件
    │   └── hooks/             ← useTaskPolling 轮询 hook
    └── dist/                  ← 构建产物，被 FastAPI 挂载
```

依赖方向严格单向：`api/cli/webui → orchestrator → agents → llm/rag`，无循环依赖。

---

## 2. 数据模型

### 2.1 核心实体

```
┌─────────────────────┐     ┌──────────────────────┐
│     AppConfig       │     │    AgentContext       │
├─────────────────────┤     ├──────────────────────┤
│ llm: LLMConfig      │     │ idea: str            │
│ rag: RAGConfig      │     │ language: str        │
│ agents: dict        │     │ requirements: dict   │
│ output: OutputConfig│     │ research: dict       │
│ api: APIConfig      │     │ prd: str             │
│ sources: list       │     │ tech_design: str     │
└─────────────────────┘     │ docs: str            │
                            │ rag_context: str     │
                            └──────────────────────┘

┌─────────────────────┐     ┌──────────────────────┐
│      Chunk          │     │    Document           │
├─────────────────────┤     ├──────────────────────┤
│ text: str           │     │ content: str         │
│ metadata: dict      │     │ metadata: dict       │
│ id: str | None      │     │ source: str          │
└─────────────────────┘     │ title: str           │
                            └──────────────────────┘

┌─────────────────────┐     ┌──────────────────────┐
│   PipelineResult    │     │       Task            │
├─────────────────────┤     ├──────────────────────┤
│ success: bool       │     │ id: str              │
│ context: Context    │     │ status: TaskStatus   │
│ outputs: dict       │     │ progress: str        │
│ errors: list        │     │ step / total_steps   │
└─────────────────────┘     │ outputs: dict        │
                            │ error: str | None    │
                            │ created_at: str      │
                            └──────────────────────┘
```

### 2.2 配置 Schema（YAML 映射）

```yaml
# 对应 AppConfig 的 Python 类型
llm:                # LLMConfig
  provider: str     # openai | anthropic | deepseek | alibaba | zhipu | ollama | custom
  model: str        # 模型名称
  temperature: float  # 0.0 - 1.0
  max_tokens: int   # 最大输出 token 数
  openai:           # LLMProviderConfig
    api_key_env: str   # 环境变量名
    base_url: str | null
  anthropic:        # LLMProviderConfig
    api_key_env: str
  deepseek:         # LLMProviderConfig
    api_key_env: str
    base_url: str
  alibaba:          # LLMProviderConfig
    api_key_env: str
    base_url: str
  zhipu:            # LLMProviderConfig
    api_key_env: str
    base_url: str
  ollama:           # LLMProviderConfig
    base_url: str
    model: str
  custom:           # LLMProviderConfig（OpenAI 协议兼容）
    api_key_env: str
    base_url: str | null

rag:                # RAGConfig
  embedding:        # EmbeddingConfig
    provider: str   # openai | local
    model: str
  vector_store:     # VectorStoreConfig
    path: str       # ChromaDB 持久化路径
    collection: str # 集合名
  chunking:         # ChunkingConfig
    strategy: str   # recursive | simple
    chunk_size: int
    chunk_overlap: int
  retriever:        # RetrieverConfig
    top_k: int
    score_threshold: float

agents:             # dict
  temperature: float
  max_iterations: int

output:             # OutputConfig
  format: str       # markdown | pdf | html | all
  output_dir: str

api:                # APIConfig
  host: str
  port: int
  cors_origins: list[str]

knowledge_sources:  # list[KnowledgeSourceConfig]
  - name: str
    type: str       # local | git | confluence | notion | feishu
    path: str | null
    url: str | null
    spaces: list[str]
    token_env: str | null

prompts:             # PromptConfig
  templates_dir: str  # "config/prompts"
  cache:
    enabled: bool    # 是否启用渲染缓存
    anthropic:
      enabled: bool
      min_cacheable_chars: int  # 1500
    openai:
      enabled: bool
  optimizer:
    enabled: bool
    meta_provider: str | null
    meta_model: str | null
    auto_optimize: bool
    temperature: float  # 0.2

projects_dir: str    # 项目持久化目录，默认 "./data/projects"
```

---

## 3. API 设计

### 3.1 RESTful 端点详细规格

所有 API 端点均位于 `/api` 前缀下。

#### 3.1.1 `POST /api/generate` — 触发文档生成

**请求体**:
```json
{
  "idea": "做一个远程团队的任务管理应用",
  "config_overrides": {
    "llm": {"provider": "deepseek", "model": "deepseek-chat"}
  },
  "output_formats": ["markdown", "pdf", "html"],
  "language": "zh",
  "knowledge_category": "my-project"
}
```

**language 枚举**: `zh` (中文) | `en` (英文)

**响应** (200):
```json
{
  "task_id": "a1b2c3d4",
  "status": "running",
  "message": "Pipeline started. Poll /api/tasks/a1b2c3d4 for status."
}
```

**状态码**: 200, 422 (参数校验失败), 500 (内部错误)

#### 3.1.2 `GET /api/tasks` — 列出所有任务

**响应** (200):
```json
{
  "tasks": [
    {
      "task_id": "a1b2c3d4",
      "status": "completed",
      "progress": "Complete",
      "step": 5,
      "total_steps": 5,
      "error": null,
      "created_at": "2026-04-10T12:00:00+00:00",
      "project_id": "",
      "project_name": "",
      "version": 0,
      "model": "gpt-4o"
    }
  ]
}
```

#### 3.1.3 `GET /api/tasks/{task_id}` — 查询任务状态

**响应** (200):
```json
{
  "task_id": "a1b2c3d4",
  "status": "running",
  "progress": "PRD 生成 (3/5)",
  "step": 3,
  "total_steps": 5,
  "error": null,
  "created_at": "2026-04-10T12:00:00+00:00",
  "project_id": "",
  "project_name": "",
  "version": 0,
  "model": "gpt-4o"
}
```

**status 枚举**: `pending` | `running` | `completed` | `failed`

**状态码**: 200, 404 (任务不存在)

#### 3.1.4 `GET /api/documents/{task_id}/{format}` — 下载文档

**路径参数**:
- `task_id`: 任务 ID
- `format`: `markdown` | `md` | `html` | `pdf`

**响应**: 文件流（Content-Disposition: attachment）

**状态码**: 200, 400 (任务未完成), 404 (任务或文件不存在)

#### 3.1.5 `GET /api/tasks/{task_id}/files` — 列出输出文件

**响应** (200):
```json
{
  "files": [
    {"name": "01_requirements.md", "display_name": "requirements", "size": 3420, "format": "md"},
    {"name": "03_prd.md", "display_name": "prd", "size": 8910, "format": "md"},
    {"name": "full_document.pdf", "display_name": "full_document", "size": 45000, "format": "pdf"}
  ]
}
```

#### 3.1.6 `GET /api/tasks/{task_id}/files/{filename}/content` — 预览文件内容

**响应**: text/plain 文件流

**状态码**: 200, 404

#### 3.1.7 `GET /api/tasks/{task_id}/files/{filename}/download` — 下载单个文件

**响应**: 文件流（Content-Disposition: attachment）

**状态码**: 200, 404

#### 3.1.8 `POST /api/knowledge/ingest` — 导入知识库

**请求体**:
```json
{
  "source": "./docs",
  "type": "local",
  "spaces": [],
  "token_env": null
}
```

**响应** (200):
```json
{
  "status": "completed",
  "chunks_ingested": 156,
  "total_in_store": 2340
}
```

#### 3.1.9 `GET /api/knowledge/sources` — 列出知识源

**响应** (200):
```json
[
  {"name": "internal-docs", "type": "local", "path": "./docs", "url": null},
  {"name": "frontend-repo", "type": "git", "path": null, "url": "https://github.com/org/repo"}
]
```

#### 3.1.10 `GET /api/knowledge/stats` — 知识库统计

**响应** (200):
```json
{"total_chunks": 2340, "collection": "knowledge_base"}
```

#### 3.1.11 `DELETE /api/knowledge/{source_name}` — 删除知识源

**响应** (200):
```json
{"status": "deleted", "source": "old-docs", "remaining": 1890}
```

#### 3.1.12 `GET /api/config` — 获取当前配置

**响应** (200):
```json
{
  "llm": {"provider": "openai", "model": "gpt-4o", "temperature": 0.3, "max_tokens": 4096},
  "output": {"format": "all", "output_dir": "./output"},
  "rag": {
    "embedding": {"provider": "openai", "model": "text-embedding-3-small"},
    "retriever": {"top_k": 5, "score_threshold": 0.3}
  }
}
```

#### 3.1.13 `PUT /api/config` — 更新配置

**请求体**:
```json
{
  "llm": {"provider": "deepseek", "model": "deepseek-chat"},
  "output": {"format": "markdown"}
}
```

**响应** (200):
```json
{"status": "updated", "config": {"llm": {"provider": "deepseek", ...}, ...}}
```

写入 `config/overrides.yaml`，与默认配置深度合并。

#### 3.1.14 `GET /api/health` — 健康检查

**响应** (200):
```json
{"status": "ok", "version": "0.2.0"}
```

---

## 4. 关键模块实现细节

### 4.1 LLM 抽象层

使用 Python `Protocol`（结构化子类型），不需要继承：

```python
class LLMClient(Protocol):
    provider: str
    model: str
    def complete(self, messages: list[Message], **kwargs) -> str: ...
    def stream(self, messages: list[Message], **kwargs) -> Iterator[str]: ...
```

**工厂模式**: `factory.py` 根据 `config.llm.provider` 懒加载对应实现类：

```python
def get_llm_client(config: LLMConfig) -> LLMClient:
    if provider == "openai":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(...)
    elif provider == "anthropic":
        from ai_docgen.llm.anthropic_client import AnthropicClient
        return AnthropicClient(...)
    elif provider == "deepseek":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(base_url="https://api.deepseek.com/v1", ...)
    elif provider == "alibaba":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", ...)
    elif provider == "zhipu":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(base_url="https://open.bigmodel.cn/api/paas/v4", ...)
    elif provider == "custom":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(...)  # 用户自行配置 base_url
    elif provider == "ollama":
        from ai_docgen.llm.ollama_client import OllamaClient
        return OllamaClient(...)
```

**OpenAI 兼容协议**: DeepSeek、阿里云通义千问、智谱 GLM 均兼容 OpenAI Chat Completions API，直接复用 `OpenAIClient`，通过 `base_url` 区分。

**Anthropic Prompt Caching**: 当 `cache_control: true` 且文本长度 ≥ `min_cacheable_chars`（默认 1500）时，system prompt 包装为 `cache_control: {type: ephemeral}` 块，复用已缓存的前缀。

**OpenAI Prompt Caching**: 当 `prompt_cache_key` 存在时传入 API，支持 DeepSeek 等兼容服务。

```python
def _split_messages(self, messages):
    system = None
    chat_messages = []
    for m in messages:
        if m.role == "system":
            system = m.content
        else:
            chat_messages.append({"role": m.role, "content": m.content})
    return system, chat_messages
```

### 4.2 RAG 管线

**切分**: 使用 `langchain_text_splitters.RecursiveCharacterTextSplitter`，分隔符按优先级：`\n\n` > `\n` > `. ` > ` ` > `""`。chunk_size=1000, overlap=200。

**嵌入**: 支持两种 Provider：
- `OpenAIEmbedder`: 调用 `text-embedding-3-small`，批量处理
- `LocalEmbedder`: 使用 `sentence-transformers` 的 `all-MiniLM-L6-v2`，完全离线

**存储**: ChromaDB `PersistentClient`，数据持久化到 `./data/chroma`。使用 cosine similarity。

**检索流程**:
```python
query_embedding = self._embedder.embed_query(query)
results = self._store.search(query_embedding, top_k=5, score_threshold=0.3)
# 格式化为 "[Reference 1 (score=0.85, source=xxx)]\n{chunk_text}"
```

### 4.3 Agent 流水线

**基类设计**:
```python
class BaseAgent:
    name: str = "base"
    system_prompt_template: str = "You are a helpful assistant."

    def __init__(self, llm: LLMClient, prompt_manager: PromptManager | None = None):
        self.llm = llm
        self.prompt_manager = prompt_manager

    def get_system_prompt(self, context: AgentContext) -> str:
        # 1. 尝试 PromptManager YAML 模板（Jinja2 渲染）
        # 2. 回退到硬编码 system_prompt_template
        ...

    def run(self, context: AgentContext) -> str:
        user_prompt = self.build_user_prompt(context)
        messages = [system_message(self.get_system_prompt(context)), user_message(user_prompt)]
        return self.llm.complete(messages)
```

**上下文传递**: 每个 Agent 的 `build_user_prompt()` 按需拼接 `AgentContext` 中前序 Agent 的输出：

| Agent | 读取的上下文字段 | 写入字段 |
|-------|----------------|---------|
| RequirementAnalyzer | idea, rag_context | urs |
| ResearchAgent | idea, urs, rag_context | fsd |
| PRDGenerator | idea, urs, fsd | prd |
| TechDesignAgent | idea, urs, fsd, prd | hld |
| DocsAgent | idea, urs, fsd, prd, hld | lld |

**容错机制**:
```python
for attempt in range(max_retries + 1):
    try:
        output = agent.run(context)
        break
    except Exception as e:
        last_error = e
else:
    result.outputs[name] = f"<!-- Generation failed: {last_error} -->"
    result.success = False
```

### 4.4 文档输出

**Renderer**: 将各 Agent 的 Markdown 输出写入独立文件，编号排序：
- `01_user_requirement_specification.md` / `01_用户需求说明.md` (URS)
- `02_product_requirement_document.md` / `02_产品需求文档.md` (PRD)
- `03_functional_specification.md` / `03_功能规格说明.md` (FSD)
- `04_high_level_design.md` / `04_概要设计说明.md` (HLD)
- `05_low_level_design.md` / `05_详细设计说明.md` (LLD)
- `full_document.md` / `完整文档.md`（合并版）

**HTML 导出**: `markdown` 库 + 内联 CSS 样式，生成自包含 HTML 文件。

**PDF 导出**: 先生成 HTML，再用 WeasyPrint 转换为 PDF。支持 A4 页面、页码、中文字体。

### 4.5 任务管理

```python
class TaskManager:
    _tasks: dict[str, Task]           # 进程内存储
    _executor: ThreadPoolExecutor     # 后台执行器

    def run_pipeline(self, task_id, fn):
        def _run():
            task.status = TaskStatus.RUNNING
            try:
                result = fn(task)
                task.status = TaskStatus.COMPLETED
            except Exception as e:
                task.status = TaskStatus.FAILED
                task.error = str(e)
        self._executor.submit(_run)
```

全局单例模式，CLI 和 API 共享同一个 TaskManager 实例。

### 4.6 提示词模板管理（PromptManager）

```python
class PromptManager:
    # YAML 外部模板目录结构
    # config/prompts/
    #   _global.yaml              ← 模型分组别名（gpt/claude/deepseek/qwen/glm）
    #   requirement_analyzer.yaml
    #   prd_generator.yaml
    #   research_agent.yaml
    #   tech_design_agent.yaml
    #   docs_agent.yaml
    #   _optimized/              ← LLM 优化的提示词（自动生成）
    #     requirement_analyzer/
    #       gpt-4o.yaml
    #       claude-sonnet-4.yaml

    def resolve_template(self, agent_name, model) -> PromptTemplate:
        # 6 步优先级解析：
        # 1. _optimized/{agent}/{model}.yaml（LLM 优化版本）
        # 2. 精确匹配 agent YAML 中的 model key
        # 3. 前缀匹配（最长优先）
        # 4. 分组匹配（_global.yaml model_groups）
        # 5. "default" key
        # 6. 硬编码 fallback

    def render(self, template, variables) -> str:
        # Jinja2 渲染，支持 {{date}}, {{project_name}}, {{idea}} 等变量
        # 启用缓存时使用 LRU（上限 256 条），cache key = sha256(variables)
```

### 4.7 提示词优化器（PromptOptimizer）

```python
class PromptOptimizer:
    # 使用 meta-LLM 为指定 Agent + 模型生成优化提示词
    def optimize(self, agent_name, target_model) -> OptimizationResult: ...
    def optimize_all(self, target_model) -> list[OptimizationResult]:
        # ThreadPoolExecutor 并发优化所有 5 个 Agent
```

### 4.8 项目管理（Harness Engineering）

```python
# ProjectRegistry — 项目注册与版本管理
reg = ProjectRegistry(base_dir="./projects")
p = reg.create_project(name="任务管理系统", description="...")
ver = reg.get_latest_version(project_id)
next_version = ver.version + 1 if ver else 1

# Orchestrator 三种运行模式
orchestrator.run(idea)                          # 首次生成
orchestrator.run_full_with_history(idea, previous_docs)  # 全量重生成
orchestrator.run_incremental(idea, existing_docs)       # 增量补充
```

---

## 5. 数据库设计

### 5.1 ChromaDB Schema

无需显式建表，ChromaDB 自动管理。逻辑 Schema：

```
Collection: knowledge_base
├── id: str          (chunk_id, 如 "doc.md_0")
├── embedding: []float  (向量，维度取决于嵌入模型)
├── document: str    (chunk 文本内容)
└── metadata: dict
    ├── source: str  (来源文件路径或 URL)
    ├── title: str   (文档标题)
    ├── chunk_index: int  (在原文中的块序号)
    └── [其他可选字段: file_type, size, repo, branch, ...]
```

### 5.2 任务状态（进程内存）

不使用数据库，TaskManager 维护一个 `dict[str, Task]`：
- 服务重启后任务状态丢失（设计为单次生成任务，可接受）
- 未来可切换到 Redis 存储，接口不变

---

## 6. 安全设计

### 6.1 密钥管理

```
.env 文件（不进版本控制）
  └── OPENAI_API_KEY=sk-xxx
  └── ANTHROPIC_API_KEY=sk-ant-xxx
  └── DEEPSEEK_API_KEY=sk-xxx
  └── ALIBABA_API_KEY=sk-xxx
  └── ZHIPU_API_KEY=xxx
  └── CUSTOM_API_KEY=sk-xxx

config/default.yaml（进版本控制）
  └── 只存 "api_key_env: OPENAI_API_KEY"（环境变量名，非值）

代码读取:
  api_key = os.getenv(config.llm.openai.api_key_env)
```

### 6.2 输入校验

- FastAPI 自动校验请求体（Pydantic Schema）
- CLI 参数通过 Typer 类型系统校验
- 不执行用户输入的任何代码

### 6.3 网络安全

- CORS 可配置，默认允许所有（适合内网部署场景）
- 不暴露任何系统路径信息
- 错误消息不包含内部堆栈（生产模式）

---

## 7. 部署架构

### 7.1 Docker 多阶段构建

```dockerfile
# Stage 1: Frontend
FROM node:20-slim AS frontend
WORKDIR /app/webui
COPY webui/package.json webui/package-lock.json* ./
RUN npm ci
COPY webui/ .
RUN npm run build

# Stage 2: Python Builder
FROM python:3.12-slim AS builder
COPY pyproject.toml .
RUN pip install --no-cache-dir .

# Stage 3: Runtime
FROM python:3.12-slim
RUN apt-get install -y libpango-1.0-0 libpangocairo-1.0-0 ...
COPY --from=builder /usr/local/lib/python3.12/site-packages ...
COPY src/ src/
COPY config/ config/
COPY templates/ templates/
COPY --from=frontend /app/webui/dist /app/webui/dist
CMD ["uvicorn", "ai_docgen.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 7.2 Docker Compose

```yaml
services:
  ai-docgen:
    build: .
    ports: ["8000:8000"]
    volumes:
      - ./data:/app/data      # ChromaDB 持久化
      - ./output:/app/output  # 生成的文档
      - ./config:/app/config  # 配置文件
    env_file: [.env]

  # ollama (可选)
  # ollama:
  #   image: ollama/ollama:latest
  #   ports: ["11434:11434"]
```

### 7.3 环境变量配置

| 变量 | 用途 | 示例 |
|------|------|------|
| `OPENAI_API_KEY` | OpenAI API 密钥 | `sk-xxx` |
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 | `sk-ant-xxx` |
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 | `sk-xxx` |
| `ALIBABA_API_KEY` | 阿里云 DashScope 密钥 | `sk-xxx` |
| `ZHIPU_API_KEY` | 智谱 GLM 密钥 | `xxx` |
| `CUSTOM_API_KEY` | 自定义服务密钥 | `sk-xxx` |
| `AIDOCS_LLM__PROVIDER` | 切换 LLM 后端 | `deepseek` |
| `AIDOCS_LLM__MODEL` | 指定模型名 | `deepseek-chat` |
| `AIDOCS_OUTPUT__OUTPUT_DIR` | 输出目录 | `/data/output` |

---

## 8. 测试方案

### 8.1 测试分层

```
tests/
├── test_llm/
│   └── test_factory.py          ← 配置加载、YAML 解析、ENV 覆盖
├── test_rag/
│   ├── test_chunker.py          ← 文本切分、空文本、元数据传递
│   ├── test_store.py            ← ChromaDB 增删查、向量搜索
│   └── test_ingestors.py        ← 本地文件扫描、目录过滤
├── test_agents/
│   └── test_orchestrator.py     ← 流水线执行、上下文传递、容错
├── test_api/
│   └── test_generate.py         ← FastAPI 端点、健康检查、任务查询
└── test_output/
    └── test_exporters.py        ← Markdown 渲染、HTML 生成、文件输出
```

### 8.2 Mock 策略

- **LLM Mock**: `MockLLM` 类根据 system_prompt 关键词返回对应格式的预设响应
- **ChromaDB**: 使用 `tmp_path` 临时目录，测试间隔离
- **API 测试**: FastAPI `TestClient`，无需启动服务

### 8.3 当前测试覆盖（29 个测试）

| 模块 | 测试数 | 覆盖内容 |
|------|--------|---------|
| config | 5 | 默认值、YAML 加载、CLI 覆盖、ENV 覆盖、Schema |
| RAG | 10 | 切分（4）、存储（3）、导入（3） |
| agents | 5 | 全流水线、上下文传递、进度回调、错误处理、部分失败 |
| output | 5 | 文件生成（英文/中文）、内容合并（英文/中文）、HTML 渲染 |
| API | 4 | 健康检查、404、知识源列表、生成端点 |

---

## 9. Web UI 设计

### 9.1 技术选型

| 选型 | 理由 |
|------|------|
| React 18 | 生态成熟，组件库丰富 |
| TypeScript | 类型安全，减少运行时错误 |
| Vite | 构建速度快，开发体验好 |
| Ant Design | 企业级 UI 组件库，适合后台管理界面 |
| TanStack Query | 数据获取 + 轮询，替代手写 useEffect |
| Axios | HTTP 客户端，请求拦截器 |

### 9.2 页面结构

| 页面 | 路径 | 功能 |
|------|------|------|
| Dashboard | `/` | 输入想法、选择模型/格式、触发生成 |
| GenerationProgress | `/progress/:taskId` | 5 步进度指示、实时轮询、自动跳转 |
| DocumentViewer | `/documents/:taskId` | 文件列表、Markdown 预览、下载 |
| KnowledgeBase | `/knowledge` | 数据源管理、统计、导入/删除 |
| Settings | `/settings` | LLM 配置查看和编辑 |
| TaskHistory | `/history` | 任务历史表格，每 10 秒自动刷新 |

### 9.3 前后端交互

- 开发模式：Vite dev server 代理 `/api` 到 `localhost:8000`
- 生产模式：FastAPI 挂载 `webui/dist` 静态文件，SPA fallback
- 所有 API 调用通过 `/api` 前缀，前端 Axios baseURL 设为 `/api`
- 任务轮询使用 TanStack Query `refetchInterval`，2 秒间隔，完成自动停止

### 9.4 构建集成

Dockerfile 三阶段构建：Node 构建前端 → Python 构建后端 → Runtime 复制两者产物。

---

## 10. 扩展点设计

### 10.1 新增 LLM 后端

```python
# 1. 实现 LLMClient Protocol
class MyCustomClient:
    provider = "custom"
    model = "my-model"
    def complete(self, messages, **kwargs) -> str: ...
    def stream(self, messages, **kwargs) -> Iterator[str]: ...

# 2. 在 factory.py 添加分支
elif provider == "custom":
    return MyCustomClient(...)

# 3. 在 config.py 添加 ProviderConfig
```

### 10.2 新增数据源

```python
# 1. 实现 BaseIngestor Protocol
class MyIngestor:
    def ingest(self) -> Iterator[Document]:
        yield Document(content=..., metadata=..., source=..., title=...)

# 2. 在 ingestors/__init__.py 的 get_ingestor() 添加分支
```

### 10.3 新增 Agent

```python
# 1. 继承 BaseAgent
class SecurityReviewAgent(BaseAgent):
    name = "security_review"
    system_prompt = "You are a security expert..."
    def run(self, context) -> str: ...

# 2. 在 orchestrator.py 的 agents 列表中注册
self.agents.append(("security_review", SecurityReviewAgent(llm)))
```

### 10.4 新增 Web UI 页面

```typescript
// 1. 在 src/pages/ 创建新页面组件
// 2. 在 App.tsx 添加 Route
<Route path="my-page" element={<MyPage />} />
// 3. 在 Sidebar.tsx 添加菜单项
{ key: '/my-page', icon: <MyIcon />, label: '我的页面' }
```

---

## 11. 性能优化

### 11.1 已实现优化

- **懒加载**: LLM 客户端和 Embedder 仅在需要时实例化
- **批量嵌入**: `embedder.embed(texts)` 一次性处理多条文本，减少 API 调用次数
- **摘要截断**: 后序 Agent 只读取前序输出的前 1000-2000 字符，避免上下文窗口溢出
- **线程池**: 后台执行不阻塞 API 响应
- **前端 SPA**: 单页应用无刷新切换，Vite 按需加载

### 11.2 未来优化方向

- **流式输出**: CLI 和 API 支持 SSE，实时展示 Agent 生成过程
- **并行独立步骤**: ResearchAgent 和 RequirementAnalyzer 在某些场景可以并行
- **缓存**: 相同想法的 RAG 查询结果可缓存
- **异步 LLM**: 使用 `asyncio` 替代线程池，减少上下文切换开销
- **前端代码分割**: 使用动态 import 减小首屏 bundle 体积
