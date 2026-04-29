"""Workflow endpoints — customizable document generation pipelines."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ai_docgen.agents.base import AgentContext
from ai_docgen.api.routes.utils import safe_path
from ai_docgen.config import load_config
from ai_docgen.llm.base import LLMClient
from ai_docgen.llm.factory import get_llm_client
from ai_docgen.output.renderer import render_workflow_result
from ai_docgen.projects.registry import get_project_registry
from ai_docgen.prompts.manager import PromptManager
from ai_docgen.task_manager import get_task_manager
from ai_docgen.workflows.engine import WorkflowEngine
from ai_docgen.workflows.execution_registry import WorkflowExecutionRegistry
from ai_docgen.workflows.models import WorkflowDefinition, WorkflowNode, WorkflowEdge
from ai_docgen.workflows.registry import get_workflow_registry

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_workflow_registry() -> WorkflowRegistry:
    return get_workflow_registry()


def _get_execution_registry() -> WorkflowExecutionRegistry:
    return WorkflowExecutionRegistry()


# Import here to avoid circular
from ai_docgen.workflows.registry import WorkflowRegistry


# ── Schemas ─────────────────────────────────────────────────────────────

class WorkflowNodeSchema(BaseModel):
    id: str = Field(..., description="节点唯一ID")
    name: str = Field(..., description="显示名称")
    description: str = Field("", description="节点描述")
    agent_type: str = Field("base", description="Agent类型")
    prompt_template: str = Field("", description="Prompt模板名称")
    llm_provider: str = Field("", description="LLM Provider覆盖")
    llm_model: str = Field("", description="LLM Model覆盖")
    rag_enabled: bool = Field(False, description="是否启用RAG")
    input_docs: list[str] = Field(default_factory=list, description="依赖的上游节点ID")
    output_field: str = Field("", description="输出字段名")
    output_doc_type: str = Field("", description="文档类型标识")
    timeout: int = Field(300, description="节点超时时间（秒）")
    retry_count: int = Field(0, description="重试次数")
    retry_delay: int = Field(5, description="重试延迟（秒）")
    metadata: dict[str, Any] = Field(default_factory=dict, description="扩展元数据")


class WorkflowEdgeSchema(BaseModel):
    from_node: str = Field(..., description="上游节点ID")
    to_node: str = Field(..., description="下游节点ID")


class WorkflowParameterSchema(BaseModel):
    name: str = Field(..., description="参数名称")
    label: str = Field("", description="显示标签")
    type: str = Field("string", description="类型: string, number, boolean, select")
    default: str = Field("", description="默认值")
    required: bool = Field(False, description="是否必填")
    options: list[str] = Field(default_factory=list, description="选项（select类型用）")
    description: str = Field("", description="参数描述")


class WorkflowCreateRequest(BaseModel):
    name: str = Field(..., description="工作流名称")
    description: str = Field("", description="工作流描述")
    tags: list[str] = Field(default_factory=list, description="标签列表")
    parameters: list[WorkflowParameterSchema] = Field(default_factory=list, description="输入参数")
    nodes: list[WorkflowNodeSchema] = Field(default_factory=list, description="节点列表")
    edges: list[WorkflowEdgeSchema] = Field(default_factory=list, description="依赖关系")


class WorkflowUpdateRequest(BaseModel):
    name: str | None = Field(None, description="工作流名称")
    description: str | None = Field(None, description="工作流描述")
    tags: list[str] | None = Field(None, description="标签列表")
    parameters: list[WorkflowParameterSchema] | None = Field(None, description="输入参数")
    nodes: list[WorkflowNodeSchema] | None = Field(None, description="节点列表")
    edges: list[WorkflowEdgeSchema] | None = Field(None, description="依赖关系")


class WorkflowResponse(BaseModel):
    id: str
    name: str
    project_id: str
    description: str
    version: int
    created_at: str
    updated_at: str
    is_preset: bool
    preset_id: str
    tags: list[str]
    parameters: list[WorkflowParameterSchema]
    nodes: list[WorkflowNodeSchema]
    edges: list[WorkflowEdgeSchema]


class WorkflowExecuteRequest(BaseModel):
    idea: str = Field(..., description="产品想法")
    language: str = Field("zh", description="输出语言")
    mode: str = Field("full", description="执行模式: full(全新生成) / incremental(增量更新)")
    config_overrides: dict | None = Field(None, description="配置覆盖")
    knowledge_category: str | None = Field(None, description="知识库分类")


class WorkflowExecuteResponse(BaseModel):
    task_id: str
    execution_id: str
    status: str
    message: str = ""


class ExecutionResponse(BaseModel):
    id: str
    workflow_id: str
    project_id: str
    workflow_name: str
    workflow_version: int
    idea: str
    language: str
    mode: str
    status: str
    created_at: str
    completed_at: str
    success: bool
    node_outputs: dict[str, str]
    errors: list[str]


class ExecutionSummary(BaseModel):
    id: str
    workflow_id: str
    project_id: str
    workflow_name: str
    workflow_version: int
    idea: str
    status: str
    created_at: str
    success: bool


class CompareResponse(BaseModel):
    execution_a: str
    execution_b: str
    workflow_id: str
    project_id: str
    workflow_name: str
    diffs: list[dict[str, Any]]


class WorkflowValidationResponse(BaseModel):
    valid: bool
    issues: list[str]
    warnings: list[str]


class WorkflowStatsResponse(BaseModel):
    total_executions: int
    success_count: int
    failure_count: int
    success_rate: float
    avg_duration: float
    min_duration: float
    max_duration: float


class ProjectStatsResponse(BaseModel):
    total_executions: int
    workflows_executed: int
    success_count: int
    failure_count: int
    success_rate: float


class WorkflowImportRequest(BaseModel):
    name: str = Field(..., description="工作流名称（可选，默认使用导入的名称）")
    workflow_json: dict[str, Any] = Field(..., description="工作流JSON定义")


# ── Helper functions ────────────────────────────────────────────────────

def _workflow_to_response(wf: WorkflowDefinition) -> WorkflowResponse:
    return WorkflowResponse(
        id=wf.id,
        name=wf.name,
        project_id=wf.project_id,
        description=wf.description,
        version=wf.version,
        created_at=wf.created_at,
        updated_at=wf.updated_at,
        is_preset=wf.is_preset,
        preset_id=wf.preset_id,
        tags=wf.tags,
        parameters=[
            WorkflowParameterSchema(
                name=p.name,
                label=p.label,
                type=p.type,
                default=p.default,
                required=p.required,
                options=p.options,
                description=p.description,
            )
            for p in wf.parameters
        ],
        nodes=[
            WorkflowNodeSchema(
                id=n.id,
                name=n.name,
                description=n.description,
                agent_type=n.agent_type,
                prompt_template=n.prompt_template,
                llm_provider=n.llm_provider,
                llm_model=n.llm_model,
                rag_enabled=n.rag_enabled,
                input_docs=n.input_docs,
                output_field=n.output_field,
                output_doc_type=n.output_doc_type,
                timeout=n.timeout,
                retry_count=n.retry_count,
                retry_delay=n.retry_delay,
                metadata=n.metadata,
            )
            for n in wf.nodes
        ],
        edges=[
            WorkflowEdgeSchema(from_node=e.from_node, to_node=e.to_node)
            for e in wf.edges
        ],
    )


def _req_node_to_node(n: WorkflowNodeSchema) -> WorkflowNode:
    return WorkflowNode(
        id=n.id,
        name=n.name,
        description=n.description,
        agent_type=n.agent_type,
        prompt_template=n.prompt_template,
        llm_provider=n.llm_provider,
        llm_model=n.llm_model,
        rag_enabled=n.rag_enabled,
        input_docs=n.input_docs,
        output_field=n.output_field,
        output_doc_type=n.output_doc_type,
        timeout=n.timeout,
        retry_count=n.retry_count,
        retry_delay=n.retry_delay,
        metadata=n.metadata,
    )


def _req_edge_to_edge(e: WorkflowEdgeSchema) -> WorkflowEdge:
    return WorkflowEdge(from_node=e.from_node, to_node=e.to_node)


# ── Routes: Workflows (project-scoped) ─────────────────────────────────

@router.get("/projects/{project_id}/workflows", response_model=list[WorkflowResponse])
async def list_workflows(project_id: str):
    """List all workflows for a project."""
    # Verify project exists
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    reg = _get_workflow_registry()
    workflows = reg.list_workflows(project_id=project_id)
    return [_workflow_to_response(wf) for wf in workflows]


@router.post("/projects/{project_id}/workflows", response_model=WorkflowResponse)
async def create_workflow(project_id: str, req: WorkflowCreateRequest):
    """Create a new workflow in a project."""
    # Verify project exists
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    reg = _get_workflow_registry()
    workflow = reg.create_workflow(
        project_id=project_id,
        name=req.name,
        description=req.description,
        nodes=[_req_node_to_node(n) for n in req.nodes],
        edges=[_req_edge_to_edge(e) for e in req.edges],
    )
    return _workflow_to_response(workflow)


@router.get("/projects/{project_id}/workflows/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(project_id: str, workflow_id: str):
    """Get a workflow definition."""
    reg = _get_workflow_registry()
    workflow = reg.get_workflow(workflow_id, project_id)
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")
    return _workflow_to_response(workflow)


@router.put("/projects/{project_id}/workflows/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(project_id: str, workflow_id: str, req: WorkflowUpdateRequest):
    """Update a workflow (creates a new version)."""
    reg = _get_workflow_registry()

    nodes = [_req_node_to_node(n) for n in req.nodes] if req.nodes is not None else None
    edges = [_req_edge_to_edge(e) for e in req.edges] if req.edges is not None else None

    workflow = reg.update_workflow(
        workflow_id=workflow_id,
        project_id=project_id,
        name=req.name,
        description=req.description,
        nodes=nodes,
        edges=edges,
    )
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")
    return _workflow_to_response(workflow)


@router.delete("/projects/{project_id}/workflows/{workflow_id}")
async def delete_workflow(project_id: str, workflow_id: str):
    """Delete a workflow."""
    reg = _get_workflow_registry()
    success = reg.delete_workflow(workflow_id, project_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")
    return {"message": "Workflow deleted successfully"}


# ── Routes: Executions ───────────────────────────────────────────────────

@router.get("/projects/{project_id}/workflows/{workflow_id}/executions", response_model=list[ExecutionSummary])
async def list_executions(project_id: str, workflow_id: str, limit: int = 50):
    """List execution history for a workflow."""
    exec_reg = _get_execution_registry()
    return exec_reg.list_executions(workflow_id=workflow_id, limit=limit)


@router.get("/executions/{execution_id}", response_model=ExecutionResponse)
async def get_execution(execution_id: str):
    """Get full execution details."""
    exec_reg = _get_execution_registry()
    execution = exec_reg.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")
    return execution


@router.get("/projects/{project_id}/workflows/{workflow_id}/executions/compare")
async def compare_executions(project_id: str, workflow_id: str, a: str = "", b: str = ""):
    """Compare two executions. Use 'a' and 'b' query params for execution IDs."""
    exec_reg = _get_execution_registry()

    if not a or not b:
        raise HTTPException(status_code=400, detail="Both 'a' and 'b' execution IDs are required")

    result = exec_reg.compare_executions(a, b)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.post("/projects/{project_id}/workflows/{workflow_id}/execute", response_model=WorkflowExecuteResponse)
async def execute_workflow(project_id: str, workflow_id: str, req: WorkflowExecuteRequest):
    """Execute a workflow and generate documents."""
    # Verify project exists
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    # Get workflow definition
    wf_reg = _get_workflow_registry()
    workflow = wf_reg.get_workflow(workflow_id, project_id)
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")

    # Load config
    cfg = load_config(overrides=req.config_overrides)

    # Create execution record
    exec_reg = _get_execution_registry()
    execution_id = exec_reg.create_execution(
        workflow_id=workflow_id,
        project_id=project_id,
        workflow_name=workflow.name,
        workflow_version=workflow.version,
        idea=req.idea,
        language=req.language,
        mode=req.mode,
        status="running",
    )

    # Get previous execution for incremental mode
    previous_execution = None
    if req.mode == "incremental":
        previous_execution = exec_reg.get_previous_execution(workflow_id, execution_id)

    # Create task
    task_manager = get_task_manager()
    task = task_manager.create_task(
        output_dir=cfg.output.output_dir,
        project_id=project_id,
        project_name=project.name,
        version=0,
        model=cfg.llm.model,
    )

    def run_workflow(t):
        # Build LLM factory function
        def llm_factory(provider: str | None = None, model: str | None = None) -> LLMClient:
            if provider or model:
                override_cfg = {"llm": {"provider": provider, "model": model or cfg.llm.model}}
                local_cfg = load_config(overrides=override_cfg)
                return get_llm_client(local_cfg.llm)
            return get_llm_client(cfg.llm)

        # Build retriever if knowledge_category is provided
        retriever = None
        if req.knowledge_category:
            try:
                from ai_docgen.rag.embedder import get_embedder
                from ai_docgen.rag.store import VectorStore
                from ai_docgen.rag.retriever import Retriever

                embedder = get_embedder(cfg.rag.embedding.provider, cfg.rag.embedding.model)
                store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
                retriever = Retriever(
                    embedder=embedder,
                    store=store,
                    top_k=cfg.rag.retriever.top_k,
                    score_threshold=cfg.rag.retriever.score_threshold,
                    category=req.knowledge_category,
                )
            except Exception as e:
                logger.warning("Failed to build retriever: %s", e)

        # Create engine
        prompt_manager = PromptManager(cfg.prompts.templates_dir) if cfg.prompts else None
        engine = WorkflowEngine(
            workflow=workflow,
            llm_factory=llm_factory,
            prompt_manager=prompt_manager,
            retriever=retriever,
        )

        # Build context
        project_summary = ""
        if previous_execution:
            # Use previous outputs as context for incremental mode
            project_summary = f"[Previous version context - {previous_execution.get('created_at', '')}]\n"
            for node_id, output in previous_execution.get("node_outputs", {}).items():
                project_summary += f"\n--- {node_id} ---\n{output[:2000]}..."

        context = AgentContext(
            idea=req.idea,
            language=req.language,
            project_name=project.name,
            project_summary=project_summary,
        )

        # Inject previous outputs if incremental
        if previous_execution:
            for node_id, output in previous_execution.get("node_outputs", {}).items():
                # Find the node to get its output_field
                for node in workflow.nodes:
                    if node.id == node_id and node.output_field:
                        context.set_output(node.output_field, output)
                        break

        # Progress callback
        def on_progress(node_name: str, completed: int, total: int, status: str):
            task_manager.update_progress(t.id, node_name, completed, total)

        # Execute
        result = engine.execute(context, progress_callback=on_progress)

        # Update execution record
        exec_reg.update_execution(
            execution_id=execution_id,
            status="completed" if result.success else "completed_with_errors",
            node_outputs=result.node_outputs,
            errors=result.errors,
            success=result.success,
        )

        # Save project version
        from ai_docgen.projects.models import ProjectVersion
        proj_versions = proj_reg.list_versions(project_id)
        latest_ver = max([v.version for v in proj_versions], default=0)
        new_version = latest_ver + 1

        project_version = ProjectVersion(
            version=new_version,
            project_id=project_id,
            idea=req.idea,
            mode=req.mode,
            created_at=datetime.now(timezone.utc).isoformat(),
            docs=result.node_outputs,
            errors=result.errors,
            success=result.success,
            task_id=task.id,
        )
        proj_reg.save_version(project_version)

        # Render outputs
        files = render_workflow_result(
            result=result,
            output_dir=t.output_dir,
            language=req.language,
            task_id=t.id,
            model_name=cfg.llm.model,
            project_name=project.name,
        )

        return {
            "files": {k: str(v) for k, v in files.items()},
            "success": result.success,
            "errors": result.errors,
            "node_outputs": result.node_outputs,
            "version": new_version,
        }

    task_manager.run_pipeline(task.id, run_workflow)

    return WorkflowExecuteResponse(
        task_id=task.id,
        execution_id=execution_id,
        status="running",
        message=f"Workflow started. Execution ID: {execution_id}. Use /api/tasks/{task.id} to check status.",
    )


# ── Routes: Workflow Validation ───────────────────────────────────────────

@router.post("/projects/{project_id}/workflows/validate", response_model=WorkflowValidationResponse)
async def validate_workflow(project_id: str, req: WorkflowCreateRequest):
    """Validate a workflow definition without saving it."""
    from ai_docgen.workflows.models import WorkflowDefinition, WorkflowParameter

    # Build temporary workflow
    workflow = WorkflowDefinition(
        id="temp",
        name=req.name,
        project_id=project_id,
        description=req.description,
        tags=req.tags,
        parameters=[WorkflowParameter(**p.model_dump()) for p in req.parameters],
        nodes=[_req_node_to_node(n) for n in req.nodes],
        edges=[_req_edge_to_edge(e) for e in req.edges],
    )

    validation = workflow.validate()
    return WorkflowValidationResponse(**validation)


# ── Routes: Templates ────────────────────────────────────────────────────

@router.get("/projects/{project_id}/workflows/templates", response_model=list[WorkflowResponse])
async def list_templates(project_id: str):
    """List available workflow templates."""
    # Verify project exists
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    # Return preset templates
    from ai_docgen.workflows.presets import list_preset_workflows
    templates = list_preset_workflows()
    return [_workflow_to_response(wf) for wf in templates]


@router.post("/projects/{project_id}/workflows/from-template", response_model=WorkflowResponse)
async def create_from_template(project_id: str, template_id: str, name: str = ""):
    """Create a workflow from a template."""
    # Verify project exists
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    # Get template
    from ai_docgen.workflows.presets import get_preset_workflow_by_id
    template = get_preset_workflow_by_id(template_id)
    if not template:
        raise HTTPException(status_code=404, detail=f"Template {template_id} not found")

    # Create workflow from template
    import uuid
    workflow_id = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc).isoformat()

    from ai_docgen.workflows.models import WorkflowDefinition
    workflow = WorkflowDefinition(
        id=workflow_id,
        name=name or f"{template.name} (副本)",
        project_id=project_id,
        description=template.description,
        version=1,
        created_at=now,
        updated_at=now,
        nodes=template.nodes,
        edges=template.edges,
        is_preset=False,
        tags=template.tags,
        parameters=template.parameters,
    )

    # Save workflow
    reg = _get_workflow_registry()
    workflow = reg.save_workflow(workflow)

    return _workflow_to_response(workflow)


# ── Routes: Clone, Export, Import ─────────────────────────────────────

@router.post("/projects/{project_id}/workflows/{workflow_id}/clone", response_model=WorkflowResponse)
async def clone_workflow(project_id: str, workflow_id: str):
    """Clone an existing workflow."""
    reg = _get_workflow_registry()
    original = reg.get_workflow(workflow_id, project_id)
    if not original:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")

    import uuid
    workflow_id_new = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc).isoformat()

    workflow = WorkflowDefinition(
        id=workflow_id_new,
        name=f"{original.name} (副本)",
        project_id=project_id,
        description=original.description,
        version=1,
        created_at=now,
        updated_at=now,
        nodes=original.nodes,
        edges=original.edges,
        is_preset=False,
        tags=original.tags,
        parameters=original.parameters,
    )

    workflow = reg.save_workflow(workflow)
    return _workflow_to_response(workflow)


@router.get("/projects/{project_id}/workflows/{workflow_id}/export")
async def export_workflow(project_id: str, workflow_id: str):
    """Export a workflow as JSON."""
    reg = _get_workflow_registry()
    workflow = reg.get_workflow(workflow_id, project_id)
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")

    return {
        "workflow": workflow.to_dict(),
        "exported_at": datetime.now(timezone.utc).isoformat(),
    }


@router.post("/projects/{project_id}/workflows/import", response_model=WorkflowResponse)
async def import_workflow(project_id: str, req: WorkflowImportRequest):
    """Import a workflow from JSON."""
    # Verify project exists
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    import uuid
    workflow_id = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc).isoformat()

    workflow_data = req.workflow_json
    workflow_data["id"] = workflow_id
    workflow_data["project_id"] = project_id
    workflow_data["version"] = 1
    workflow_data["created_at"] = now
    workflow_data["updated_at"] = now
    workflow_data["is_preset"] = False

    workflow = WorkflowDefinition.from_dict(workflow_data)

    # Override name if provided
    if req.name:
        workflow.name = req.name

    reg = _get_workflow_registry()
    workflow = reg.save_workflow(workflow)

    return _workflow_to_response(workflow)


# ── Routes: Statistics ──────────────────────────────────────────────────

@router.get("/projects/{project_id}/workflows/{workflow_id}/stats", response_model=WorkflowStatsResponse)
async def get_workflow_stats(project_id: str, workflow_id: str):
    """Get statistics for a workflow."""
    reg = _get_workflow_registry()
    workflow = reg.get_workflow(workflow_id, project_id)
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found in project {project_id}")

    exec_reg = _get_execution_registry()
    stats = exec_reg.get_workflow_stats(workflow_id)
    return WorkflowStatsResponse(**stats)


@router.get("/projects/{project_id}/stats", response_model=ProjectStatsResponse)
async def get_project_stats(project_id: str):
    """Get aggregated statistics for a project."""
    proj_reg = get_project_registry()
    project = proj_reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    exec_reg = _get_execution_registry()
    stats = exec_reg.get_project_stats(project_id)
    return ProjectStatsResponse(**stats)


# ── Routes: Execution Control ───────────────────────────────────────────

@router.post("/executions/{execution_id}/pause")
async def pause_execution(execution_id: str):
    """Pause a running execution."""
    exec_reg = _get_execution_registry()
    execution = exec_reg.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")

    if execution["status"] != "running":
        raise HTTPException(status_code=400, detail=f"Cannot pause execution in status: {execution['status']}")

    exec_reg.pause_execution(execution_id)
    return {"message": "Execution paused"}


@router.post("/executions/{execution_id}/resume")
async def resume_execution(execution_id: str):
    """Resume a paused execution."""
    exec_reg = _get_execution_registry()
    execution = exec_reg.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")

    if execution["status"] != "paused":
        raise HTTPException(status_code=400, detail=f"Cannot resume execution in status: {execution['status']}")

    exec_reg.resume_execution(execution_id)
    return {"message": "Execution resumed"}


@router.post("/executions/{execution_id}/cancel")
async def cancel_execution(execution_id: str):
    """Cancel an execution."""
    exec_reg = _get_execution_registry()
    execution = exec_reg.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")

    if execution["status"] not in ("running", "paused"):
        raise HTTPException(status_code=400, detail=f"Cannot cancel execution in status: {execution['status']}")

    exec_reg.cancel_execution(execution_id)
    return {"message": "Execution cancelled"}
