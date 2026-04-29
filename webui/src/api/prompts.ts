import client from './client';
import type {
  PromptTemplateResponse,
  PromptUpdateRequest,
  OptimizeRequest,
  OptimizationResult,
} from '../types';

export async function listPrompts(): Promise<Record<string, string[]>> {
  const { data } = await client.get<Record<string, string[]>>('/prompts');
  return data;
}

export async function getPrompt(
  agent: string,
  model?: string,
  language?: string,
): Promise<PromptTemplateResponse> {
  const params: Record<string, string> = {};
  if (model) params.model = model;
  if (language) params.language = language;
  const { data } = await client.get<PromptTemplateResponse>(`/prompts/${agent}`, { params });
  return data;
}

export async function getPromptRaw(
  agent: string,
  model: string,
  language: string = 'zh',
): Promise<{ agent_name: string; model_key: string; language: string; template_text: string }> {
  const { data } = await client.get<{
    agent_name: string;
    model_key: string;
    language: string;
    template_text: string;
  }>(`/prompts/${agent}/raw`, { params: { model_key: model, language } });
  return data;
}

export async function renderPrompt(
  agent: string,
  model: string,
  variables: Record<string, string>,
  language: string = 'zh',
): Promise<string> {
  const { data } = await client.post<{ agent_name: string; model: string; language: string; rendered: string }>(
    `/prompts/render`,
    { agent_name: agent, model, language, variables },
  );
  return data.rendered;
}

export async function updatePrompt(req: PromptUpdateRequest): Promise<void> {
  await client.put('/prompts', req);
}

export async function optimizePrompt(req: OptimizeRequest): Promise<{ results: OptimizationResult[] }> {
  const { data } = await client.post<{ results: OptimizationResult[] }>('/prompts/optimize', req);
  return data;
}

export async function deleteOptimized(agent: string, model: string, language: string): Promise<void> {
  await client.delete(`/prompts/${agent}/optimized/${model}/${language}`);
}

export async function reloadPrompts(): Promise<void> {
  await client.post('/prompts/reload');
}
