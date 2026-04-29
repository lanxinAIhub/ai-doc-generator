"""Pydantic request/response schemas for the API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    idea: str = Field(..., description="产品想法，可以是一句话的模糊描述")
    config_overrides: dict | None = Field(None, description="配置覆盖（可选）")
    output_formats: list[str] = Field(default=["markdown"], description="输出格式列表: markdown, pdf, html")
    language: str = Field(default="zh", description="输出语言: zh=中文, en=英文")
    knowledge_category: str | None = Field(None, description="知识库分类。null=保持默认行为, ''=不使用知识库, 'default'=默认分类, 其他值=指定分类")


class GenerateResponse(BaseModel):
    task_id: str
    status: str
    message: str = ""


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str  # pending | running | completed | failed
    progress: str = ""
    step: int = 0
    total_steps: int = 0
    error: str | None = None
    created_at: str | None = None
    project_id: str = ""
    project_name: str = ""
    version: int = 0
    model: str = ""


class IngestRequest(BaseModel):
    source: str = Field(..., description="数据源路径或 URL")
    type: str = Field("local", description="数据源类型: local/git/confluence/notion/feishu")
    spaces: list[str] = Field(default=[], description="空间/项目列表（Confluence/Feishu）")
    token_env: str | None = Field(None, description="Token 环境变量名")
    category: str = Field("default", description="知识库分类/项目名称")


class IngestResponse(BaseModel):
    status: str
    chunks_ingested: int = 0
    total_in_store: int = 0


class KnowledgeSourceInfo(BaseModel):
    name: str
    type: str
    path: str | None = None
    url: str | None = None


class KnowledgeCategoryInfo(BaseModel):
    name: str
    chunk_count: int = 0
