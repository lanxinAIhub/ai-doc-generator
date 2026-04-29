import client from './client';
import type { GenerateRequest, GenerateResponse, TaskStatusResponse, TaskListResponse } from '../types';

export async function startGeneration(req: GenerateRequest): Promise<GenerateResponse> {
  const { data } = await client.post<GenerateResponse>('/generate', req);
  return data;
}

export async function getTaskStatus(taskId: string): Promise<TaskStatusResponse> {
  const { data } = await client.get<TaskStatusResponse>(`/tasks/${taskId}`);
  return data;
}

export async function listTasks(): Promise<TaskListResponse> {
  const { data } = await client.get<TaskListResponse>('/tasks');
  return data;
}
