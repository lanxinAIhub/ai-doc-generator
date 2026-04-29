import client from './client';
import type {
  ProjectResponse,
  ProjectVersionResponse,
  ProjectCreateRequest,
  UpdateProjectRequest,
} from '../types';

export async function listProjects(): Promise<ProjectResponse[]> {
  const { data } = await client.get<ProjectResponse[]>('/projects');
  return data;
}

export async function getProject(projectId: string): Promise<ProjectResponse> {
  const { data } = await client.get<ProjectResponse>(`/projects/${projectId}`);
  return data;
}

export async function createProject(req: CreateProjectRequest): Promise<ProjectResponse> {
  const { data } = await client.post<ProjectResponse>('/projects', req);
  return data;
}

export async function updateProject(
  projectId: string,
  req: UpdateProjectRequest,
): Promise<ProjectResponse> {
  const { data } = await client.put<ProjectResponse>(`/projects/${projectId}`, req);
  return data;
}

export async function deleteProject(projectId: string): Promise<void> {
  await client.delete(`/projects/${projectId}`);
}

export async function listProjectVersions(projectId: string): Promise<ProjectVersionResponse[]> {
  const { data } = await client.get<ProjectVersionResponse[]>(`/projects/${projectId}/versions`);
  return data;
}

export async function getProjectVersion(
  projectId: string,
  version: number,
): Promise<ProjectVersionResponse> {
  const { data } = await client.get<ProjectVersionResponse>(
    `/projects/${projectId}/versions/${version}`,
  );
  return data;
}

export async function getProjectLatestVersion(
  projectId: string,
): Promise<ProjectVersionResponse> {
  const { data } = await client.get<ProjectVersionResponse>(
    `/projects/${projectId}/versions/latest`,
  );
  return data;
}
