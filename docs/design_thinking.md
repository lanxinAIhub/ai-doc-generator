# 设计思考过程记录

> 记录在构建 AI Agent 文档自动生成系统过程中的关键思考、决策路径和权衡考量。

---

## 一、最初的问题定义

### 出发点

用户需求描述为：「构建一个自研、可部署的 AI Agent 系统，可以从 RAG 中获取其他项目的相关文档信息分析偏好数据，然后用来从一句模糊想法自动产出结构化产品与技术文档。」

这句话包含了三个核心技术能力：
1. **RAG**: 从已有项目文档中检索相关信息
2. **偏好分析**: 理解团队的技术偏好和历史模式
3. **文档生成**: 将模糊想法转化为结构化文档

### 核心问题拆解

第一个需要回答的问题是：一个「模糊想法」到「完整文档」的转化过程，到底经历了哪些中间步骤？

分析：
- 一个模糊想法（如 "做一个远程团队的任务管理应用"）信息密度很低
- 它隐含了：目标用户、核心功能、技术约束、商业模式等多个维度
- 但这些维度需要被「展开」才能作为文档的输入
- 展开的过程就是 Agent 的工作

所以流水线的第一步不是生成文档，而是**理解需求**。

---

## 二、Agent 流水线的设计

### 为什么是 5 个 Agent 而不是 1 个？

初始考虑过用一个超级 Agent 完成所有工作。但这样做有几个问题：

1. **Prompt 过长**: 一个 Prompt 需要同时指定需求分析规则、PRD 格式、技术方案规范、文档格式，容易冲突
2. **输出不可控**: 单个 Agent 的输出可能忽详忽略，某些部分跳过
3. **无法并行优化**: 如果 PRD 格式不满意，需要调整整个 Prompt，可能影响其他部分
4. **上下文窗口限制**: 5 份文档的完整 Prompt + 输出可能超过 LLM 上下文限制

拆分为 5 个 Agent 后：
- 每个 Agent 只关注一个阶段，Prompt 精准聚焦
- 每个 Agent 可以独立调试和优化
- 单个 Agent 失败不影响其他 Agent
- 每步只传递必要的上下文，而非全部历史

### 为什么是顺序而不是并行？

考虑过 CrewAI 风格的并行 Agent 框架。但分析发现：

```
需求分析 → 技术调研 → PRD → 技术设计 → 文档
    ↑          ↑        ↑        ↑       ↑
   输入依赖关系（每个 Agent 依赖前一个的输出）
```

这条链上不存在可以并行的分支。虽然 TechDesignAgent 和 DocsAgent 之间理论上可以部分并行，但 DocsAgent 需要 TechDesignAgent 的 API 设计来生成 API 文档，所以仍然有依赖。

结论：顺序流水线是自然选择，不需要引入并行的复杂度。

### Agent 间的上下文传递方式

有两种方案：

**方案 A**: 每个 Agent 输出 JSON，下一个 Agent 解析 JSON 后使用
- 优点：结构化，便于程序处理
- 缺点：LLM 生成 JSON 容易出格式错误，增加解析失败风险

**方案 B**: 每个 Agent 输出自由格式 Markdown，存入 AgentContext 的对应字段，下一个 Agent 按需拼接引用
- 优点：Markdown 是 LLM 最擅长的格式，失败率低
- 缺点：上下文传递不够结构化

选择方案 B。理由：
- 文档的最终输出格式就是 Markdown，Agent 直接产出 Markdown 是最自然的
- 减少一次格式转换（JSON → Markdown）就减少一次出错机会
- AgentContext 的字段设计已经提供了足够的结构化程度

---

## 三、RAG 系统的设计思考

### 为什么用 ChromaDB？

候选方案对比：

| 特性 | ChromaDB | Pinecone | Weaviate | Qdrant |
|------|----------|----------|----------|--------|
| 部署复杂度 | 零（进程内） | 高（SaaS） | 中（Docker） | 中（Docker） |
| 功能完整度 | 基础 | 完整 | 完整 | 完整 |
| 性能 | 中等 | 高 | 高 | 高 |
| Python 生态 | 优秀 | 优秀 | 优秀 | 优秀 |
| 自部署能力 | 强 | 弱（托管） | 中 | 中 |

关键决策点：
- 目标是「自部署」，Pinecone 作为 SaaS 不符合要求
- 团队规模小（5-10 人），知识库文档量 < 100 万条，ChromaDB 性能足够
- 零运维成本是最大的优势 — 不需要额外部署数据库服务
- 如果未来数据量增大，迁移到 Qdrant 的 API 变化很小

### Embedding Provider 的选择

支持两种：
- **OpenAI Embedding**（默认）: 效果好，但需要 API 调用，有成本
- **Local sentence-transformers**: 完全离线，零成本，但效果略差

设计为可切换的，用户按需选择。对于敏感数据场景，本地嵌入是必须的。

### 文本切分策略

选择 `RecursiveCharacterTextSplitter` 而非语义切分的理由：
1. 稳定性高，不会因为语义边界判断错误而产生异常切分
2. 速度快，无需加载额外模型
3. chunk_size=1000 + overlap=200 是经验值，在大多数场景下效果不错
4. 如果需要语义切分，可以后续添加，不影响现有流程

---

## 四、为什么不使用 LangChain？

这是一个需要慎重考虑的决定。LangChain 是当前 AI 领域最流行的框架之一。

### 用 LangChain 的好处

- Agent 框架开箱即用
- 社区活跃，文档丰富
- 与各种 LLM/向量库的集成现成

### 不用 LangChain的理由

1. **过度工程化**: 我们的 Agent 是固定流水线，不需要 LangChain 的动态工具调用、记忆管理、链式推理等功能。用 LangChain 相当于为了 10% 的功能引入 90% 的复杂度。

2. **依赖地狱**: LangChain 引入 50+ 传递依赖。每次 LangChain 更新都可能带来 breaking changes。我们的系统应该是一个长期稳定的产品，不应该被上游框架的变动牵着走。

3. **调试困难**: LangChain 的抽象层太多，出了问题很难定位到具体哪一层。自定义实现的代码路径完全透明。

4. **核心功能其实很简单**: LLM 调用本质上就是一个 HTTP 请求。我们的 LLMClient Protocol 只有 2 个方法，实现起来每个后端 ~100 行代码。LangChain 的 LLM 抽象反而增加了不必要的间接层。

5. **只用了一个子模块**: 实际上我们确实用了 `langchain-text-splitters`，因为它的 `RecursiveCharacterTextSplitter` 写得很好，而且这个包是独立的，不需要引入 LangChain 核心。

### 结论

采用「最小依赖」原则：只引入真正需要的子模块，不引入整个框架。

---

## 五、配置系统的设计

### 三层配置合并

为什么需要三层？

```
CLI 参数（最高优先级）  →  适合临时调试
环境变量               →  适合 Docker/K8s 部署，密钥管理
YAML 文件              →  适合团队共享的默认配置
```

实际场景：
- 开发时：改 YAML 文件，不改代码
- 部署时：通过环境变量注入 API Key 和 LLM Provider
- 调试时：CLI 参数临时切换模型

### pydantic-settings 的选择

对比了几个方案：
- `pydantic-settings`: 类型安全，自动 ENV 解析，支持嵌套
- `dynaconf`: 功能强大但配置复杂
- `python-dotenv` + 手动解析: 太原始

`pydantic-settings` 的 `env_nested_delimiter="__"` 功能特别有用，允许 `AIDOCS_LLM__PROVIDER=ollama` 这样的嵌套环境变量。

---

## 六、API 设计的思考

### 异步执行模型

`POST /generate` 不等待结果，而是返回 `task_id`，客户端轮询 `GET /tasks/{id}`。

为什么不用 WebSocket 或 SSE？
- 简单可靠，不需要维持长连接
- 轮询间隔可以客户端自定义
- 对于 CLI 场景，轮询足够（5 个 Agent，每秒轮询一次）
- 未来可以叠加 SSE，不需要改接口

### 为什么不使用 Celery？

LLM 调用是 I/O 密集型（网络等待），不是 CPU 密集型。Python 的 GIL 在 I/O 等待时会释放，所以线程池足够。

Celery 需要 Redis 或 RabbitMQ 作为消息代理，对于自部署场景增加了部署复杂度。`ThreadPoolExecutor` 是标准库提供的，零依赖。

接口设计上预留了扩展点 — `TaskManager` 的 `run_pipeline` 方法签名是 `fn(task) -> dict`，未来可以轻松替换为 Celery task 而不改 API 层代码。

### API 路径前缀

所有 API 端点统一放在 `/api` 前缀下。这样做的好处：
- Web UI 的静态文件和 API 路由天然分离
- Vite 开发代理只需代理 `/api` 路径
- 生产环境 FastAPI 先匹配 API 路由，其余 fallback 到 SPA

---

## 七、文档输出的设计

### Markdown 作为主格式

选择 Markdown 作为内部主格式的理由：
1. LLM 最擅长生成 Markdown，格式错误率最低
2. 可以轻松转换为 HTML、PDF、DOCX 等任何格式
3. 开发者友好，版本控制友好
4. 不需要额外的模板引擎（对比 DOCX 生成）

### 为什么 DocsAgent 的输出用分隔符拆分？

DocsAgent 需要一次生成三份文档（API 文档、部署方案、测试用例）。有两种方案：

**方案 A**: 让 DocsAgent 调用三次（每个文档一次 LLM 调用）
- 优点：输出分离干净
- 缺点：增加 2 次 LLM 调用，耗时和成本增加

**方案 B**: 一次调用生成所有内容，用分隔符拆分
- 优点：节省 2 次 LLM 调用
- 缺点：需要在 Prompt 中约定分隔符格式

选择方案 B。在 Prompt 中约定 `===SEPARATOR===` 分隔符，LLM 通常能很好地遵循这个格式。如果失败，整个输出会作为一份文档保存（降级但不失效）。

---

## 八、安全性的考虑

### API Key 管理

最重要的安全决策：**API Key 永远不进入配置文件**。

```
config/default.yaml  → 只存环境变量名: "api_key_env: OPENAI_API_KEY"
.env                 → 存实际值: "OPENAI_API_KEY=sk-xxx"
.gitignore           → 排除 .env
```

代码中读取方式：`os.getenv(config.llm.openai.api_key_env)`

这样做：
- 配置文件可以安全地进入版本控制
- 密钥泄露范围限制在 .env 文件
- 不同环境（开发/生产）可以使用不同的 Key

### 不向外部泄露数据

系统只与配置的 LLM API 进行通信，不向任何第三方服务发送数据。RAG 查询全部在本地 ChromaDB 中完成。

---

## 九、测试策略

### Mock LLM 的设计

测试 Agent 流水线时，不能真的调用 LLM API（成本高、速度慢、结果不确定）。

设计了 `MockLLM` 类：
```python
class MockLLM:
    def complete(self, messages, **kwargs):
        system = messages[0].content
        if "product manager" in system.lower():
            return "## Problem Statement\nTest problem"
        elif "architect" in system.lower():
            return "# Technical Design\n## Architecture\n..."
```

通过检查 system_prompt 中的关键词来判断是哪个 Agent 在调用，返回对应的预设响应。这样可以测试流水线的完整流程，而不需要真实的 LLM。

### 测试金字塔

```
          E2E 测试（少，手动验证）
             /\
            /  \
           /    \
      集成测试（API + 流水线）
         /\
        /  \
       /    \
    单元测试（配置/切分/存储）
```

大部分测试是单元测试（27 个中约 20 个），少量集成测试覆盖关键路径。

---

## 十、LLM 提供商扩展

### 为什么新增 DeepSeek / 阿里云 / 智谱？

国内用户使用 OpenAI 和 Anthropic 存在网络访问问题。同时国内 LLM 服务在中文理解和成本上有优势。

### 为什么它们都复用 OpenAIClient？

DeepSeek、阿里云 DashScope、智谱 GLM 均提供了 OpenAI 兼容的 Chat Completions API。这意味着：
- 不需要为每个提供商写独立的客户端（~100 行代码 × 3 = 300 行）
- 只需要在 factory.py 中添加 `elif` 分支，配置不同的 `base_url` 和 `api_key_env`
- 用户切换提供商时行为完全一致，无额外学习成本

### 为什么还需要一个「自定义」选项？

不同团队可能有自己部署的模型服务（如 vLLM、TGI 等暴露了 OpenAI 兼容 API）。自定义选项允许用户填入任意 `base_url`，无需修改代码即可接入。

---

## 十一、Web UI 的设计思考

### 为什么需要 Web UI？

CLI 对开发者友好，但产品经理和非技术用户更习惯图形界面。实际使用场景中：
- 产品经理想快速生成 PRD，但不想打开终端
- 团队成员想查看历史生成的文档，不想翻文件系统
- 管理知识库数据源需要可视化操作

### 技术方案选择

考虑了三种方案：

**方案 A: 纯 Jinja2 服务端渲染**
- 优点：零额外依赖，直接用已有的 Jinja2
- 缺点：交互体验差，每次操作都刷新页面，进度轮询需要手写 JS

**方案 B: React SPA + Ant Design**
- 优点：组件丰富，交互体验好，前后端分离开发
- 缺点：需要 Node.js 构建工具链，bundle 较大

**方案 C: 单页 HTML + CDN 引入 Alpine.js**
- 优点：一个文件搞定，部署简单
- 缺点：不适合复杂交互，组件库有限

选择方案 B。理由：
- 该系统面向团队使用，不是一次性工具，值得投入好的交互体验
- Ant Design 的组件（Steps 进度条、Table 表格、Form 表单）与需求高度匹配
- 前后端分离允许独立迭代，不互相阻塞
- 构建产物集成到 Docker 中，部署复杂度不增加

### 为什么选 Ant Design 而不是 Material UI？

- Ant Design 的中文文档和中文社区更好
- Ant Design 的组件风格更适合后台管理类应用
- Ant Design 5 的 CSS-in-JS 支持暗色模式切换，无需额外配置

### 为什么用 TanStack Query 而不是手写 useEffect？

任务状态轮询是整个 Web UI 的核心交互。手写 `useEffect` + `setInterval` 需要处理：
- 组件卸载时清理定时器
- 请求失败时的重试逻辑
- 请求完成时停止轮询
- 缓存和去重

TanStack Query 的 `refetchInterval` 内置了以上所有逻辑，只需要一行配置。

### 前端构建集成

Dockerfile 中添加 Node.js 构建阶段，将构建产物复制到 Python 运行时镜像。这样做：
- 用户不需要单独部署前端服务
- FastAPI 直接提供静态文件服务
- SPA fallback 通过 `StaticFiles(html=True)` 实现

---

## 十二、多语言支持的设计

### 为什么需要两种模式？

用户反馈："选择中文输出的还是英文的文档。"最初的实现只是在英文 prompt 末尾追加"请用中文输出"，效果很差——LLM 倾向于忽略弱指令。

分析后发现需要两种模式：

- **中文**: 纯中文 prompt，所有角色描述、格式模板、标签全部中文，确保 LLM 理解无需翻译
- **英文**: 纯英文 prompt，对称实现

### 为什么不用简单翻译？

直接翻译 prompt 存在问题：
- 专业术语翻译不一致（如 "PRD" vs "产品需求文档"）
- LLM 对中文角色描述的理解可能不如英文准确

### 实现方式

每个 Agent 维护两套 prompt 常量，`get_system_prompt(context)` 根据 `context.language` 二路分支。文件名和渲染标题在 `renderer.py` 中根据 language 参数切换。

---

## 十三、开发过程中的关键决策回顾

| 决策点 | 选择 | 当时的理由 | 现在的评价 |
|--------|------|-----------|-----------|
| 构建系统 | setuptools | 简单，Python 标准 | 正确，hatchling 在 Python 3.14 上有问题 |
| LLM 抽象 | 自定义 Protocol | 最小依赖 | 正确，代码量很小，扩展容易 |
| 向量库 | ChromaDB | 零运维 | 正确，开箱即用 |
| Agent 顺序 | 串行 | 依赖关系决定 | 正确，无过度设计 |
| 后台执行 | ThreadPool | I/O 密集 | 正确，足够应对当前场景 |
| 配置管理 | pydantic-settings | 类型安全 + 三层合并 | 正确，ENV 覆盖功能很实用 |
| PDF 导出 | WeasyPrint | 纯 Python | 正确，但系统依赖在某些环境安装较麻烦 |
| 测试策略 | Mock LLM | 成本和稳定性 | 正确，测试速度快且可复现 |
| 前端框架 | React + Ant Design | 组件丰富，交互好 | 正确，Steps/Table/Form 与需求高度匹配 |
| LLM 提供商扩展 | 复用 OpenAIClient | OpenAI 兼容协议 | 正确，零新增代码，仅配置变化 |
| API 前缀 | 统一 `/api` | 前后端分离 | 正确，代理和静态文件挂载更清晰 |
| 多语言 | 三套 prompt 常量 | 弱指令不可靠 | 正确，纯中文 prompt 效果显著好于追加指令 |
| 知识库分类 | category 参数传递 | 不同项目 KB 隔离 | 正确，检索精度提升 |
| 项目管理 | 项目+版本模型 | 持续迭代需求 | 正确，版本历史和 diff 是强需求 |
| 提示词管理 | YAML 外部模板 | 提示词与代码耦合 | 正确，支持 Jinja2 + 模型变体 + 在线管理 |
| Prompt Caching | cache_control / prompt_cache_key | 减少 token 消耗 | 正确，长 prompt 场景效果显著 |
| 提示词优化 | meta-LLM 自动优化 | 人工调优成本高 | 正确，ThreadPoolExecutor 并发生成 |
| 渲染缓存 | LRU OrderedDict 上限 256 | 防止内存泄漏 | 正确，缓存命中率高时效果显著 |

---

## 十四、知识库分类的设计思考

### 为什么需要分类？

早期的实现中，所有知识库文档存在同一个集合里。当系统管理多个项目时，技术调研会检索到不相关的项目文档，产生噪声。

两种方案对比：

| 方案 | 优点 | 缺点 |
|------|------|------|
| 分类隔离（选择） | 检索精度高，团队隔离自然 | 需要在调用时指定分类 |
| 命名空间隔离 | 不改 API | 实现复杂，检索时仍需过滤 |

选择分类隔离。理由：
- 多项目场景下精度提升显著
- 只需在 Retriever 构造时传 `category` 参数，改动最小
- 不指定分类时退化为全局检索（向后兼容）

### 实现方式

`Retriever` 构造时接收 `category` 参数，ChromaDB 查询时自动过滤 `metadata.category = category`。导入时 `category` 写入每个 chunk 的 metadata。

---

## 十五、Harness Engineering 的设计思考

### 为什么需要项目管理？

用户的反馈是："我已经生成了第一版文档，但客户的需求会变。每次变更都要重新生成全部文档，但我不确定新的技术方案和旧版有多大差异。"

这暴露了两个需求：
1. **版本历史**：每次生成保存完整快照
2. **差异对比**：任意两个版本之间展示变更内容

### 三种运行模式

| 模式 | 适用场景 | 实现方式 |
|------|---------|---------|
| `run()` | 首次生成 | 5 个 Agent 顺序执行 |
| `run_full_with_history()` | 全量重生成 | 5 个 Agent 执行，previous_docs 作为 context 传入 |
| `run_incremental()` | 增量补充 | 仅执行缺失文档的 Agent，保留已有文档 |

### 版本 diff 对比

方案选择：逐文档 diff，而非全文 diff。

理由：
- 6 份文档结构固定，每份有明确标签（如 `## 概要设计`）
- 逐文档 diff 精度更高，避免大段无关变更干扰
- 实现简单：基于 `difflib.SequenceMatcher`

---

## 十六、动态提示词优化的设计思考

### 为什么不用硬编码 prompt？

随着支持的模型增多（GPT/Claude/DeepSeek/Qwen/GLM），发现不同模型对 prompt 风格偏好差异很大：
- GPT-4o 偏好结构化、明确的格式指令
- Claude 偏好对话式、示例驱动
- DeepSeek 偏好简洁、步骤化

同一套 prompt 在不同模型上效果不同。

### 为什么选择 YAML 外部模板？

方案对比：

| 方案 | 改动成本 | 灵活性 | 管理方式 |
|------|---------|--------|---------|
| 代码常量 | 高（需改代码） | 低 | 无 |
| 数据库 | 中 | 高 | 需额外 DB |
| YAML 文件 | 低 | 高 | 文件系统 + API |
| 配置服务 | 低 | 高 | 独立服务 |

选择 YAML + API 管理。理由：
- 改动成本低，无需重新部署
- 支持 Jinja2 变量插值，模板可复用
- API 管理提供在线 CRUD，无需编辑文件
- LLM 优化器可以自动生成变体

### 6 步解析优先级

```
_optimized/{model}.yaml   → LLM 优化的最新版本（最优先）
精确匹配 key              → 用户手动指定的模型变体
前缀匹配                  → 支持 gpt-4o-mini 匹配 gpt-4o
分组匹配                  → 支持 claude-sonnet-4 匹配 claude
default                   → 无模型匹配时的默认模板
硬编码                    → 完全无 YAML 时的最终 fallback
```

这个设计确保：特定优化 > 通用默认 > 完全无配置。

### Prompt Caching 的取舍

Anthropic 的 `cache_control: ephemeral` 和 OpenAI 的 `prompt_cache_key` 都是利用已缓存的前缀 token 降低费用。

实现时的权衡：
- 缓存适合长 prompt（>1500 字符），短 prompt 反而增加 overhead
- Anthropic 需要显式包装 system message 为数组格式
- OpenAI 的 prompt_cache_key 是 API 参数，不改变 message 格式

最终实现：配置化（`cache.enabled`），不强制启用。
