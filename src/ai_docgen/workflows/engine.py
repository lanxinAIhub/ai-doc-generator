"""Workflow execution engine with DAG scheduling and parallel execution."""

from __future__ import annotations

import logging
import uuid
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Callable

from ai_docgen.agents.base import AgentContext
from ai_docgen.llm.base import LLMClient
from ai_docgen.prompts.manager import PromptManager
from ai_docgen.workflows.models import WorkflowDefinition, WorkflowNode, WorkflowExecutionResult

if TYPE_CHECKING:
    from ai_docgen.rag.retriever import Retriever

logger = logging.getLogger(__name__)


@dataclass
class NodeExecutionTask:
    """Represents a single node execution task."""
    node: WorkflowNode
    inputs: dict[str, str]  # Maps output_field -> content from upstream nodes


class WorkflowEngine:
    """Workflow execution engine supporting DAG topology and parallel execution.

    Execution model:
    1. Topological sort to determine node layers
    2. Execute each layer in parallel using ThreadPoolExecutor
    3. Wait for all nodes in a layer to complete before proceeding
    """

    def __init__(
        self,
        workflow: WorkflowDefinition,
        llm_factory: Callable[[str | None, str | None], LLMClient],
        prompt_manager: PromptManager | None = None,
        retriever: Retriever | None = None,
        max_workers: int = 4,
    ):
        self.workflow = workflow
        self.llm_factory = llm_factory
        self.prompt_manager = prompt_manager
        self.retriever = retriever
        self.max_workers = max_workers
        self._executor_map: dict[str, Any] = {}  # Lazy initialization

    def _get_executor_map(self) -> dict[str, Any]:
        """Lazy initialization of executor map."""
        if not self._executor_map:
            from ai_docgen.workflows.executors import get_executor
            self._executor_map = {node.id: get_executor(node) for node in self.workflow.nodes}
        return self._executor_map

    def _build_adjacency(self) -> tuple[dict[str, list[str]], dict[str, int]]:
        """Build adjacency list and in-degree map for topological sorting.

        Returns:
            adjacency: from_node -> [to_nodes]
            in_degree: node_id -> number of dependencies
        """
        adjacency = defaultdict(list)
        in_degree = {node.id: 0 for node in self.workflow.nodes}

        for edge in self.workflow.edges:
            adjacency[edge.from_node].append(edge.to_node)
            in_degree[edge.to_node] += 1

        return adjacency, in_degree

    def _topological_layers(self) -> list[list[str]]:
        """Compute topological ordering and group nodes into layers.

        Nodes in the same layer have no dependency between them and can run in parallel.

        Returns:
            List of layers, where each layer is a list of node IDs.
        """
        adjacency, in_degree = self._build_adjacency()

        # Track which layer each node belongs to
        node_layers: dict[str, int] = {}
        layers: list[list[str]] = []

        # Start with nodes that have no dependencies
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])

        while queue:
            current_layer = []
            next_queue = deque()

            while queue:
                node_id = queue.popleft()
                current_layer.append(node_id)

                # For each node this one feeds into, decrement in-degree
                for neighbor in adjacency[node_id]:
                    # The neighbor's layer is max(current node's layer + 1, existing layer)
                    new_layer = node_layers[node_id] + 1
                    if neighbor not in node_layers:
                        node_layers[neighbor] = new_layer
                        next_queue.append(neighbor)
                    else:
                        if new_layer > node_layers[neighbor]:
                            node_layers[neighbor] = new_layer
                            if neighbor not in next_queue:
                                next_queue.append(neighbor)

            if current_layer:
                layers.append(current_layer)

            queue = next_queue

        # Check for cycles
        if len(node_layers) != len(self.workflow.nodes):
            raise ValueError("Workflow contains a cycle and cannot be executed")

        # Reorganize into layer-ordered list
        max_layer = max(node_layers.values()) if node_layers else 0
        result_layers: list[list[str]] = [[] for _ in range(max_layer + 1)]
        for node_id, layer in node_layers.items():
            result_layers[layer].append(node_id)

        return result_layers

    def _collect_inputs(self, node_id: str, node_outputs: dict[str, str]) -> dict[str, str]:
        """Collect inputs for a node from its upstream dependencies.

        Returns a dict mapping output_field -> content from upstream nodes.
        """
        node = self.workflow.get_node(node_id)
        if not node:
            return {}

        inputs = {}
        for upstream_id in node.input_docs:
            if upstream_id in node_outputs:
                upstream_node = self.workflow.get_node(upstream_id)
                if upstream_node and upstream_node.output_field:
                    inputs[upstream_node.output_field] = node_outputs[upstream_id]

        return inputs

    def execute(
        self,
        context: AgentContext,
        progress_callback: Callable[[str, int, int, str], None] | None = None,
        max_retries: int = 2,
    ) -> WorkflowExecutionResult:
        """Execute the workflow.

        Args:
            context: The shared context for all nodes
            progress_callback: Called with (node_name, completed, total, status)
            max_retries: Number of retries for failed LLM calls

        Returns:
            WorkflowExecutionResult with all outputs and errors
        """
        execution = WorkflowExecutionResult(
            execution_id=uuid.uuid4().hex[:8],
            workflow_id=self.workflow.id,
            workflow_version=self.workflow.version,
            status="running",
        )

        try:
            layers = self._topological_layers()
            total_nodes = len(self.workflow.nodes)
            completed = 0

            # Track outputs from each node
            node_outputs: dict[str, str] = {}

            # Execute each layer
            for layer_idx, layer_node_ids in enumerate(layers):
                logger.info("Executing layer %d with %d nodes: %s",
                           layer_idx, len(layer_node_ids), layer_node_ids)

                if progress_callback:
                    for node_id in layer_node_ids:
                        node = self.workflow.get_node(node_id)
                        if node:
                            progress_callback(node.name, completed, total_nodes, "running")

                # Execute nodes in this layer in parallel
                with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
                    future_to_node = {}

                    for node_id in layer_node_ids:
                        node = self.workflow.get_node(node_id)
                        if not node:
                            continue

                        # Collect inputs from upstream nodes
                        inputs = self._collect_inputs(node_id, node_outputs)

                        # Submit task
                        future = pool.submit(
                            self._execute_node,
                            node,
                            context,
                            inputs,
                            max_retries,
                        )
                        future_to_node[future] = node_id

                    # Wait for all tasks in this layer to complete
                    for future in as_completed(future_to_node):
                        node_id = future_to_node[future]
                        node = self.workflow.get_node(node_id)

                        try:
                            output = future.result()
                            node_outputs[node_id] = output

                            # Write to context
                            if node and node.output_field:
                                context.set_output(node.output_field, output)

                            completed += 1

                            if progress_callback and node:
                                progress_callback(node.name, completed, total_nodes, "completed")

                            logger.info("Node %s completed successfully", node_id)

                        except Exception as e:
                            error_msg = f"Node {node_id} failed: {e}"
                            logger.error(error_msg)
                            execution.errors.append(error_msg)
                            node_outputs[node_id] = f"<!-- Generation failed: {e} -->"

                            completed += 1
                            if progress_callback and node:
                                progress_callback(node.name, completed, total_nodes, "failed")

            # Determine final status
            execution.status = "completed" if not execution.errors else "completed_with_errors"
            execution.success = not any("failed" in e.lower() for e in execution.errors)

        except Exception as e:
            execution.status = "failed"
            execution.errors.append(str(e))
            execution.success = False
            logger.exception("Workflow execution failed")

        execution.completed_at = datetime.now(timezone.utc).isoformat()
        execution.node_outputs = node_outputs

        return execution

    def _execute_node(
        self,
        node: WorkflowNode,
        context: AgentContext,
        inputs: dict[str, str],
        max_retries: int,
    ) -> str:
        """Execute a single node."""
        executor_map = self._get_executor_map()
        executor = executor_map.get(node.id)

        if not executor:
            raise ValueError(f"No executor found for node {node.id}")

        # Get retriever for this node if RAG is enabled
        retriever = self.retriever if node.rag_enabled else None

        return executor.execute(
            context=context,
            inputs=inputs,
            llm_factory=self.llm_factory,
            prompt_manager=self.prompt_manager,
            retriever=retriever,
            max_retries=max_retries,
        )


class SimpleWorkflowEngine(WorkflowEngine):
    """Simplified workflow engine for sequential execution (no parallel)."""

    def execute(
        self,
        context: AgentContext,
        progress_callback: Callable[[str, int, int, str], None] | None = None,
        max_retries: int = 2,
    ) -> WorkflowExecutionResult:
        """Execute workflow sequentially without parallelism."""
        execution = WorkflowExecutionResult(
            execution_id=uuid.uuid4().hex[:8],
            workflow_id=self.workflow.id,
            workflow_version=self.workflow.version,
            status="running",
        )

        try:
            layers = self._topological_layers()
            total_nodes = len(self.workflow.nodes)
            completed = 0

            node_outputs: dict[str, str] = {}

            for layer_idx, layer_node_ids in enumerate(layers):
                for node_id in layer_node_ids:
                    node = self.workflow.get_node(node_id)
                    if not node:
                        continue

                    inputs = self._collect_inputs(node_id, node_outputs)

                    try:
                        output = self._execute_node(node, context, inputs, max_retries)
                        node_outputs[node_id] = output

                        if node.output_field:
                            context.set_output(node.output_field, output)

                        completed += 1

                        if progress_callback:
                            progress_callback(node.name, completed, total_nodes, "completed")

                    except Exception as e:
                        error_msg = f"Node {node_id} failed: {e}"
                        execution.errors.append(error_msg)
                        node_outputs[node_id] = f"<!-- Generation failed: {e} -->"
                        completed += 1

                        if progress_callback:
                            progress_callback(node.name, completed, total_nodes, "failed")

            execution.status = "completed" if not execution.errors else "completed_with_errors"
            execution.success = not any("failed" in e.lower() for e in execution.errors)

        except Exception as e:
            execution.status = "failed"
            execution.errors.append(str(e))
            execution.success = False

        execution.completed_at = datetime.now(timezone.utc).isoformat()
        execution.node_outputs = node_outputs

        return execution
