"""Backward compatibility mappings between legacy and workflow systems."""

# Legacy document type constants -> node IDs
LEGACY_DOC_TYPE_TO_NODE_ID = {
    "requirement_analyzer": "node_requirement_analyzer",
    "prd_generator": "node_prd_generator",
    "research_agent": "node_research_agent",
    "tech_design_agent": "node_tech_design_agent",
    "docs_agent": "node_docs_agent",
}

# Legacy output field names -> document types
LEGACY_OUTPUT_FIELD_TO_DOC_TYPE = {
    "urs": "requirement_analyzer",
    "prd": "prd_generator",
    "fsd": "research_agent",
    "hld": "tech_design_agent",
    "lld": "docs_agent",
}

# Legacy agent names -> agent types
LEGACY_AGENT_TO_AGENT_TYPE = {
    "requirement_analyzer": "RequirementAnalyzer",
    "prd_generator": "PRDGenerator",
    "research_agent": "ResearchAgent",
    "tech_design_agent": "TechDesignAgent",
    "docs_agent": "DocsAgent",
}

# Document keys as used in legacy system
DOC_KEYS = ("requirement_analyzer", "prd_generator", "research_agent", "tech_design_agent", "docs_agent")

DOC_SHORT_LABELS = {
    "requirement_analyzer": "URS",
    "prd_generator": "PRD",
    "research_agent": "FSD",
    "tech_design_agent": "HLD",
    "docs_agent": "LLD",
}

DOC_LABELS = {
    "requirement_analyzer": "用户需求说明（URS）",
    "prd_generator": "产品需求文档（PRD）",
    "research_agent": "功能规格说明（FSD）",
    "tech_design_agent": "概要设计（HLD）",
    "docs_agent": "详细设计（LLD）",
}


def get_legacy_doc_label(doc_key: str) -> str:
    """Get the display label for a legacy document type."""
    return DOC_LABELS.get(doc_key, doc_key)


def get_legacy_doc_short_label(doc_key: str) -> str:
    """Get the short label for a legacy document type."""
    return DOC_SHORT_LABELS.get(doc_key, doc_key.upper())


def is_legacy_agent(agent_name: str) -> bool:
    """Check if an agent name is a legacy agent."""
    return agent_name in LEGACY_AGENT_TO_AGENT_TYPE or agent_name in [
        "RequirementAnalyzer",
        "PRDGenerator",
        "ResearchAgent",
        "TechDesignAgent",
        "DocsAgent",
    ]


def normalize_agent_type(agent_type: str) -> str:
    """Normalize agent type to the canonical form."""
    if agent_type in LEGACY_AGENT_TO_AGENT_TYPE:
        # Convert legacy name to canonical type
        return LEGACY_AGENT_TO_AGENT_TYPE[agent_type]
    return agent_type
