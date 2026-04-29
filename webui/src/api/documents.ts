import client from './client';
import type { TaskFilesResponse } from '../types';

export async function getTaskFiles(taskId: string): Promise<TaskFilesResponse> {
  const { data } = await client.get<TaskFilesResponse>(`/tasks/${taskId}/files`);
  return data;
}

export async function getDocumentContent(taskId: string): Promise<string> {
  const { data } = await client.get(`/documents/${taskId}/markdown`, {
    responseType: 'text',
  });
  return data as string;
}

export async function getFileContent(taskId: string, filename: string): Promise<string> {
  const encoded = encodeURIComponent(filename);
  const { data } = await client.get(`/tasks/${taskId}/files/${encoded}/content`, {
    responseType: 'text',
  });
  return data as string;
}

export function getDownloadUrl(taskId: string, format: string): string {
  return `/api/documents/${taskId}/${format}`;
}

export function getFileDownloadUrl(taskId: string, filename: string): string {
  return `/api/tasks/${taskId}/files/${encodeURIComponent(filename)}/download`;
}
