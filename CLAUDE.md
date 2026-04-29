# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Doc Generator — an AI Agent system that generates structured product and technical documents (URS, PRD, FSD, HLD, LLD) from a vague product idea, powered by RAG and configurable LLMs.

## Commands

### Development
```bash
# Backend (Python >= 3.11)
pip install -e .

# Frontend (Node.js >= 18)
cd webui && npm install
```

### Run Services
```bash
# Backend API (port 8000)
python -m uvicorn ai_docgen.api.app:app --host 0.0.0.0 --port 8000 --reload

# Frontend dev server (port 5173)
cd webui && npm run dev

# Frontend production build
cd webui && npm run build
```

### Test
```bash
python -m pytest tests/ -v
# Single test file
python -m pytest tests/test_agents/test_orchestrator.py -v
# Single test
python -m pytest tests/test_agents/test_orchestrator.py::test_orchestrator_full_pipeline -v
```

### CLI
```bash
ai-docgen generate "做一个远程团队协作的任务管理应用"
ai-docgen ingest ./my-project --type local
ai-docgen info
ai-docgen chat
# Project subcommands
ai-docgen project create --name "项目名" --description "描述"
ai-docgen project list
ai-docgen project generate <project-id> "新增功能想法" --mode full
ai-docgen project versions <project-id>
ai-docgen project compare <project-id> --a 2 --b 3
```

### Docker
```bash
docker compose up -d
```

## Architecture

### Agent Pipeline (5-Agent Chain)

```
RequirementAnalyzer → ResearchAgent → PRDGenerator → TechDesignAgent → DocsAgent
       (URS)              (FSD)           (PRD)           (HLD)            (LLD)
```

Each agent writes output to the shared `AgentContext`. The `Orchestrator` (`src/ai_docgen/agents/orchestrator.py`) runs them sequentially. Key files:
- `src/ai_docgen/agents/base.py` — `BaseAgent` class and `AgentContext` dataclass
- `src/ai_docgen/agents/orchestrator.py` — `Orchestrator` class with `run()`, `run_full_with_history()`, `run_incremental()` methods

### Projects System

Projects (`src/ai_docgen/projects/`) enable iterative document generation with version history:
- `registry.py` — `ProjectRegistry` manages projects/versions on disk (JSON-backed)
- `models.py` — `Project`, `ProjectVersion`, `DOC_SHORT_LABELS`, mode constants (`MODE_FULL`, `MODE_INCREMENTAL`)
- `differ.py` — Version diff using `difflib.SequenceMatcher`

Output path format: `{output_dir}/{project_name}/v{version}_{task_id}/{model}/`

### API Routes

All under `/api` prefix (defined in `src/ai_docgen/api/app.py`):
- `generate.py` — document generation pipeline trigger + task polling
- `documents.py` — file preview/download
- `knowledge.py` — RAG knowledge base management (sources, stats, categories)
- `config.py` — configuration read/write
- `projects.py` — project CRUD + version management + file serving
- `prompts.py` — prompt template CRUD + optimization + reload

### Prompt System

`PromptManager` (`src/ai_docgen/prompts/manager.py`) manages YAML-based prompt templates.

File structure:
```
config/prompts/
├── default-zh.yaml        # All agents' default Chinese prompts (keyed by agent name)
├── default-en.yaml        # All agents' default English prompts
└── _optimized/
    └── {agent}/
        ├── {model}-zh.yaml   # LLM-optimized Chinese template
        └── {model}-en.yaml   # LLM-optimized English template
```

Resolution priority:
1. `_optimized/{agent}/{model}-{language}.yaml` — LLM-optimized version
2. `default-{language}.yaml[agent_name]` — default template

Variables passed to Jinja2 templates: `date`, `project_name`, `idea`, `language`, `urs`, `prd`, `fsd`, `hld`, `lld`, `rag_context`, `incremental_idea`, `previous_docs`, `project_summary`.

`PromptOptimizer` (`src/ai_docgen/prompts/optimizer.py`) uses a meta-LLM to generate optimized prompt variants, called via `POST /api/prompts/optimize`.

### Configuration

`load_config()` (`src/ai_docgen/config.py`) loads from (highest to lowest priority):
1. CLI flags
2. Environment variables (`AIDOCS_` prefix, `__` for nesting, e.g. `AIDOCS_LLM__PROVIDER=deepseek`)
3. `config/overrides.yaml` (written by Web UI settings page)
4. Custom YAML (`--config`)
5. `config/default.yaml`

### RAG

`src/ai_docgen/rag/` — ChromaDB-backed vector store with ingestors for: local files, git repos, Confluence, Notion, Feishu.

### Task Management

`TaskManager` (`src/ai_docgen/task_manager.py`) — in-process task tracker. Uses `ThreadPoolExecutor` for background pipeline execution. Task state is kept in memory (not persisted across restarts).

### LLM Providers

Configured in `LLMConfig` (`src/ai_docgen/config.py`):
- `openai`, `anthropic`, `deepseek`, `alibaba`, `zhipu`, `ollama`, `custom`
- Factory: `src/ai_docgen/llm/factory.py` → `get_llm_client()`

DeepSeek, Alibaba, and Zhipu all use `OpenAIClient` with different `base_url` values (OpenAI-compatible protocol). Anthropic uses its own client with `cache_control` support.

### Output Formats

`src/ai_docgen/output/` — Markdown, HTML, PDF export. `render_all()` in `renderer.py` generates files with language-specific filenames (e.g. `01_用户需求说明.md` or `01_user_requirement_specification.md`).

## Key Implementation Notes

- **No LangChain**: The system uses custom `LLMClient` Protocol (~2 methods: `complete`, `stream`). Only `langchain-text-splitters` is used as a dependency for `RecursiveCharacterTextSplitter`.
- **ChromaDB is in-process**: Zero-deployment vector store, data persisted to `./data/chroma`.
- **API Key security**: API keys are never in config files — only env var names (e.g. `api_key_env: "OPENAI_API_KEY"`).
- **YAML prompt templates**: All prompts are externalized to YAML. Hardcoded fallback exists if no YAML files are found.
- **Prompt Caching**: Anthropic `cache_control: {type: ephemeral}` supported when `prompts.cache.anthropic.enabled=true` and text length >= `min_cacheable_chars` (default 1500).
