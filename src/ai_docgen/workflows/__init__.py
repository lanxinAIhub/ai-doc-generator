"""Workflow system for customizable document generation pipelines."""

from ai_docgen.workflows.models import (
    WorkflowNode,
    WorkflowEdge,
    WorkflowDefinition,
    WorkflowExecutionResult,
)

from ai_docgen.workflows.presets import (
    PRESET_WORKFLOWS,
    get_preset_workflow,
    list_preset_workflows,
    get_preset_workflow_by_id,
)

from ai_docgen.workflows.engine import WorkflowEngine

from ai_docgen.workflows.plugins import (
    register_agent,
    register_node_config,
    get_agent_class,
    get_node_config,
    list_registered_agents,
    list_registered_nodes,
    workflow_agent,
    get_plugin_registry,
)

from ai_docgen.workflows.compat import (
    LEGACY_DOC_TYPE_TO_NODE_ID,
    LEGACY_OUTPUT_FIELD_TO_DOC_TYPE,
    LEGACY_AGENT_TO_AGENT_TYPE,
    DOC_KEYS,
    DOC_SHORT_LABELS,
    DOC_LABELS,
    get_legacy_doc_label,
    get_legacy_doc_short_label,
    is_legacy_agent,
    normalize_agent_type,
)

from ai_docgen.workflows.registry import WorkflowRegistry, get_workflow_registry

__all__ = [
    # Models
    "WorkflowNode",
    "WorkflowEdge",
    "WorkflowDefinition",
    "WorkflowExecutionResult",
    # Presets
    "PRESET_WORKFLOWS",
    "get_preset_workflow",
    "list_preset_workflows",
    "get_preset_workflow_by_id",
    # Engine
    "WorkflowEngine",
    # Plugins
    "register_agent",
    "register_node_config",
    "get_agent_class",
    "get_node_config",
    "list_registered_agents",
    "list_registered_nodes",
    "workflow_agent",
    "get_plugin_registry",
    # Compatibility
    "LEGACY_DOC_TYPE_TO_NODE_ID",
    "LEGACY_OUTPUT_FIELD_TO_DOC_TYPE",
    "LEGACY_AGENT_TO_AGENT_TYPE",
    "DOC_KEYS",
    "DOC_SHORT_LABELS",
    "DOC_LABELS",
    "get_legacy_doc_label",
    "get_legacy_doc_short_label",
    "is_legacy_agent",
    "normalize_agent_type",
    # Registry
    "WorkflowRegistry",
    "get_workflow_registry",
]
