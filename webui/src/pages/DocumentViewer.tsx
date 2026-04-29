import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  Card,
  List,
  Button,
  Space,
  Typography,
  Spin,
  Alert,
  Empty,
  Tag,
  message,
  Segmented,
  Select,
} from 'antd';
import {
  DownloadOutlined,
  FileTextOutlined,
  FilePdfOutlined,
  FileWordOutlined,
} from '@ant-design/icons';
import {
  getTaskFiles,
  getFileContent,
  getDownloadUrl,
  getFileDownloadUrl,
} from '../api/documents';
import { listWorkflows, listExecutions, getExecution } from '../api/workflows';
import MarkdownPreview from '../components/common/MarkdownPreview';
import FileSize from '../components/common/FileSize';

const { Title, Text } = Typography;

const FORMAT_ICONS: Record<string, React.ReactNode> = {
  md: <FileTextOutlined />,
  markdown: <FileTextOutlined />,
  pdf: <FilePdfOutlined />,
  html: <FileWordOutlined />,
};

// Node ID → display name mapping
const NODE_LABELS: Record<string, string> = {
  requirement_analyzer: '需求分析 (URS)',
  prd_generator: '产品需求文档 (PRD)',
  research_agent: '技术调研 (FSD)',
  tech_design_agent: '概要设计 (HLD)',
  docs_agent: '详细设计 (LLD)',
};

export default function DocumentViewer() {
  const { taskId, version } = useParams<{ taskId?: string; version?: string }>();

  // View mode: 'task' | 'execution'
  const [viewMode, setViewMode] = useState<'task' | 'execution'>(
    version ? 'execution' : 'task',
  );

  // Execution view state
  const [selectedWorkflow, setSelectedWorkflow] = useState<string | null>(null);
  const [selectedExecution, setSelectedExecution] = useState<string | null>(null);
  const [selectedNode, setSelectedNode] = useState<string | null>(null);

  // Task-based state
  const [taskSelectedFile, setTaskSelectedFile] = useState<string | null>(null);

  // ── Task files query ─────────────────────────────────────
  const filesQuery = useQuery({
    queryKey: ['task-files', taskId],
    queryFn: () => getTaskFiles(taskId!),
    enabled: viewMode === 'task' && !!taskId,
  });

  const contentQuery = useQuery({
    queryKey: ['file-content', taskId, taskSelectedFile],
    queryFn: () => getFileContent(taskId!, taskSelectedFile!),
    enabled: viewMode === 'task' && !!taskId && !!taskSelectedFile && taskSelectedFile.endsWith('.md'),
  });

  // ── Workflow list query ─────────────────────────────────
  const workflowsQuery = useQuery({
    queryKey: ['workflows'],
    queryFn: listWorkflows,
    enabled: viewMode === 'execution',
  });

  // ── Executions for selected workflow ───────────────────
  const executionsQuery = useQuery({
    queryKey: ['executions', selectedWorkflow],
    queryFn: () => listExecutions(selectedWorkflow!, 50),
    enabled: viewMode === 'execution' && !!selectedWorkflow,
  });

  // ── Execution detail ────────────────────────────────────
  const executionDetailQuery = useQuery({
    queryKey: ['execution-detail', selectedExecution],
    queryFn: () => getExecution(selectedExecution!),
    enabled: viewMode === 'execution' && !!selectedExecution,
  });

  // Auto-select from URL params
  useEffect(() => {
    if (version) {
      setSelectedExecution(version);
    }
  }, [version]);

  // Reset selection when switching modes
  const handleViewModeChange = (mode: 'task' | 'execution') => {
    setViewMode(mode);
    setSelectedNode(null);
    setTaskSelectedFile(null);
    if (mode === 'execution') {
      setSelectedExecution(null);
    }
  };

  const handleWorkflowChange = (workflowId: string | null) => {
    setSelectedWorkflow(workflowId);
    setSelectedExecution(null);
    setSelectedNode(null);
  };

  const handleExecutionChange = (executionId: string | null) => {
    setSelectedExecution(executionId);
    setSelectedNode(null);
  };

  // ── Download handlers ─────────────────────────────────
  const handleDownload = (format: string) => {
    if (!taskId) return;
    const url = getDownloadUrl(taskId, format);
    window.open(url, '_blank');
    message.success(`开始下载 ${format.toUpperCase()} 文件`);
  };

  const handleFileDownload = (filename: string) => {
    if (!taskId) return;
    const url = getFileDownloadUrl(taskId, filename);
    window.open(url, '_blank');
    message.success(`开始下载 ${filename}`);
  };

  // ── Render: Task view ─────────────────────────────────
  const renderTaskView = () => {
    const files = filesQuery.data?.files || [];

    if (filesQuery.isLoading) {
      return <div style={{ textAlign: 'center', paddingTop: 60 }}><Spin size="large" /></div>;
    }

    if (filesQuery.isError) {
      return <Alert type="error" message="加载失败" description={(filesQuery.error as Error).message} showIcon />;
    }

    return (
      <div style={{ display: 'flex', gap: 24, marginTop: 16 }}>
        <Card title="生成文件" style={{ width: 360, flexShrink: 0 }}>
          <List
            dataSource={files}
            renderItem={(file) => (
              <List.Item
                style={{
                  cursor: 'pointer',
                  background: taskSelectedFile === file.name ? '#e6f4ff' : undefined,
                  borderRadius: 6,
                  padding: '8px 12px',
                  marginBottom: 4,
                }}
                onClick={() => setTaskSelectedFile(file.name)}
                extra={
                  <Button
                    type="text"
                    size="small"
                    icon={<DownloadOutlined />}
                    onClick={(e) => {
                      e.stopPropagation();
                      handleFileDownload(file.name);
                    }}
                  />
                }
              >
                <List.Item.Meta
                  avatar={FORMAT_ICONS[file.format] || <FileTextOutlined />}
                  title={<Text style={{ fontSize: 13 }}>{file.display_name || file.name}</Text>}
                  description={<FileSize bytes={file.size} />}
                />
                <Tag>{file.format}</Tag>
              </List.Item>
            )}
          />

          <div style={{ marginTop: 16, borderTop: '1px solid #f0f0f0', paddingTop: 16 }}>
            <Text strong style={{ fontSize: 13, marginBottom: 8, display: 'block' }}>下载完整文档</Text>
            <Space wrap>
              <Button icon={<DownloadOutlined />} size="small" onClick={() => handleDownload('markdown')}>
                Markdown
              </Button>
              <Button icon={<FilePdfOutlined />} size="small" onClick={() => handleDownload('pdf')}>
                PDF
              </Button>
              <Button icon={<FileWordOutlined />} size="small" onClick={() => handleDownload('html')}>
                HTML
              </Button>
            </Space>
          </div>
        </Card>

        {/* Right: content preview */}
        <Card
          title={taskSelectedFile || '请选择文件'}
          style={{ flex: 1, minHeight: 500 }}
          bodyStyle={{ maxHeight: 'calc(100vh - 250px)', overflow: 'auto' }}
        >
          {!taskSelectedFile && <Empty description="点击左侧文件查看内容" />}

          {taskSelectedFile && taskSelectedFile.endsWith('.md') && contentQuery.isLoading && (
            <div style={{ textAlign: 'center', paddingTop: 60 }}><Spin /></div>
          )}

          {taskSelectedFile && taskSelectedFile.endsWith('.md') && contentQuery.data && (
            <MarkdownPreview content={contentQuery.data as string} />
          )}

          {taskSelectedFile && !taskSelectedFile.endsWith('.md') && (
            <Empty description="此文件不支持预览，请点击下载按钮下载查看" />
          )}
        </Card>
      </div>
    );
  };

  // ── Render: Execution view ───────────────────────────────
  const renderExecutionView = () => {
    if (workflowsQuery.isLoading) {
      return <div style={{ textAlign: 'center', paddingTop: 60 }}><Spin size="large" /></div>;
    }

    const workflows = workflowsQuery.data || [];
    const executionDetail = executionDetailQuery.data;
    const nodeOutputs = executionDetail?.node_outputs || {};

    return (
      <div style={{ display: 'flex', gap: 24, marginTop: 16 }}>
        {/* Left: selectors */}
        <Card title="选择版本" style={{ width: 360, flexShrink: 0 }}>
          <Space direction="vertical" style={{ width: '100%' }} size="middle">
            <div>
              <Text type="secondary" style={{ fontSize: 12, marginBottom: 4, display: 'block' }}>选择工作流</Text>
              <Select
                placeholder="请选择工作流"
                style={{ width: '100%' }}
                value={selectedWorkflow}
                onChange={handleWorkflowChange}
                options={workflows.map((w) => ({
                  value: w.id,
                  label: w.name,
                }))}
                allowClear
              />
            </div>

            {selectedWorkflow && (
              <div>
                <Text type="secondary" style={{ fontSize: 12, marginBottom: 4, display: 'block' }}>选择执行版本</Text>
                <Select
                  placeholder="请选择执行版本"
                  style={{ width: '100%' }}
                  value={selectedExecution}
                  onChange={handleExecutionChange}
                  options={(executionsQuery.data || []).map((e) => ({
                    value: e.id,
                    label: (
                      <Space>
                        <Tag color={e.success ? 'green' : 'red'}>{e.status}</Tag>
                        <Text>V{e.workflow_version}</Text>
                        <Text type="secondary">{new Date(e.created_at).toLocaleDateString('zh-CN')}</Text>
                      </Space>
                    ),
                  }))}
                  allowClear
                />
              </div>
            )}

            {executionDetail && (
              <div style={{ marginTop: 8 }}>
                <Alert
                  type={executionDetail.success ? 'success' : 'warning'}
                  message={`执行${executionDetail.success ? '成功' : '完成（有错误）'}`}
                  description={
                    <div>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        想法：{executionDetail.idea.slice(0, 50)}...
                      </Text>
                      <br />
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        时间：{new Date(executionDetail.created_at).toLocaleString('zh-CN')}
                      </Text>
                    </div>
                  }
                />
              </div>
            )}
          </Space>

          {/* Node list */}
          {selectedExecution && executionDetail && (
            <div style={{ marginTop: 16 }}>
              <Text strong style={{ fontSize: 13, marginBottom: 8, display: 'block' }}>文档列表</Text>
              {Object.keys(nodeOutputs).length === 0 ? (
                <Empty description="暂无输出" />
              ) : (
                <List
                  dataSource={Object.entries(nodeOutputs)}
                  renderItem={([nodeId, content]) => {
                    const label = NODE_LABELS[nodeId] || nodeId;
                    const isSelected = selectedNode === nodeId;
                    return (
                      <List.Item
                        style={{
                          cursor: 'pointer',
                          background: isSelected ? '#e6f4ff' : undefined,
                          borderRadius: 6,
                          padding: '8px 12px',
                          marginBottom: 4,
                        }}
                        onClick={() => setSelectedNode(nodeId)}
                      >
                        <List.Item.Meta
                          avatar={<FileTextOutlined />}
                          title={<Text style={{ fontSize: 13 }}>{label}</Text>}
                          description={
                            <Text type="secondary" style={{ fontSize: 11 }}>
                              {(content as string).length} 字符
                            </Text>
                          }
                        />
                      </List.Item>
                    );
                  }}
                />
              )}
            </div>
          )}
        </Card>

        {/* Right: content preview */}
        <Card
          title={selectedNode ? (NODE_LABELS[selectedNode] || selectedNode) : '请选择文档'}
          style={{ flex: 1, minHeight: 500 }}
          bodyStyle={{ maxHeight: 'calc(100vh - 250px)', overflow: 'auto' }}
        >
          {!selectedNode && <Empty description="点击左侧文档查看内容" />}

          {selectedNode && executionDetailQuery.isLoading && (
            <div style={{ textAlign: 'center', paddingTop: 60 }}><Spin /></div>
          )}

          {selectedNode && executionDetail && (
            <MarkdownPreview content={executionDetail.node_outputs[selectedNode] || ''} />
          )}
        </Card>
      </div>
    );
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
        <Title level={2}>文档查看</Title>
        <Segmented
          value={viewMode}
          onChange={(val) => handleViewModeChange(val as 'task' | 'execution')}
          options={[
            { label: '当前任务', value: 'task' },
            { label: '执行历史', value: 'execution' },
          ]}
        />
      </div>

      {viewMode === 'task' && renderTaskView()}
      {viewMode === 'execution' && renderExecutionView()}
    </div>
  );
}
