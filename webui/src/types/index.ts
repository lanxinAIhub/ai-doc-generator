// TypeScript interfaces matching backend Pydantic schemas

export interface GenerateRequest {
  idea: string;
  config_overrides?: Record<string, unknown>;
  output_formats?: string[];
  language?: string;
  knowledge_category?: string;
}

export interface GenerateResponse {
  task_id: string;
  status: string;
  message: string;
}

export interface TaskStatusResponse {
  task_id: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  progress: string;
  step: number;
  total_steps: number;
  error: string | null;
  created_at: string | null;
  project_id: string;
  project_name: string;
  version: number;
  model: string;
}

export interface TaskListResponse {
  tasks: TaskStatusResponse[];
}

export interface FileInfo {
  name: string;
  display_name: string;
  size: number;
  format: string;
}

export interface TaskFilesResponse {
  files: FileInfo[];
}

export interface IngestRequest {
  source: string;
  type: string;
  category?: string;
  spaces?: string[];
  token_env?: string | null;
}

export interface IngestResponse {
  status: string;
  chunks_ingested: number;
  total_in_store: number;
}

export interface KnowledgeSourceInfo {
  name: string;
  type: string;
  path: string | null;
  url: string | null;
}

export interface KnowledgeStats {
  total_chunks: number;
  collection: string;
  categories: string[];
}

export interface KnowledgeCategoryInfo {
  name: string;
}

export interface LLMProviderConfig {
  api_key_env: string | null;
  base_url: string | null;
  model: string | null;
}

export interface LLMConfig {
  provider: string;
  model: string;
  temperature: number;
  max_tokens: number;
  openai: LLMProviderConfig;
  anthropic: LLMProviderConfig;
  ollama: LLMProviderConfig;
  deepseek: LLMProviderConfig;
  alibaba: LLMProviderConfig;
  zhipu: LLMProviderConfig;
  custom: LLMProviderConfig;
}

export interface EmbeddingConfig {
  provider: string;
  model: string;
}

export interface VectorStoreConfig {
  path: string;
  collection: string;
}

export interface ChunkingConfig {
  strategy: string;
  chunk_size: number;
  chunk_overlap: number;
}

export interface RetrieverConfig {
  top_k: number;
  score_threshold: number;
}

export interface RAGConfig {
  embedding: EmbeddingConfig;
  vector_store: VectorStoreConfig;
  chunking: ChunkingConfig;
  retriever: RetrieverConfig;
}

export interface AgentsConfig {
  temperature: number;
  max_iterations: number;
}

export interface OutputConfig {
  format: string;
  output_dir: string;
}

export interface APIConfig {
  host: string;
  port: number;
  cors_origins: string[];
}

export interface KnowledgeSourceConfig {
  name: string;
  type: string;
  path: string | null;
  url: string | null;
  spaces: string[];
  token_env: string | null;
}

export interface AppConfig {
  llm: LLMConfig;
  rag: RAGConfig;
  agents: AgentsConfig;
  output: OutputConfig;
  api: APIConfig;
  knowledge_sources: KnowledgeSourceConfig[];
}

// ── Project / Harness Engineering ──────────────────────────────────────

export interface ProjectResponse {
  id: string;
  name: string;
  description: string;
  category: string;
  created_at: string;
  current_version: number;
}

export interface ProjectCreateRequest {
  name: string;
  description?: string;
}

export interface UpdateProjectRequest {
  name?: string;
  description?: string;
}

export interface ProjectGenerateRequest {
  idea: string;
  mode?: 'full' | 'incremental';
  language?: string;
  config_overrides?: {
    llm?: {
      provider?: string;
      model?: string;
    };
  };
}

export interface ProjectVersionResponse {
  version: number;
  project_id: string;
  idea: string;
  mode: string;
  created_at: string;
  success: boolean;
  errors?: string[];
  docs?: Record<string, string>;
}

export interface DiffItem {
  doc_key: string;
  label: string;
  in_a: boolean;
  in_b: boolean;
  changed: boolean;
  diff_text: string | null;
}

export interface CompareResponse {
  project_id: string;
  a_version: number;
  b_version: number;
  diffs: DiffItem[];
}

// ── Prompt Management ─────────────────────────────────────────────────

export interface PromptTemplateResponse {
  agent_name: string;
  template_text: string;
  model_key: string;
  source: 'yaml' | 'optimized' | 'hardcoded';
  metadata?: Record<string, unknown>;
}

export interface PromptUpdateRequest {
  agent_name: string;
  model_key: string;
  language: string;
  prompt_text: string;
}

export interface OptimizeRequest {
  agent_name?: string;
  target_model: string;
  language: string;
}

export interface OptimizationResult {
  agent_name: string;
  model: string;
  language: string;
  success: boolean;
  error?: string;
  source_hash?: string;
  meta_model?: string;
}

export interface RenderRequest {
  date?: string;
  project_name?: string;
  idea?: string;
  language?: string;
  urs?: string;
  prd?: string;
  fsd?: string;
  hld?: string;
  lld?: string;
  rag_context?: string;
  incremental_idea?: string;
  previous_docs?: Record<string, string>;
}

// ── Workflow Management ────────────────────────────────────────────────

export interface WorkflowParameter {
  name: string;
  label: string;
  type: string;
  default: string;
  required: boolean;
  options: string[];
  description: string;
}

export interface WorkflowNodeSchema {
  id: string;
  name: string;
  description: string;
  agent_type: string;
  prompt_template: string;
  llm_provider: string;
  llm_model: string;
  rag_enabled: boolean;
  input_docs: string[];
  output_field: string;
  output_doc_type: string;
  timeout: number;
  retry_count: number;
  retry_delay: number;
  metadata: Record<string, unknown>;
}

export interface WorkflowEdgeSchema {
  from_node: string;
  to_node: string;
}

export interface WorkflowResponse {
  id: string;
  name: string;
  project_id: string;
  description: string;
  version: number;
  created_at: string;
  updated_at: string;
  is_preset: boolean;
  preset_id: string;
  tags: string[];
  parameters: WorkflowParameter[];
  nodes: WorkflowNodeSchema[];
  edges: WorkflowEdgeSchema[];
}

export interface WorkflowCreateRequest {
  name: string;
  description?: string;
  tags?: string[];
  parameters?: WorkflowParameter[];
  nodes: WorkflowNodeSchema[];
  edges: WorkflowEdgeSchema[];
}

export interface WorkflowUpdateRequest {
  name?: string;
  description?: string;
  tags?: string[];
  parameters?: WorkflowParameter[];
  nodes?: WorkflowNodeSchema[];
  edges?: WorkflowEdgeSchema[];
}

export interface WorkflowExecuteRequest {
  idea: string;
  language?: string;
  mode?: string;
  config_overrides?: Record<string, unknown>;
  knowledge_category?: string;
}

export interface WorkflowExecuteResponse {
  task_id: string;
  execution_id: string;
  status: string;
  message: string;
}
