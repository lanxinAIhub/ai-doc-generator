"""Plugin system for custom workflow nodes and agents."""

from __future__ import annotations

import logging
from typing import Any, Callable
from dataclasses import dataclass, field

from ai_docgen.agents.base import AgentContext, BaseAgent

logger = logging.getLogger(__name__)


@dataclass
class NodeConfig:
    """Configuration for a node in a workflow."""
    agent_type: str
    prompt_template: str = ""
    default_llm_provider: str = ""
    default_llm_model: str = ""
    rag_enabled: bool = False
    description: str = ""


# Agent class registry - for code-based custom agents
_AGENT_CLASS_REGISTRY: dict[str, type[BaseAgent]] = {}

# Configurable node registry - for config-based custom nodes
_CONFIGURABLE_NODE_REGISTRY: dict[str, NodeConfig] = {}


def register_agent(agent_name: str, agent_class: type[BaseAgent]) -> None:
    """Register a custom agent class.

    Usage:
        @register_agent("my_custom_agent")
        class MyCustomAgent(BaseAgent):
            name = "my_custom_agent"
            ...
    """
    _AGENT_CLASS_REGISTRY[agent_name] = agent_class
    logger.info("Registered custom agent: %s", agent_name)


def register_node_config(
    node_id: str,
    agent_type: str,
    prompt_template: str = "",
    default_llm_provider: str = "",
    default_llm_model: str = "",
    rag_enabled: bool = False,
    description: str = "",
) -> None:
    """Register a configurable node (no code required).

    Usage:
        register_node_config(
            node_id="my_custom_node",
            agent_type="base",  # Use base agent with custom prompt
            prompt_template="my_custom_prompt",
            description="Custom document generator",
        )
    """
    _CONFIGURABLE_NODE_REGISTRY[node_id] = NodeConfig(
        agent_type=agent_type,
        prompt_template=prompt_template,
        default_llm_provider=default_llm_provider,
        default_llm_model=default_llm_model,
        rag_enabled=rag_enabled,
        description=description,
    )
    logger.info("Registered configurable node: %s (agent_type=%s)", node_id, agent_type)


def get_agent_class(agent_name: str) -> type[BaseAgent] | None:
    """Get a registered agent class by name."""
    return _AGENT_CLASS_REGISTRY.get(agent_name)


def get_node_config(node_id: str) -> NodeConfig | None:
    """Get a registered node configuration by ID."""
    return _CONFIGURABLE_NODE_REGISTRY.get(node_id)


def list_registered_agents() -> list[str]:
    """List all registered agent names."""
    return list(_AGENT_CLASS_REGISTRY.keys())


def list_registered_nodes() -> list[str]:
    """List all registered configurable node IDs."""
    return list(_CONFIGURABLE_NODE_REGISTRY.keys())


# Decorator for convenient agent registration
def workflow_agent(name: str | None = None):
    """Decorator to register a custom agent class.

    Usage:
        @workflow_agent()
        class MyCustomAgent(BaseAgent):
            name = "my_custom_agent"
            ...

        @workflow_agent("custom_agent")
        class AnotherAgent(BaseAgent):
            name = "custom_agent"
            ...
    """
    def decorator(cls: type[BaseAgent]) -> type[BaseAgent]:
        agent_name = name or getattr(cls, "name", cls.__name__)
        register_agent(agent_name, cls)
        return cls
    return decorator


class WorkflowNodePluginRegistry:
    """Registry for workflow node plugins (both code-based and config-based)."""

    def __init__(self):
        self._agent_registry: dict[str, type[BaseAgent]] = dict(_AGENT_CLASS_REGISTRY)
        self._node_configs: dict[str, NodeConfig] = dict(_CONFIGURABLE_NODE_REGISTRY)

    def register_agent(self, agent_name: str, agent_class: type[BaseAgent]) -> None:
        """Register an agent class."""
        self._agent_registry[agent_name] = agent_class

    def register_node_config(
        self,
        node_id: str,
        agent_type: str,
        prompt_template: str = "",
        default_llm_provider: str = "",
        default_llm_model: str = "",
        rag_enabled: bool = False,
        description: str = "",
    ) -> None:
        """Register a configurable node."""
        self._node_configs[node_id] = NodeConfig(
            agent_type=agent_type,
            prompt_template=prompt_template,
            default_llm_provider=default_llm_provider,
            default_llm_model=default_llm_model,
            rag_enabled=rag_enabled,
            description=description,
        )

    def get_agent_class(self, agent_name: str) -> type[BaseAgent] | None:
        """Get an agent class by name."""
        return self._agent_registry.get(agent_name)

    def get_node_config(self, node_id: str) -> NodeConfig | None:
        """Get a node config by ID."""
        return self._node_configs.get(node_id)

    def is_registered(self, identifier: str) -> bool:
        """Check if an agent or node is registered."""
        return identifier in self._agent_registry or identifier in self._node_configs

    def list_agents(self) -> list[str]:
        """List all registered agent names."""
        return list(self._agent_registry.keys())

    def list_nodes(self) -> list[str]:
        """List all registered node IDs."""
        return list(self._node_configs.keys())

    def load_from_dict(self, config: dict[str, Any]) -> None:
        """Load configurations from a dictionary."""
        # Load agent registrations
        for agent_name, agent_data in config.get("agents", {}).items():
            if isinstance(agent_data, dict) and "class" in agent_data:
                # This would require importing the class dynamically
                logger.warning("Dynamic agent class loading not fully implemented: %s", agent_name)

        # Load node configurations
        for node_id, node_data in config.get("nodes", {}).items():
            if isinstance(node_data, dict):
                self.register_node_config(
                    node_id=node_id,
                    agent_type=node_data.get("agent_type", "base"),
                    prompt_template=node_data.get("prompt_template", ""),
                    default_llm_provider=node_data.get("default_llm_provider", ""),
                    default_llm_model=node_data.get("default_llm_model", ""),
                    rag_enabled=node_data.get("rag_enabled", False),
                    description=node_data.get("description", ""),
                )

    def to_dict(self) -> dict[str, Any]:
        """Export registry as dictionary."""
        return {
            "agents": {name: {"class": cls.__name__} for name, cls in self._agent_registry.items()},
            "nodes": {node_id: config.__dict__ for node_id, config in self._node_configs.items()},
        }


# Global registry instance
_global_registry = WorkflowNodePluginRegistry()


def get_plugin_registry() -> WorkflowNodePluginRegistry:
    """Get the global plugin registry instance."""
    return _global_registry


# Initialize with built-in agent mappings
# These map legacy agent names to their classes
from ai_docgen.agents.requirement_analyzer import RequirementAnalyzer
from ai_docgen.agents.prd_generator import PRDGenerator
from ai_docgen.agents.research_agent import ResearchAgent
from ai_docgen.agents.tech_design_agent import TechDesignAgent
from ai_docgen.agents.docs_agent import DocsAgent

_AGENT_CLASS_REGISTRY.update({
    "RequirementAnalyzer": RequirementAnalyzer,
    "PRDGenerator": PRDGenerator,
    "ResearchAgent": ResearchAgent,
    "TechDesignAgent": TechDesignAgent,
    "DocsAgent": DocsAgent,
    # Legacy names for compatibility
    "requirement_analyzer": RequirementAnalyzer,
    "prd_generator": PRDGenerator,
    "research_agent": ResearchAgent,
    "tech_design_agent": TechDesignAgent,
    "docs_agent": DocsAgent,
})
