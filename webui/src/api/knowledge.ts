import client from './client';
import type { IngestRequest, IngestResponse, KnowledgeSourceInfo, KnowledgeStats, KnowledgeCategoryInfo } from '../types';

export async function ingestSource(req: IngestRequest): Promise<IngestResponse> {
  const { data } = await client.post<IngestResponse>('/knowledge/ingest', req);
  return data;
}

export async function listSources(): Promise<KnowledgeSourceInfo[]> {
  const { data } = await client.get<KnowledgeSourceInfo[]>('/knowledge/sources');
  return data;
}

export async function getKnowledgeStats(): Promise<KnowledgeStats> {
  const { data } = await client.get<KnowledgeStats>('/knowledge/stats');
  return data;
}

export async function listCategories(): Promise<KnowledgeCategoryInfo[]> {
  const { data } = await client.get<KnowledgeCategoryInfo[]>('/knowledge/categories');
  return data;
}

export async function deleteSource(sourceName: string): Promise<{ status: string; source: string; remaining: number }> {
  const { data } = await client.delete(`/knowledge/${sourceName}`);
  return data;
}
