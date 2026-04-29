"""Data models for the workflow system."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal


@dataclass
class WorkflowNode:
    """A single node in a workflow."""
    id: str  # Unique node ID, e.g., "node_1"
    name: str  # Display name, e.g., "需求分析"
    description: str = ""  # Node description
    agent_type: str = "base"  # Agent class name
    prompt_template: str = ""  # Prompt template name (empty = use default)
    llm_provider: str = ""  # LLM Provider override (empty = use global)
    llm_model: str = ""  # LLM Model override (empty = use global)
    rag_enabled: bool = False  # Whether to enable RAG
    input_docs: list[str] = field(default_factory=list)  # Upstream node IDs this node depends on
    output_field: str = ""  # Output field name in context
    output_doc_type: str = ""  # Document type identifier
    timeout: int = 300  # Timeout in seconds for this node
    retry_count: int = 0  # Number of retries on failure
    retry_delay: int = 5  # Delay between retries in seconds
    metadata: dict[str, Any] = field(default_factory=dict)  # Extended metadata

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "agent_type": self.agent_type,
            "prompt_template": self.prompt_template,
            "llm_provider": self.llm_provider,
            "llm_model": self.llm_model,
            "rag_enabled": self.rag_enabled,
            "input_docs": self.input_docs,
            "output_field": self.output_field,
            "output_doc_type": self.output_doc_type,
            "timeout": self.timeout,
            "retry_count": self.retry_count,
            "retry_delay": self.retry_delay,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowNode:
        return cls(
            id=data["id"],
            name=data["name"],
            description=data.get("description", ""),
            agent_type=data.get("agent_type", "base"),
            prompt_template=data.get("prompt_template", ""),
            llm_provider=data.get("llm_provider", ""),
            llm_model=data.get("llm_model", ""),
            rag_enabled=data.get("rag_enabled", False),
            input_docs=data.get("input_docs", []),
            output_field=data.get("output_field", ""),
            output_doc_type=data.get("output_doc_type", ""),
            timeout=data.get("timeout", 300),
            retry_count=data.get("retry_count", 0),
            retry_delay=data.get("retry_delay", 5),
            metadata=data.get("metadata", {}),
        )


@dataclass
class WorkflowEdge:
    """Represents a dependency between two nodes."""
    from_node: str  # Upstream node ID
    to_node: str  # Downstream node ID

    def to_dict(self) -> dict[str, str]:
        return {"from_node": self.from_node, "to_node": self.to_node}

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> WorkflowEdge:
        return cls(from_node=data["from_node"], to_node=data["to_node"])


@dataclass
class WorkflowParameter:
    """A parameter for workflow execution."""
    name: str
    label: str = ""  # Display label
    type: str = "string"  # string, number, boolean, select
    default: str = ""  # Default value
    required: bool = False
    options: list[str] = field(default_factory=list)  # For select type
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "label": self.label,
            "type": self.type,
            "default": self.default,
            "required": self.required,
            "options": self.options,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowParameter:
        return cls(
            name=data["name"],
            label=data.get("label", ""),
            type=data.get("type", "string"),
            default=data.get("default", ""),
            required=data.get("required", False),
            options=data.get("options", []),
            description=data.get("description", ""),
        )


@dataclass
class WorkflowDefinition:
    """Complete workflow definition."""
    id: str
    name: str
    project_id: str = ""  # Project this workflow belongs to
    description: str = ""
    version: int = 1
    created_at: str = ""
    updated_at: str = ""
    nodes: list[WorkflowNode] = field(default_factory=list)
    edges: list[WorkflowEdge] = field(default_factory=list)
    is_preset: bool = False  # Whether this is a preset (non-deletable)
    preset_id: str = ""  # Preset identifier
    tags: list[str] = field(default_factory=list)  # Tags for organization
    parameters: list[WorkflowParameter] = field(default_factory=list)  # Input parameters
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "project_id": self.project_id,
            "description": self.description,
            "version": self.version,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "is_preset": self.is_preset,
            "preset_id": self.preset_id,
            "tags": self.tags,
            "parameters": [p.to_dict() for p in self.parameters],
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowDefinition:
        return cls(
            id=data["id"],
            name=data["name"],
            project_id=data.get("project_id", ""),
            description=data.get("description", ""),
            version=data.get("version", 1),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            is_preset=data.get("is_preset", False),
            preset_id=data.get("preset_id", ""),
            tags=data.get("tags", []),
            parameters=[WorkflowParameter.from_dict(p) for p in data.get("parameters", [])],
            nodes=[WorkflowNode.from_dict(n) for n in data.get("nodes", [])],
            edges=[WorkflowEdge.from_dict(e) for e in data.get("edges", [])],
            metadata=data.get("metadata", {}),
        )

    def get_node(self, node_id: str) -> WorkflowNode | None:
        """Find a node by ID."""
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None

    def get_root_nodes(self) -> list[WorkflowNode]:
        """Get nodes with no dependencies (layer 0)."""
        dependent_nodes = {edge.to_node for edge in self.edges}
        return [n for n in self.nodes if n.id not in dependent_nodes]

    def validate(self) -> dict[str, Any]:
        """Validate the workflow DAG and return issues."""
        issues = []
        warnings = []

        # Check for empty workflow
        if not self.nodes:
            issues.append("Workflow has no nodes")

        # Check for duplicate node IDs
        node_ids = [n.id for n in self.nodes]
        if len(node_ids) != len(set(node_ids)):
            issues.append("Duplicate node IDs found")

        # Check all edges reference valid nodes
        valid_ids = set(node_ids)
        for edge in self.edges:
            if edge.from_node not in valid_ids:
                issues.append(f"Edge references non-existent source node: {edge.from_node}")
            if edge.to_node not in valid_ids:
                issues.append(f"Edge references non-existent target node: {edge.to_node}")

        # Check for cycles using DFS
        def has_cycle(node_id: str, visited: set, rec_stack: set) -> bool:
            visited.add(node_id)
            rec_stack.add(node_id)
            for edge in self.edges:
                if edge.from_node == node_id:
                    if edge.to_node in rec_stack:
                        return True
                    if edge.to_node not in visited:
                        if has_cycle(edge.to_node, visited, rec_stack):
                            return True
            rec_stack.remove(node_id)
            return False

        for node in self.nodes:
            if node.id not in visited:
                if has_cycle(node.id, set(), set()):
                    issues.append("Workflow contains a cycle")
                    break

        # Check for orphan nodes (not connected to any edge)
        connected_nodes = {e.from_node for e in self.edges} | {e.to_node for e in self.edges}
        for node in self.nodes:
            if node.id not in connected_nodes and len(self.nodes) > 1:
                warnings.append(f"Node '{node.name}' is not connected to any other node")

        # Check for nodes with no outgoing edges (dead ends, unless it's intentional)
        nodes_with_outgoing = {e.from_node for e in self.edges}
        for node in self.nodes:
            if node.id not in nodes_with_outgoing and len(self.edges) > 0:
                warnings.append(f"Node '{node.name}' has no outgoing connections")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
        }


@dataclass
class NodeExecutionLog:
    """Log entry for a single node execution."""
    node_id: str
    node_name: str
    status: Literal["pending", "running", "completed", "failed"] = "pending"
    started_at: str = ""
    completed_at: str = ""
    duration: float = 0  # Duration in seconds
    retries: int = 0
    error: str = ""
    input_data: dict[str, Any] = field(default_factory=dict)
    output_data: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_name": self.node_name,
            "status": self.status,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "duration": self.duration,
            "retries": self.retries,
            "error": self.error,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> NodeExecutionLog:
        return cls(
            node_id=data["node_id"],
            node_name=data.get("node_name", ""),
            status=data.get("status", "pending"),
            started_at=data.get("started_at", ""),
            completed_at=data.get("completed_at", ""),
            duration=data.get("duration", 0),
            retries=data.get("retries", 0),
            error=data.get("error", ""),
            input_data=data.get("input_data", {}),
            output_data=data.get("output_data", ""),
            metadata=data.get("metadata", {}),
        )


@dataclass
class WorkflowExecutionResult:
    """Result of a workflow execution."""
    execution_id: str
    workflow_id: str
    workflow_version: int
    status: Literal["pending", "running", "completed", "failed", "paused", "cancelled"] = "pending"
    started_at: str = ""
    completed_at: str = ""
    node_outputs: dict[str, str] = field(default_factory=dict)  # node_id -> output
    node_logs: list[NodeExecutionLog] = field(default_factory=list)  # Detailed node logs
    execution_params: dict[str, str] = field(default_factory=dict)  # Parameters used
    errors: list[str] = field(default_factory=list)
    success: bool = True

    def __post_init__(self):
        if not self.started_at:
            self.started_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "workflow_id": self.workflow_id,
            "workflow_version": self.workflow_version,
            "status": self.status,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "node_outputs": self.node_outputs,
            "node_logs": [log.to_dict() for log in self.node_logs],
            "execution_params": self.execution_params,
            "errors": self.errors,
            "success": self.success,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowExecutionResult:
        return cls(
            execution_id=data["execution_id"],
            workflow_id=data["workflow_id"],
            workflow_version=data.get("workflow_version", 1),
            status=data.get("status", "pending"),
            started_at=data.get("started_at", ""),
            completed_at=data.get("completed_at", ""),
            node_outputs=data.get("node_outputs", {}),
            node_logs=[NodeExecutionLog.from_dict(log) for log in data.get("node_logs", [])],
            execution_params=data.get("execution_params", {}),
            errors=data.get("errors", []),
            success=data.get("success", True),
        )
