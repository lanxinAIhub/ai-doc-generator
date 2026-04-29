import { useState, useEffect } from 'react';
import {
  Card,
  Table,
  Button,
  Space,
  Typography,
  Modal,
  Form,
  Input,
  Select,
  Tag,
  message,
  Popconfirm,
  Empty,
  Tabs,
  Alert,
  Divider,
} from 'antd';
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  SaveOutlined,
  ApartmentOutlined,
  FileTextOutlined,
  ReadOutlined,
  ProfileOutlined,
  ContainerOutlined,
  AppstoreOutlined,
  NodeIndexOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listPrompts, getPrompt, updatePrompt } from '../api/prompts';
import { getConfig } from '../api/config';
import type { PromptTemplateResponse } from '../types';

const { Title, Text } = Typography;
const { TextArea } = Input;

// Predefined agent types
const PREDEFINED_AGENTS = [
  {
    type: 'requirement_analyzer',
    name: '需求分析 (URS)',
    description: '将产品想法转化为用户需求规格说明书',
    icon: ApartmentOutlined,
    color: '#1890ff',
    outputDoc: '用户需求规格说明书',
    outputField: 'urs',
  },
  {
    type: 'prd_generator',
    name: '产品需求文档 (PRD)',
    description: '基于URS生成产品需求文档',
    icon: FileTextOutlined,
    color: '#52c41a',
    outputDoc: '产品需求文档',
    outputField: 'prd',
  },
  {
    type: 'research_agent',
    name: '技术调研 (FSD)',
    description: '进行技术选型和调研，输出调研报告',
    icon: ReadOutlined,
    color: '#722ed1',
    outputDoc: '技术调研报告',
    outputField: 'fsd',
  },
  {
    type: 'tech_design_agent',
    name: '概要设计 (HLD)',
    description: '基于调研结果进行系统架构设计',
    icon: ProfileOutlined,
    color: '#fa8c16',
    outputDoc: '系统设计文档',
    outputField: 'hld',
  },
  {
    type: 'docs_agent',
    name: '详细设计 (LLD)',
    description: '输出详细设计文档和编码规范',
    icon: ContainerOutlined,
    color: '#f5222d',
    outputDoc: '详细设计文档',
    outputField: 'lld',
  },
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

interface NodeConfig {
  id: string;
  name: string;
  description: string;
  agentType: string;
  provider: string;
  model: string;
  language: string;
  promptTemplate: string;
  ragEnabled: boolean;
  isCustom: boolean;
}

// Custom node storage key
const CUSTOM_NODES_KEY = 'workflow-custom-nodes';

export default function WorkflowNodes() {
  const queryClient = useQueryClient();
  const [selectedNode, setSelectedNode] = useState<NodeConfig | null>(null);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [editForm] = Form.useForm();
  const [createForm] = Form.useForm();

  // Load custom nodes from localStorage
  const [customNodes, setCustomNodes] = useState<NodeConfig[]>(() => {
    try {
      const stored = localStorage.getItem(CUSTOM_NODES_KEY);
      return stored ? JSON.parse(stored) : [];
    } catch {
      return [];
    }
  });

  // Save custom nodes to localStorage
  const saveCustomNodes = (nodes: NodeConfig[]) => {
    setCustomNodes(nodes);
    localStorage.setItem(CUSTOM_NODES_KEY, JSON.stringify(nodes));
  };

  // Config query for provider info
  const configQuery = useQuery({
    queryKey: ['config'],
    queryFn: getConfig,
    staleTime: 30000,
  });

  // Merge predefined + custom nodes
  const allNodes: NodeConfig[] = [
    ...PREDEFINED_AGENTS.map((agent) => ({
      id: agent.type,
      name: agent.name,
      description: agent.description,
      agentType: agent.type,
      provider: configQuery.data?.llm.provider || 'deepseek',
      model: configQuery.data?.llm.model || 'deepseek-chat',
      language: 'zh',
      promptTemplate: '',
      ragEnabled: agent.type === 'requirement_analyzer',
      isCustom: false,
    })),
    ...customNodes,
  ];

  // Prompt query for selected node
  const promptQuery = useQuery<PromptTemplateResponse, Error, PromptTemplateResponse>({
    queryKey: ['prompt-node', selectedNode?.agentType, selectedNode?.model, selectedNode?.language],
    queryFn: () => {
      if (!selectedNode) return Promise.resolve({ agent_name: '', template_text: '', model_key: '', source: 'hardcoded' });
      return getPrompt(selectedNode.agentType, selectedNode.model, selectedNode.language);
    },
    enabled: !!selectedNode,
  });

  // Update mutation for prompt
  const updatePromptMutation = useMutation({
    mutationFn: async ({ text }: { text: string }) => {
      if (!selectedNode) throw new Error('No node selected');
      return updatePrompt({
        agent_name: selectedNode.agentType,
        model_key: selectedNode.model,
        language: selectedNode.language,
        prompt_text: text,
      });
    },
    onSuccess: () => {
      message.success('提示词已保存');
      queryClient.invalidateQueries({ queryKey: ['prompt-node'] });
      queryClient.invalidateQueries({ queryKey: ['prompts-templates'] });
    },
    onError: (err: Error) => message.error(`保存失败: ${err.message}`),
  });

  // Create custom node
  const handleCreateNode = () => {
    const values = createForm.getFieldsValue();
    const newNode: NodeConfig = {
      id: `custom_${Date.now()}`,
      name: values.name,
      description: values.description || '',
      agentType: values.agentType || 'base',
      provider: values.provider || 'deepseek',
      model: values.model || 'deepseek-chat',
      language: values.language || 'zh',
      promptTemplate: values.promptTemplate || '',
      ragEnabled: values.ragEnabled || false,
      isCustom: true,
    };
    saveCustomNodes([...customNodes, newNode]);
    createForm.resetFields();
    setCreateModalOpen(false);
    message.success('自定义节点已创建');
  };

  // Update custom node
  const handleUpdateNode = () => {
    if (!selectedNode || !selectedNode.isCustom) return;
    const values = editForm.getFieldsValue();
    const updated: NodeConfig = {
      ...selectedNode,
      name: values.name,
      description: values.description || '',
      provider: values.provider,
      model: values.model,
      language: values.language,
      ragEnabled: values.ragEnabled,
    };
    saveCustomNodes(customNodes.map((n) => (n.id === updated.id ? updated : n)));
    setEditModalOpen(false);
    message.success('节点已更新');
  };

  // Delete custom node
  const handleDeleteNode = (nodeId: string) => {
    saveCustomNodes(customNodes.filter((n) => n.id !== nodeId));
    message.success('节点已删除');
  };

  // Open edit modal
  const openEdit = (node: NodeConfig) => {
    setSelectedNode(node);
    editForm.setFieldsValue({
      name: node.name,
      description: node.description,
      provider: node.provider,
      model: node.model,
      language: node.language,
      ragEnabled: node.ragEnabled,
    });
    setEditModalOpen(true);
  };

  // Open prompt config tab
  const openPromptConfig = (node: NodeConfig) => {
    setSelectedNode(node);
  };

  const handleProviderChange = (provider: string) => {
    editForm.setFieldsValue({ provider, model: MODEL_SUGGESTIONS[provider]?.[0] || '' });
  };

  const handleCreateProviderChange = (provider: string) => {
    createForm.setFieldsValue({ provider, model: MODEL_SUGGESTIONS[provider]?.[0] || '' });
  };

  // Table columns
  const columns = [
    {
      title: '节点',
      key: 'node',
      render: (_: unknown, record: NodeConfig) => {
        const agent = PREDEFINED_AGENTS.find((a) => a.type === record.agentType);
        const Icon = agent?.icon || AppstoreOutlined;
        const color = agent?.color || '#8c8c8c';
        return (
          <Space>
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: 8,
                background: `${color}20`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Icon style={{ fontSize: 18, color }} />
            </div>
            <div>
              <Text strong>{record.name}</Text>
              <br />
              <Text type="secondary" style={{ fontSize: 12 }}>
                {record.description}
              </Text>
            </div>
          </Space>
        );
      },
    },
    {
      title: '类型',
      key: 'type',
      render: (_: unknown, record: NodeConfig) => (
        record.isCustom ? <Tag color="orange">自定义</Tag> : <Tag color="blue">预置</Tag>
      ),
    },
    {
      title: '模型',
      key: 'model',
      render: (_: unknown, record: NodeConfig) => (
        <Tag>{record.provider} / {record.model}</Tag>
      ),
    },
    {
      title: '语言',
      key: 'language',
      render: (_: unknown, record: NodeConfig) => (
        record.language === 'zh' ? '中文' : '英文'
      ),
    },
    {
      title: 'RAG',
      key: 'rag',
      render: (_: unknown, record: NodeConfig) => (
        record.ragEnabled ? <Tag color="cyan">启用</Tag> : <Tag>禁用</Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_: unknown, record: NodeConfig) => (
        <Space>
          <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)}>
            配置
          </Button>
          <Button size="small" type="primary" icon={<ThunderboltOutlined />} onClick={() => openPromptConfig(record)}>
            提示词
          </Button>
          {record.isCustom && (
            <Popconfirm title="确认删除此节点？" onConfirm={() => handleDeleteNode(record.id)}>
              <Button size="small" danger icon={<DeleteOutlined />}>
                删除
              </Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
  ];

  return (
    <div style={{ maxWidth: 1400, margin: '0 auto' }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 16,
        }}
      >
        <Title level={2}>工作流节点配置</Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateModalOpen(true)}>
          创建自定义节点
        </Button>
      </div>

      {/* Info Alert */}
      <Alert
        type="info"
        showIcon
        style={{ marginBottom: 16 }}
        message="节点配置说明"
        description="预置节点为系统默认的5个文档生成阶段，可配置每个节点使用的模型和提示词。自定义节点可用于扩展工作流能力。"
      />

      {/* Node Table */}
      <Card>
        <Table
          rowKey="id"
          dataSource={allNodes}
          columns={columns}
          pagination={false}
        />
      </Card>

      {/* Create Custom Node Modal */}
      <Modal
        title="创建自定义节点"
        open={createModalOpen}
        onCancel={() => {
          createForm.resetFields();
          setCreateModalOpen(false);
          setSelectedNode(null);
        }}
        onOk={handleCreateNode}
        width={600}
      >
        <Form form={createForm} layout="vertical">
          <Form.Item name="name" label="节点名称" rules={[{ required: true }]}>
            <Input placeholder="例如：代码审查" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={2} placeholder="节点功能描述..." />
          </Form.Item>
          <Form.Item name="agentType" label="Agent类型" initialValue="base">
            <Select>
              <Select.Option value="base">自定义节点</Select.Option>
              {PREDEFINED_AGENTS.map((a) => (
                <Select.Option key={a.type} value={a.type}>{a.name}</Select.Option>
              ))}
            </Select>
          </Form.Item>
          <Divider>模型配置</Divider>
          <Form.Item name="provider" label="LLM Provider" initialValue="deepseek">
            <Select options={PROVIDER_OPTIONS} onChange={handleCreateProviderChange} />
          </Form.Item>
          <Form.Item name="model" label="模型" initialValue="deepseek-chat">
            <Select
              showSearch
              allowClear
              options={MODEL_SUGGESTIONS[createForm.getFieldValue('provider') || 'deepseek']?.map((m) => ({
                value: m,
                label: m,
              })) || []}
            />
          </Form.Item>
          <Form.Item name="language" label="语言" initialValue="zh">
            <Select options={LANGUAGE_OPTIONS} />
          </Form.Item>
          <Form.Item name="ragEnabled" label="启用RAG" initialValue={false}>
            <Select>
              <Select.Option value={false}>禁用</Select.Option>
              <Select.Option value={true}>启用</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>

      {/* Edit Node Modal */}
      <Modal
        title={`配置节点: ${selectedNode?.name}`}
        open={editModalOpen}
        onCancel={() => { setEditModalOpen(false); setSelectedNode(null); }}
        onOk={handleUpdateNode}
        width={600}
        footer={selectedNode?.isCustom ? undefined : null}
      >
        {selectedNode && (
          <Form form={editForm} layout="vertical">
            <Form.Item name="name" label="节点名称" rules={[{ required: true }]}>
              <Input />
            </Form.Item>
            <Form.Item name="description" label="描述">
              <Input.TextArea rows={2} />
            </Form.Item>
            <Divider>模型配置</Divider>
            <Form.Item name="provider" label="LLM Provider">
              <Select options={PROVIDER_OPTIONS} onChange={handleProviderChange} />
            </Form.Item>
            <Form.Item name="model" label="模型">
              <Select showSearch allowClear />
            </Form.Item>
            <Form.Item name="language" label="语言">
              <Select options={LANGUAGE_OPTIONS} />
            </Form.Item>
            <Form.Item name="ragEnabled" label="启用RAG">
              <Select>
                <Select.Option value={false}>禁用</Select.Option>
                <Select.Option value={true}>启用</Select.Option>
              </Select>
            </Form.Item>
          </Form>
        )}
      </Modal>

      {/* Prompt Config Drawer */}
      <Modal
        title={`提示词配置: ${selectedNode?.name}`}
        open={!!selectedNode && !editModalOpen && !createModalOpen}
        onCancel={() => { setSelectedNode(null); }}
        footer={null}
        width={900}
      >
        {selectedNode && (
          <div>
            <Alert
              type="info"
              style={{ marginBottom: 16 }}
              message={`当前配置: ${selectedNode.provider} / ${selectedNode.model} / ${selectedNode.language === 'zh' ? '中文' : '英文'}`}
            />
            <Alert
              type="info"
              showIcon
              style={{ marginBottom: 16 }}
              message="提示词管理"
              description="提示词配置请在「提示词管理」页面进行修改，当前页面仅供查看。"
            />
            <Text type="secondary" style={{ fontSize: 12, marginBottom: 8, display: 'block' }}>
              当前提示词模板（未渲染）
            </Text>
            <TextArea
              value={promptQuery.data?.template_text || ''}
              readOnly
              rows={20}
              style={{ fontFamily: 'monospace', fontSize: 12, background: '#f5f5f5' }}
            />
            <div style={{ marginTop: 8 }}>
              <Text type="secondary" style={{ fontSize: 11 }}>
                模板来源: {promptQuery.data?.source || 'default'}
              </Text>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
