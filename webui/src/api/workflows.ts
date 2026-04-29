import client from './client';
import type {
  WorkflowResponse,
  WorkflowCreateRequest,
  WorkflowUpdateRequest,
  WorkflowExecuteRequest,
  WorkflowExecuteResponse,
} from '../types';

export interface ExecutionSummary {
  id: string;
  workflow_id: string;
  project_id: string;
  workflow_name: string;
  workflow_version: number;
  idea: string;
  status: string;
  mode: string;
  created_at: string;
  success: boolean;
}

export interface ExecutionDetail {
  id: string;
  workflow_id: string;
  project_id: string;
  workflow_name: string;
  workflow_version: number;
  idea: string;
  language: string;
  mode: string;
  status: string;
  created_at: string;
  completed_at: string;
  success: boolean;
  node_outputs: Record<string, string>;
  errors: string[];
}

export interface CompareResult {
  execution_a: string;
  execution_b: string;
  workflow_id: string;
  project_id: string;
  workflow_name: string;
  diffs: Array<{
    node_id: string;
    in_a: boolean;
    in_b: boolean;
    changed: boolean;
    similarity: number;
  }>;
}

export async function listWorkflows(projectId: string): Promise<WorkflowResponse[]> {
  const { data } = await client.get<WorkflowResponse[]>(`/projects/${projectId}/workflows`);
  return data;
}

export async function getWorkflow(projectId: string, workflowId: string): Promise<WorkflowResponse> {
  const { data } = await client.get<WorkflowResponse>(
    `/projects/${projectId}/workflows/${workflowId}`,
  );
  return data;
}

export async function createWorkflow(
  projectId: string,
  req: WorkflowCreateRequest,
): Promise<WorkflowResponse> {
  const { data } = await client.post<WorkflowResponse>(
    `/projects/${projectId}/workflows`,
    req,
  );
  return data;
}

export async function updateWorkflow(
  projectId: string,
  workflowId: string,
  req: WorkflowUpdateRequest,
): Promise<WorkflowResponse> {
  const { data } = await client.put<WorkflowResponse>(
    `/projects/${projectId}/workflows/${workflowId}`,
    req,
  );
  return data;
}

export async function deleteWorkflow(projectId: string, workflowId: string): Promise<void> {
  await client.delete(`/projects/${projectId}/workflows/${workflowId}`);
}

export async function executeWorkflow(
  projectId: string,
  workflowId: string,
  req: WorkflowExecuteRequest,
): Promise<WorkflowExecuteResponse> {
  const { data } = await client.post<WorkflowExecuteResponse>(
    `/projects/${projectId}/workflows/${workflowId}/execute`,
    req,
  );
  return data;
}

// Execution history
export async function listExecutions(
  projectId: string,
  workflowId: string,
  limit?: number,
): Promise<ExecutionSummary[]> {
  const params = limit ? `?limit=${limit}` : '';
  const { data } = await client.get<ExecutionSummary[]>(
    `/projects/${projectId}/workflows/${workflowId}/executions${params}`,
  );
  return data;
}

export async function getExecution(executionId: string): Promise<ExecutionDetail> {
  const { data } = await client.get<ExecutionDetail>(`/executions/${executionId}`);
  return data;
}

export async function compareExecutions(
  projectId: string,
  workflowId: string,
  a: string,
  b: string,
): Promise<CompareResult> {
  const { data } = await client.get<CompareResult>(
    `/projects/${projectId}/workflows/${workflowId}/executions/compare?a=${a}&b=${b}`,
  );
  return data;
}

// Validation
export interface WorkflowValidation {
  valid: boolean;
  issues: string[];
  warnings: string[];
}

export async function validateWorkflow(
  projectId: string,
  req: WorkflowCreateRequest,
): Promise<WorkflowValidation> {
  const { data } = await client.post<WorkflowValidation>(
    `/projects/${projectId}/workflows/validate`,
    req,
  );
  return data;
}

// Templates
export async function listTemplates(projectId: string): Promise<WorkflowResponse[]> {
  const { data } = await client.get<WorkflowResponse[]>(
    `/projects/${projectId}/workflows/templates`,
  );
  return data;
}

export async function createFromTemplate(
  projectId: string,
  templateId: string,
  name?: string,
): Promise<WorkflowResponse> {
  const { data } = await client.post<WorkflowResponse>(
    `/projects/${projectId}/workflows/from-template?template_id=${templateId}${name ? `&name=${encodeURIComponent(name)}` : ''}`,
  );
  return data;
}

// Clone, Export, Import
export async function cloneWorkflow(
  projectId: string,
  workflowId: string,
): Promise<WorkflowResponse> {
  const { data } = await client.post<WorkflowResponse>(
    `/projects/${projectId}/workflows/${workflowId}/clone`,
  );
  return data;
}

export async function exportWorkflow(
  projectId: string,
  workflowId: string,
): Promise<{ workflow: Record<string, unknown>; exported_at: string }> {
  const { data } = await client.get(
    `/projects/${projectId}/workflows/${workflowId}/export`,
  );
  return data;
}

export async function importWorkflow(
  projectId: string,
  name: string,
  workflowJson: Record<string, unknown>,
): Promise<WorkflowResponse> {
  const { data } = await client.post<WorkflowResponse>(
    `/projects/${projectId}/workflows/import`,
    { name, workflow_json: workflowJson },
  );
  return data;
}

// Statistics
export interface WorkflowStats {
  total_executions: number;
  success_count: number;
  failure_count: number;
  success_rate: number;
  avg_duration: number;
  min_duration: number;
  max_duration: number;
}

export interface ProjectStats {
  total_executions: number;
  workflows_executed: number;
  success_count: number;
  failure_count: number;
  success_rate: number;
}

export async function getWorkflowStats(
  projectId: string,
  workflowId: string,
): Promise<WorkflowStats> {
  const { data } = await client.get<WorkflowStats>(
    `/projects/${projectId}/workflows/${workflowId}/stats`,
  );
  return data;
}

export async function getProjectStats(
  projectId: string,
): Promise<ProjectStats> {
  const { data } = await client.get<ProjectStats>(
    `/projects/${projectId}/stats`,
  );
  return data;
}

// Execution Control
export async function pauseExecution(executionId: string): Promise<void> {
  await client.post(`/executions/${executionId}/pause`);
}

export async function resumeExecution(executionId: string): Promise<void> {
  await client.post(`/executions/${executionId}/resume`);
}

export async function cancelExecution(executionId: string): Promise<void> {
  await client.post(`/executions/${executionId}/cancel`);
}
