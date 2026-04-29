import { useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Card,
  Form,
  Select,
  Input,
  InputNumber,
  Slider,
  Button,
  Typography,
  Spin,
  Alert,
  message,
  Collapse,
  Tabs,
  Tooltip,
  Space,
  Divider,
} from 'antd';
import {
  SaveOutlined,
  ReloadOutlined,
  InfoCircleOutlined,
} from '@ant-design/icons';
import { getConfig, updateConfig } from '../api/config';

const { Title } = Typography;
const { TextArea } = Input;

const PROVIDER_OPTIONS = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'anthropic', label: 'Anthropic Claude' },
  { value: 'deepseek', label: 'DeepSeek' },
  { value: 'alibaba', label: '阿里云 (通义千问)' },
  { value: 'zhipu', label: '智谱 (GLM)' },
  { value: 'ollama', label: 'Ollama (本地)' },
  { value: 'custom', label: '自定义 (OpenAI 协议)' },
];

const FORMAT_OPTIONS = [
  { value: 'markdown', label: 'Markdown' },
  { value: 'pdf', label: 'PDF' },
  { value: 'html', label: 'HTML' },
  { value: 'all', label: '全部格式' },
];

const EMBEDDING_PROVIDER_OPTIONS = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'local', label: '本地 (sentence-transformers)' },
];

const CHUNKING_STRATEGY_OPTIONS = [
  { value: 'recursive', label: '递归字符分割 (Recursive)' },
  { value: 'character', label: '字符分割 (Character)' },
  { value: 'token', label: 'Token 分割' },
];

const PROVIDER_LABELS: Record<string, string> = {
  openai: 'OpenAI',
  anthropic: 'Anthropic Claude',
  ollama: 'Ollama (本地)',
  deepseek: 'DeepSeek',
  alibaba: '阿里云 (通义千问)',
  zhipu: '智谱 (GLM)',
  custom: '自定义 (OpenAI 协议)',
};

const PROVIDER_KEYS = ['openai', 'anthropic', 'deepseek', 'alibaba', 'zhipu', 'ollama', 'custom'] as const;

export default function Settings() {
  const [form] = Form.useForm();
  const queryClient = useQueryClient();

  const configQuery = useQuery({
    queryKey: ['config'],
    queryFn: getConfig,
  });

  useEffect(() => {
    if (configQuery.data) {
      form.setFieldsValue(configQuery.data);
    }
  }, [configQuery.data, form]);

  const saveMutation = useMutation({
    mutationFn: (values: Record<string, unknown>) => updateConfig(values),
    onSuccess: () => {
      message.success('配置已保存');
      queryClient.invalidateQueries({ queryKey: ['config'] });
    },
    onError: (err: Error) => {
      message.error(`保存失败: ${err.message}`);
    },
  });

  if (configQuery.isLoading) {
    return <div style={{ textAlign: 'center', paddingTop: 100 }}><Spin size="large" /></div>;
  }

  if (configQuery.error) {
    return <Alert type="error" message="加载配置失败" description={(configQuery.error as Error).message} showIcon />;
  }

  const helpIcon = (text: string) => (
    <Tooltip title={text}>
      <InfoCircleOutlined style={{ marginLeft: 4, color: '#999' }} />
    </Tooltip>
  );

  const collapseItems = [
    {
      key: 'llm',
      label: 'LLM 基础配置',
      children: (
        <>
          <Form.Item label="LLM 提供商" name={['llm', 'provider']}>
            <Select options={PROVIDER_OPTIONS} />
          </Form.Item>
          <Form.Item label="模型" name={['llm', 'model']}>
            <Input placeholder="如 gpt-4o, claude-sonnet-4-20250514, llama3" />
          </Form.Item>
          <Form.Item label="温度 (Temperature)" name={['llm', 'temperature']}>
            <Slider min={0} max={2} step={0.1} />
          </Form.Item>
          <Form.Item label="最大输出 Token 数" name={['llm', 'max_tokens']}>
            <InputNumber min={256} max={16384} step={256} style={{ width: '100%' }} />
          </Form.Item>
        </>
      ),
    },
    {
      key: 'providers',
      label: 'LLM 提供商配置',
      children: (
        <Tabs
          tabPosition="left"
          items={PROVIDER_KEYS.map((key) => ({
            key,
            label: PROVIDER_LABELS[key],
            children: (
              <>
                <Form.Item
                  label={
                    <span>
                      API Key
                      {helpIcon('直接输入 API Key，保存后写入 .env 文件，不会存储在配置文件中')}
                    </span>
                  }
                  name={['llm', key, 'api_key']}
                >
                  <Input.Password
                    placeholder="输入 API Key"
                    visibilityToggle
                  />
                </Form.Item>
                <Form.Item
                  label={
                    <span>
                      API Key 环境变量名
                      {helpIcon('环境变量名称，实际密钥从该环境变量读取')}
                    </span>
                  }
                  name={['llm', key, 'api_key_env']}
                >
                  <Input placeholder="如 OPENAI_API_KEY" />
                </Form.Item>
                <Form.Item label="API Base URL" name={['llm', key, 'base_url']}>
                  <Input placeholder={key === 'ollama' ? 'http://localhost:11434' : 'https://api.example.com/v1'} />
                </Form.Item>
                <Form.Item label="默认模型" name={['llm', key, 'model']}>
                  <Input placeholder="提供商级别的默认模型（可选）" />
                </Form.Item>
              </>
            ),
          }))}
        />
      ),
    },
    {
      key: 'rag',
      label: 'RAG 知识库配置',
      children: (
        <>
          <Divider orientation="left" plain>Embedding 嵌入</Divider>
          <Form.Item label="嵌入提供商" name={['rag', 'embedding', 'provider']}>
            <Select options={EMBEDDING_PROVIDER_OPTIONS} />
          </Form.Item>
          <Form.Item label="嵌入模型" name={['rag', 'embedding', 'model']}>
            <Input placeholder="text-embedding-3-small" />
          </Form.Item>

          <Divider orientation="left" plain>向量存储</Divider>
          <Form.Item label="存储路径" name={['rag', 'vector_store', 'path']}>
            <Input placeholder="./data/chroma" />
          </Form.Item>
          <Form.Item label="集合名称" name={['rag', 'vector_store', 'collection']}>
            <Input placeholder="knowledge_base" />
          </Form.Item>

          <Divider orientation="left" plain>文本切分</Divider>
          <Form.Item label="切分策略" name={['rag', 'chunking', 'strategy']}>
            <Select options={CHUNKING_STRATEGY_OPTIONS} />
          </Form.Item>
          <Form.Item label="块大小 (Chunk Size)" name={['rag', 'chunking', 'chunk_size']}>
            <InputNumber min={100} max={10000} step={100} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item label="块重叠 (Chunk Overlap)" name={['rag', 'chunking', 'chunk_overlap']}>
            <InputNumber min={0} max={2000} step={50} style={{ width: '100%' }} />
          </Form.Item>

          <Divider orientation="left" plain>检索</Divider>
          <Form.Item label="返回数量 (Top K)" name={['rag', 'retriever', 'top_k']}>
            <InputNumber min={1} max={50} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item label="相似度阈值 (Score Threshold)" name={['rag', 'retriever', 'score_threshold']}>
            <Slider min={0} max={1} step={0.05} />
          </Form.Item>
        </>
      ),
    },
    {
      key: 'agents',
      label: 'Agent 配置',
      children: (
        <>
          <Form.Item label="Agent 温度" name={['agents', 'temperature']}>
            <Slider min={0} max={2} step={0.1} />
          </Form.Item>
          <Form.Item label="最大重试次数" name={['agents', 'max_iterations']}>
            <InputNumber min={1} max={20} style={{ width: '100%' }} />
          </Form.Item>
        </>
      ),
    },
    {
      key: 'output',
      label: '输出配置',
      children: (
        <>
          <Form.Item label="输出格式" name={['output', 'format']}>
            <Select options={FORMAT_OPTIONS} />
          </Form.Item>
          <Form.Item label="输出目录" name={['output', 'output_dir']}>
            <Input placeholder="./output" />
          </Form.Item>
        </>
      ),
    },
    {
      key: 'api',
      label: 'API 配置',
      children: (
        <>
          <Form.Item label="监听地址" name={['api', 'host']}>
            <Input placeholder="0.0.0.0" />
          </Form.Item>
          <Form.Item label="端口" name={['api', 'port']}>
            <InputNumber min={1024} max={65535} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item
            label={
              <span>
                CORS 允许来源
                {helpIcon('每行一个来源，使用 * 允许所有来源')}
              </span>
            }
            name={['api', 'cors_origins']}
            getValueFromEvent={(e) =>
              (e.target.value as string).split('\n').filter((s) => s.trim())
            }
            getValueProps={(value: string[] | undefined) => ({
              value: (value || []).join('\n'),
            })}
          >
            <TextArea rows={3} placeholder={'*\nhttp://localhost:3000'} />
          </Form.Item>
        </>
      ),
    },
  ];

  return (
    <div style={{ maxWidth: 900 }}>
      <Title level={2}>系统配置</Title>

      <Card>
        <Form
          form={form}
          layout="vertical"
          onFinish={(values) => saveMutation.mutate(values)}
        >
          <Collapse
            defaultActiveKey={['llm']}
            items={collapseItems}
          />

          <Form.Item style={{ marginTop: 24 }}>
            <Space>
              <Button
                type="primary"
                icon={<SaveOutlined />}
                htmlType="submit"
                loading={saveMutation.isPending}
              >
                保存配置
              </Button>
              <Button
                icon={<ReloadOutlined />}
                onClick={() => configQuery.refetch()}
              >
                重新加载
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}
