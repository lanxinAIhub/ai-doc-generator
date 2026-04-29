"""Preset workflow definitions."""

from ai_docgen.workflows.models import WorkflowDefinition, WorkflowNode, WorkflowEdge

# Full document generation workflow - 5 agents all execute
PRESET_FULL_DOCUMENT_FLOW = WorkflowDefinition(
    id="preset_full_document_flow",
    name="完整文档生成流程",
    description="生成完整的URS/PRD/FSD/HLD/LLD文档链",
    is_preset=True,
    preset_id="full_document_flow",
    nodes=[
        WorkflowNode(
            id="node_requirement_analyzer",
            name="需求分析",
            agent_type="RequirementAnalyzer",
            output_field="urs",
            output_doc_type="requirement_analyzer",
            input_docs=[],
        ),
        WorkflowNode(
            id="node_prd_generator",
            name="产品需求文档",
            agent_type="PRDGenerator",
            output_field="prd",
            output_doc_type="prd_generator",
            input_docs=["node_requirement_analyzer"],
        ),
        WorkflowNode(
            id="node_research_agent",
            name="功能规格说明",
            agent_type="ResearchAgent",
            output_field="fsd",
            output_doc_type="research_agent",
            rag_enabled=True,
            input_docs=["node_requirement_analyzer", "node_prd_generator"],
        ),
        WorkflowNode(
            id="node_tech_design_agent",
            name="概要设计",
            agent_type="TechDesignAgent",
            output_field="hld",
            output_doc_type="tech_design_agent",
            input_docs=["node_requirement_analyzer", "node_prd_generator", "node_research_agent"],
        ),
        WorkflowNode(
            id="node_docs_agent",
            name="详细设计",
            agent_type="DocsAgent",
            output_field="lld",
            output_doc_type="docs_agent",
            input_docs=["node_requirement_analyzer", "node_prd_generator", "node_research_agent", "node_tech_design_agent"],
        ),
    ],
    edges=[
        WorkflowEdge(from_node="node_requirement_analyzer", to_node="node_prd_generator"),
        WorkflowEdge(from_node="node_requirement_analyzer", to_node="node_research_agent"),
        WorkflowEdge(from_node="node_prd_generator", to_node="node_research_agent"),
        WorkflowEdge(from_node="node_requirement_analyzer", to_node="node_tech_design_agent"),
        WorkflowEdge(from_node="node_prd_generator", to_node="node_tech_design_agent"),
        WorkflowEdge(from_node="node_research_agent", to_node="node_tech_design_agent"),
        WorkflowEdge(from_node="node_requirement_analyzer", to_node="node_docs_agent"),
        WorkflowEdge(from_node="node_prd_generator", to_node="node_docs_agent"),
        WorkflowEdge(from_node="node_research_agent", to_node="node_docs_agent"),
        WorkflowEdge(from_node="node_tech_design_agent", to_node="node_docs_agent"),
    ],
)

# Quick requirements workflow - only URS and PRD
PRESET_QUICK_REQUIREMENTS = WorkflowDefinition(
    id="preset_quick_requirements",
    name="快速需求分析",
    description="仅生成URS和PRD，适合快速验证想法",
    is_preset=True,
    preset_id="quick_requirements",
    nodes=[
        WorkflowNode(
            id="node_requirement_analyzer",
            name="需求分析",
            agent_type="RequirementAnalyzer",
            output_field="urs",
            output_doc_type="requirement_analyzer",
            input_docs=[],
        ),
        WorkflowNode(
            id="node_prd_generator",
            name="产品需求文档",
            agent_type="PRDGenerator",
            output_field="prd",
            output_doc_type="prd_generator",
            input_docs=["node_requirement_analyzer"],
        ),
    ],
    edges=[
        WorkflowEdge(from_node="node_requirement_analyzer", to_node="node_prd_generator"),
    ],
)

# Preset workflow registry
PRESET_WORKFLOWS: dict[str, WorkflowDefinition] = {
    "full_document_flow": PRESET_FULL_DOCUMENT_FLOW,
    "quick_requirements": PRESET_QUICK_REQUIREMENTS,
}


def get_preset_workflow(preset_id: str) -> WorkflowDefinition | None:
    """Get a preset workflow by its preset_id."""
    return PRESET_WORKFLOWS.get(preset_id)


def list_preset_workflows() -> list[WorkflowDefinition]:
    """List all preset workflows."""
    return list(PRESET_WORKFLOWS.values())


def get_preset_workflow_by_id(workflow_id: str) -> WorkflowDefinition | None:
    """Get a preset workflow by its full ID (preset_xxx)."""
    for wf in PRESET_WORKFLOWS.values():
        if wf.id == workflow_id or wf.preset_id == workflow_id:
            return wf
    return None
