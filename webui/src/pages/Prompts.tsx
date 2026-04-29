import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Card,
  Select,
  Tabs,
  Input,
  Button,
  Space,
  Typography,
  message,
  Spin,
  Alert,
  Popconfirm,
} from 'antd';
import { ReloadOutlined, SaveOutlined, ThunderboltOutlined } from '@ant-design/icons';
import {
  listPrompts,
  getPrompt,
  renderPrompt,
  updatePrompt,
  optimizePrompt,
  deleteOptimized,
  reloadPrompts,
} from '../api/prompts';
import { getConfig } from '../api/config';

const { Title, Text } = Typography;
const { TextArea } = Input;

const AGENTS = [
  { value: 'requirement_analyzer', label: '需求分析' },
  { value: 'research_agent', label: '技术调研' },
  { value: 'prd_generator', label: 'PRD 生成' },
  { value: 'tech_design_agent', label: '技术设计' },
  { value: 'docs_agent', label: '文档生成' },
];

const PROVIDER_OPTIONS = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'anthropic', label: 'Anthropic Claude' },
  { value: 'deepseek', label: 'DeepSeek' },
  { value: 'alibaba', label: '阿里云 (通义千问)' },
  { value: 'zhipu', label: '智谱 (GLM)' },
  { value: 'ollama', label: 'Ollama (本地)' },
  { value: 'custom', label: '自定义 (OpenAI 协议)' },
];

const MODEL_SUGGESTIONS: Record<string, string[]> = {
  openai: ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo'],
  anthropic: ['claude-sonnet-4-20250514', 'claude-haiku-4-5-20251001'],
  deepseek: ['deepseek-chat', 'deepseek-reasoner'],
  alibaba: ['qwen-max', 'qwen-plus', 'qwen-turbo'],
  zhipu: ['glm-4', 'glm-4-flash'],
  ollama: ['llama3', 'qwen2', 'mistral'],
  custom: [],
};

const LANGUAGE_OPTIONS = [
  { value: 'zh', label: '中文' },
  { value: 'en', label: '英文' },
];

export default function Prompts() {
  const [selectedAgent, setSelectedAgent] = useState('requirement_analyzer');
  const [selectedProvider, setSelectedProvider] = useState('deepseek');
  const [selectedModel, setSelectedModel] = useState('deepseek-chat');
  const [selectedLanguage, setSelectedLanguage] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('prompts-language') || 'zh';
    }
    return 'zh';
  });
  const [editText, setEditText] = useState('');
  const [templateSource, setTemplateSource] = useState<'model' | 'default'>('default');
  // Track the actual model_key returned by the API (may be 'default' for fallback)
  const [templateModelKey, setTemplateModelKey] = useState<string>(selectedModel);
  const queryClient = useQueryClient();

  // Load config to get initial provider/model
  const configQuery = useQuery({
    queryKey: ['config'],
    queryFn: getConfig,
    staleTime: 30000,
  });

  // Initialize provider/model from config on first load
  useEffect(() => {
    if (configQuery.data) {
      setSelectedProvider(configQuery.data.llm.provider);
      setSelectedModel(configQuery.data.llm.model);
    }
  }, [configQuery.data]);

  // Persist language selection to localStorage
  useEffect(() => {
    localStorage.setItem('prompts-language', selectedLanguage);
  }, [selectedLanguage]);

  // Templates list (all available model keys per agent)
  const templatesQuery = useQuery({
    queryKey: ['prompts-templates'],
    queryFn: listPrompts,
    staleTime: 30000,
  });

  // Build model options matching Dashboard's cascade
  const modelOptions = (() => {
    const suggestions = MODEL_SUGGESTIONS[selectedProvider] ?? [];
    const opts = [...suggestions];
    if (selectedModel && !opts.includes(selectedModel)) {
      opts.unshift(selectedModel);
    }
    return opts.map((m) => ({ value: m, label: m }));
  })();

  // Raw template: always call with current selectedModel + selectedLanguage
  // Uses resolve_template (same as Projects page) for consistency
  const rawQuery = useQuery({
    queryKey: ['prompt-raw', selectedAgent, selectedModel, selectedLanguage],
    queryFn: () => getPrompt(selectedAgent, selectedModel, selectedLanguage),
    enabled: !!selectedAgent && !!selectedModel,
  });

  // Sync edit text when raw loads
  useEffect(() => {
    if (rawQuery.data?.template_text) {
      setEditText(rawQuery.data.template_text);
      // source='optimized' means it found an optimized template; otherwise uses default
      const isOptimized = rawQuery.data.template_text?.length > 0;
      setTemplateSource(isOptimized ? 'model' : 'default');
      // model_key from API is the model name used for lookup
      setTemplateModelKey(rawQuery.data.model_key || selectedModel);
    }
  }, [rawQuery.data]);

  const handleProviderChange = (provider: string) => {
    setSelectedProvider(provider);
    const suggestions = MODEL_SUGGESTIONS[provider] ?? [];
    setSelectedModel(suggestions[0] ?? '');
  };

  // Rendered preview
  const [renderVars, setRenderVars] = useState(
    JSON.stringify({ date: '2026-04-11', project_name: '测试项目', language: 'zh' }, null, 2),
  );
  const renderQuery = useQuery({
    queryKey: ['prompt-render', selectedAgent, selectedModel, selectedLanguage, renderVars],
    queryFn: () => {
      try {
        const vars = JSON.parse(renderVars);
        return renderPrompt(selectedAgent, selectedModel, vars, selectedLanguage);
      } catch {
        return Promise.resolve('');
      }
    },
    enabled: false,
  });

  // Mutations
  const updateMutation = useMutation({
    mutationFn: (text: string) =>
      updatePrompt({ agent_name: selectedAgent, model_key: templateModelKey, language: selectedLanguage, prompt_text: text }),
    onSuccess: () => {
      message.success('保存成功');
      queryClient.invalidateQueries({ queryKey: ['prompts-templates'] });
      queryClient.invalidateQueries({
        queryKey: ['prompt-raw', selectedAgent, selectedModel, selectedLanguage],
      });
      // Force immediate refetch to ensure fresh data
      rawQuery.refetch();
      // Also invalidate render cache so 查看 tab refreshes
      queryClient.invalidateQueries({
        queryKey: ['prompt-render', selectedAgent, selectedModel, selectedLanguage],
      });
    },
    onError: (err: Error) => message.error(`保存失败: ${err.message}`),
  });

  const optimizeMutation = useMutation({
    mutationFn: () => optimizePrompt({ agent_name: selectedAgent, target_model: selectedModel, language: selectedLanguage }),
    onSuccess: () => {
      message.success('优化完成！已保存到 _optimized 目录');
      queryClient.invalidateQueries({ queryKey: ['prompts-templates'] });
      queryClient.invalidateQueries({
        queryKey: ['prompt-raw', selectedAgent, selectedModel, selectedLanguage],
      });
      queryClient.invalidateQueries({
        queryKey: ['prompt-render', selectedAgent, selectedModel, selectedLanguage],
      });
    },
    onError: (err: Error) => message.error(`优化失败: ${err.message}`),
  });

  const deleteMutation = useMutation({
    mutationFn: () => deleteOptimized(selectedAgent, selectedModel, selectedLanguage),
    onSuccess: () => {
      message.success('已删除');
      queryClient.invalidateQueries({ queryKey: ['prompts-templates'] });
      queryClient.invalidateQueries({
        queryKey: ['prompt-raw', selectedAgent, selectedModel, selectedLanguage],
      });
      queryClient.invalidateQueries({
        queryKey: ['prompt-render', selectedAgent, selectedModel, selectedLanguage],
      });
    },
    onError: (err: Error) => message.error(`删除失败: ${err.message}`),
  });

  const reloadMutation = useMutation({
    mutationFn: reloadPrompts,
    onSuccess: () => {
      message.success('模板已重新加载');
      queryClient.invalidateQueries({ queryKey: ['prompts-templates'] });
    },
    onError: (err: Error) => message.error(`重载失败: ${err.message}`),
  });

  // Check if current view is using an optimized template (vs default)
  // model_key is the model name used for lookup; if it's 'default-zh' or 'default-en', it's using the base template
  const isUsingDefaultTemplate = rawQuery.data?.model_key === `default-${selectedLanguage}`;
  const isOptimized = templateSource === 'model' && !isUsingDefaultTemplate;

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto' }}>
      <div
        style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}
      >
        <Title level={2}>提示词管理</Title>
        <Button icon={<ReloadOutlined />} onClick={() => reloadMutation.mutate()}>
          重载全部
        </Button>
      </div>

      {/* Fallback notice */}
      {isUsingDefaultTemplate && !rawQuery.isLoading && (
        <Alert
          type="warning"
          showIcon
          style={{ marginBottom: 16 }}
          message={`当前显示的是 ${selectedLanguage === 'zh' ? '中文默认' : '英文默认'} 提示词（${rawQuery.data?.model_key ?? 'default'}），`}
          description={`模型「${selectedModel}」尚未配置独立的 ${selectedLanguage === 'zh' ? '中文' : '英文'} 提示词。可以在「编辑」中为此模型创建专属提示词，或使用「AI 优化」自动生成。`}
        />
      )}

      <div style={{ display: 'flex', gap: 16 }}>
        {/* Left sidebar */}
        <div style={{ width: 280, flexShrink: 0 }}>
          <Card size="small" title="选择 Agent" styles={{ body: { padding: 12 } }}>
            <Select
              value={selectedAgent}
              options={AGENTS}
              onChange={setSelectedAgent}
              style={{ width: '100%' }}
            />
          </Card>

          <Card
            size="small"
            title="LLM 提供商"
            styles={{ body: { padding: 12 } }}
            style={{ marginTop: 12 }}
          >
            <Select
              value={selectedProvider}
              options={PROVIDER_OPTIONS}
              onChange={handleProviderChange}
              style={{ width: '100%' }}
              loading={configQuery.isLoading}
            />
          </Card>

          <Card
            size="small"
            title="模型"
            styles={{ body: { padding: 12 } }}
            style={{ marginTop: 12 }}
          >
            <Select
              value={selectedModel}
              options={modelOptions}
              onChange={setSelectedModel}
              showSearch
              allowClear
              style={{ width: '100%' }}
            />
          </Card>

          <Card
            size="small"
            title="语言"
            styles={{ body: { padding: 12 } }}
            style={{ marginTop: 12 }}
          >
            <Select
              value={selectedLanguage}
              options={LANGUAGE_OPTIONS}
              onChange={setSelectedLanguage}
              style={{ width: '100%' }}
            />
          </Card>

          {/* Info card */}
          <Card size="small" style={{ marginTop: 12 }}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <div>
                <Text type="secondary" style={{ fontSize: 11 }}>
                  当前模型
                </Text>
                <div style={{ fontSize: 12 }}>{selectedProvider} / {selectedModel}</div>
              </div>
              <div>
                <Text type="secondary" style={{ fontSize: 11 }}>
                  模板键
                </Text>
                <div style={{ fontSize: 12 }}>{rawQuery.data?.model_key ?? '-'}</div>
              </div>
              <div>
                <Text type="secondary" style={{ fontSize: 11 }}>
                  字符数
                </Text>
                <div style={{ fontSize: 12 }}>{rawQuery.data?.template_text?.length ?? '-'}</div>
              </div>
            </Space>
          </Card>

          {isOptimized && (
            <Alert message="LLM 优化版本" type="success" showIcon style={{ marginTop: 12 }} />
          )}
        </div>

        {/* Right: Tabs */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <Card>
            {rawQuery.isLoading ? (
              <div style={{ textAlign: 'center', padding: 60 }}>
                <Spin size="large" />
                <div style={{ marginTop: 16 }}>
                  <Text type="secondary">加载中...</Text>
                </div>
              </div>
            ) : rawQuery.isError ? (
              <Alert
                type="error"
                message="加载失败"
                description={rawQuery.error?.message}
              />
            ) : (
              <Tabs
                items={[
                  {
                    key: 'view',
                    label: '查看',
                    children: (
                      <div>
                        <div style={{ marginBottom: 8 }}>
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            原始模板文本（未渲染）
                          </Text>
                        </div>
                        <TextArea
                          value={rawQuery.data?.template_text ?? ''}
                          readOnly
                          rows={24}
                          style={{ fontFamily: 'monospace', fontSize: 12, background: '#f5f5f5' }}
                        />
                      </div>
                    ),
                  },
                  {
                    key: 'render',
                    label: '渲染预览',
                    children: (
                      <div>
                        <div style={{ marginBottom: 8 }}>
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            渲染变量（JSON）
                          </Text>
                        </div>
                        <TextArea
                          value={renderVars}
                          rows={4}
                          onChange={(e) => setRenderVars(e.target.value)}
                          style={{ fontFamily: 'monospace', fontSize: 12, marginBottom: 8 }}
                        />
                        <Button onClick={() => renderQuery.refetch()} loading={renderQuery.isFetching}>
                          渲染
                        </Button>
                        {renderQuery.data && (
                          <div style={{ marginTop: 12 }}>
                            <Text type="secondary" style={{ fontSize: 12 }}>
                              渲染结果
                            </Text>
                            <TextArea
                              value={renderQuery.data}
                              readOnly
                              rows={16}
                              style={{
                                fontFamily: 'monospace',
                                fontSize: 12,
                                marginTop: 4,
                                background: '#f5f5f5',
                              }}
                            />
                          </div>
                        )}
                      </div>
                    ),
                  },
                  {
                    key: 'edit',
                    label: '编辑',
                    children: (
                      <div>
                        <div style={{ marginBottom: 8 }}>
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            {isUsingDefaultTemplate
                              ? <>当前为默认模板，保存后将写入 <code>config/prompts/_optimized/{selectedAgent}/{selectedModel}-{selectedLanguage}.yaml</code></>
                              : <>保存后将写入 <code>config/prompts/_optimized/{selectedAgent}/{selectedModel}-{selectedLanguage}.yaml</code></>
                            }
                          </Text>
                        </div>
                        <TextArea
                          value={editText}
                          rows={22}
                          onChange={(e) => setEditText(e.target.value)}
                          style={{ fontFamily: 'monospace', fontSize: 12 }}
                        />
                        <div style={{ marginTop: 12 }}>
                          <Button
                            type="primary"
                            icon={<SaveOutlined />}
                            loading={updateMutation.isPending}
                            onClick={() => updateMutation.mutate(editText)}
                          >
                            保存修改
                          </Button>
                        </div>
                      </div>
                    ),
                  },
                  {
                    key: 'optimize',
                    label: 'AI 优化',
                    children: (
                      <div>
                        <Alert
                          type="info"
                          showIcon
                          message="用 meta-LLM 自动优化提示词"
                          description={`系统将根据「${selectedProvider} / ${selectedModel}」的提示词偏好，自动生成优化后的提示词版本，并保存到 _optimized 目录。`}
                          style={{ marginBottom: 16 }}
                        />
                        <Space direction="vertical" size="middle">
                          <div>
                            <Text strong>当前配置：</Text>
                            {selectedProvider} / {selectedModel} /{' '}
                            {selectedLanguage === 'zh' ? '中文' : '英文'}
                          </div>
                          <Button
                            type="primary"
                            icon={<ThunderboltOutlined />}
                            loading={optimizeMutation.isPending}
                            onClick={() => optimizeMutation.mutate()}
                          >
                            为此 Agent + 模型生成优化版本
                          </Button>
                          {optimizeMutation.isSuccess && optimizeMutation.data?.results?.[0]?.success && (
                            <Alert type="success" message="优化成功！已保存到 _optimized 目录" />
                          )}
                          {optimizeMutation.isError && (
                            <Alert
                              type="error"
                              message={`优化失败: ${optimizeMutation.error?.message}`}
                            />
                          )}
                        </Space>

                        {isOptimized && (
                          <div style={{ marginTop: 24 }}>
                            <Popconfirm
                              title="确认删除此优化版本？"
                              onConfirm={() => deleteMutation.mutate()}
                            >
                              <Button danger>删除当前优化版本</Button>
                            </Popconfirm>
                          </div>
                        )}
                      </div>
                    ),
                  },
                ]}
              />
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}
