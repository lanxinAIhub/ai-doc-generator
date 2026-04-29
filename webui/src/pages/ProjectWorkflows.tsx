import { useState, useCallback, useMemo, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Edge,
  Node,
  Handle,
  Position,
  NodeProps,
  useReactFlow,
  ReactFlowProvider,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {
  Card,
  Button,
  Space,
  Typography,
  Modal,
  Form,
  Input,
  Select,
  Tag,
  message,
  Divider,
  Drawer,
  Tooltip,
  Popconfirm,
  Empty,
  List,
  Tabs,
  Alert,
  Breadcrumb,
  Table,
  Statistic,
  Row,
  Col,
  Upload,
  InputNumber,
  Collapse,
} from 'antd';
import {
  PlusOutlined,
  PlayCircleOutlined,
  DeleteOutlined,
  SaveOutlined,
  CloseOutlined,
  EditOutlined,
  NodeIndexOutlined,
  ApartmentOutlined,
  FileTextOutlined,
  ReadOutlined,
  ProfileOutlined,
  ContainerOutlined,
  AppstoreOutlined,
  HistoryOutlined,
  SwapOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
  HomeOutlined,
  CopyOutlined,
  DownloadOutlined,
  UploadOutlined,
  CheckCircleFilled,
  ExclamationCircleFilled,
  WarningFilled,
  BarChartOutlined,
  SettingOutlined,
  PauseCircleOutlined,
  PlayCircleOutlined,
  StopOutlined,
  EyeOutlined,
} from '@ant-design/icons';
import {
  listWorkflows,
  createWorkflow,
  updateWorkflow,
  deleteWorkflow,
  executeWorkflow,
  listExecutions,
  getExecution,
  compareExecutions,
  listTemplates,
  cloneWorkflow,
  exportWorkflow,
  importWorkflow,
  validateWorkflow,
  getWorkflowStats,
  pauseExecution,
  resumeExecution,
  cancelExecution,
  type ExecutionSummary,
  type WorkflowValidation,
  type WorkflowStats,
} from '../api/workflows';
import { getProject } from '../api/projects';
import type { WorkflowResponse, WorkflowNodeSchema, WorkflowEdgeSchema, WorkflowParameter } from '../types';

const { Title, Text } = Typography;
const { TextArea } = Input;

const PREDEFINED_AGENTS = [
  { value: 'requirement_analyzer', label: '需求分析 (URS)', color: '#1890ff', icon: ApartmentOutlined },
  { value: 'prd_generator', label: '产品需求文档 (PRD)', color: '#52c41a', icon: FileTextOutlined },
  { value: 'research_agent', label: '功能规格说明 (FSD)', color: '#722ed1', icon: ReadOutlined },
  { value: 'tech_design_agent', label: '概要设计 (HLD)', color: '#fa8c16', icon: ProfileOutlined },
  { value: 'docs_agent', label: '详细设计 (LLD)', color: '#f5222d', icon: ContainerOutlined },
];

const getAgentConfig = (type: string) => {
  const found = PREDEFINED_AGENTS.find((a) => a.value === type);
  return found || { label: type, color: '#8c8c8c', icon: AppstoreOutlined };
};

function WorkflowNodeComponent({ data, selected }: NodeProps) {
  const config = getAgentConfig(data.agentType as string);
  const Icon = config.icon;

  return (
    <div
      style={{
        background: selected ? '#1890ff' : '#fff',
        border: `2px solid ${selected ? '#1890ff' : config.color}`,
        borderRadius: 12,
        padding: '12px 16px',
        minWidth: 180,
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        transition: 'all 0.2s',
      }}
    >
      <Handle type="target" position={Position.Left} style={{ background: config.color }} />

      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
        <Icon style={{ fontSize: 18, color: selected ? '#fff' : config.color }} />
        <Text strong style={{ color: selected ? '#fff' : '#000', fontSize: 14 }}>
          {data.label as string}
        </Text>
      </div>

      <div style={{ marginBottom: 4 }}>
        <Tag style={{ background: selected ? 'rgba(255,255,255,0.2)' : `${config.color}20`, border: 'none', color: selected ? '#fff' : config.color }}>
          {config.label}
        </Tag>
      </div>

      {!!data.ragEnabled && <Tag color="blue" style={{ fontSize: 10 }}>RAG</Tag>}

      <Handle type="source" position={Position.Right} style={{ background: config.color }} />
    </div>
  );
}

const nodeTypes = { workflowNode: WorkflowNodeComponent };

function ExecutionHistory({
  projectId,
  workflowId,
  onCompare,
  onViewLog,
}: {
  projectId: string;
  workflowId: string;
  onCompare: (a: string, b: string) => void;
  onViewLog: (executionId: string) => void;
}) {
  const queryClient = useQueryClient();
  const executionsQuery = useQuery({
    queryKey: ['executions', projectId, workflowId],
    queryFn: () => listExecutions(projectId, workflowId, 50),
    enabled: !!workflowId,
  });

  const pauseMutation = useMutation({
    mutationFn: pauseExecution,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['executions', projectId, workflowId] }),
  });

  const resumeMutation = useMutation({
    mutationFn: resumeExecution,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['executions', projectId, workflowId] }),
  });

  const cancelMutation = useMutation({
    mutationFn: cancelExecution,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['executions', projectId, workflowId] }),
  });

  const [selectedExecutions, setSelectedExecutions] = useState<string[]>([]);

  const toggleSelection = (id: string) => {
    setSelectedExecutions((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    );
  };

  const getStatusIcon = (status: string, success: boolean) => {
    if (status === 'completed' || success) return <CheckCircleOutlined style={{ color: '#52c41a' }} />;
    if (status === 'failed') return <CloseCircleOutlined style={{ color: '#f5222d' }} />;
    return <ClockCircleOutlined style={{ color: '#faad14' }} />;
  };

  const canControl = (status: string) => status === 'running' || status === 'pending';

  return (
    <div style={{ padding: '16px 0' }}>
      {selectedExecutions.length === 2 && (
        <Button
          type="primary"
          icon={<SwapOutlined />}
          onClick={() => onCompare(selectedExecutions[0], selectedExecutions[1])}
          style={{ marginBottom: 12 }}
        >
          对比所选版本
        </Button>
      )}
      <List
        loading={executionsQuery.isLoading}
        dataSource={executionsQuery.data || []}
        renderItem={(item: ExecutionSummary) => (
          <List.Item
            style={{
              cursor: 'pointer',
              background: selectedExecutions.includes(item.id) ? '#e6f7ff' : 'transparent',
              padding: '12px',
              borderRadius: 8,
            }}
            onClick={() => toggleSelection(item.id)}
            actions={[
              <Tooltip title="查看详情" key="view">
                <Button type="text" size="small" icon={<EyeOutlined />} onClick={(e) => { e.stopPropagation(); onViewLog(item.id); }} />
              </Tooltip>,
              ...(canControl(item.status) ? [
                <Tooltip title="暂停" key="pause">
                  <Button type="text" size="small" icon={<PauseCircleOutlined />} onClick={(e) => { e.stopPropagation(); pauseMutation.mutate(item.id); }} />
                </Tooltip>,
                <Tooltip title="取消" key="cancel">
                  <Button type="text" size="small" danger icon={<StopOutlined />} onClick={(e) => { e.stopPropagation(); cancelMutation.mutate(item.id); }} />
                </Tooltip>,
              ] : []),
            ]}
          >
            <List.Item.Meta
              avatar={getStatusIcon(item.status, item.success)}
              title={
                <Space>
                  <Text strong>V{item.workflow_version}</Text>
                  <Tag color={item.mode === 'incremental' ? 'orange' : 'blue'}>
                    {item.mode === 'incremental' ? '增量' : '全新'}
                  </Tag>
                  <Tag>{item.status}</Tag>
                </Space>
              }
              description={
                <div>
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    {new Date(item.created_at).toLocaleString('zh-CN')}
                  </Text>
                  <br />
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    {item.idea.slice(0, 60)}...
                  </Text>
                </div>
              }
            />
          </List.Item>
        )}
        locale={{ emptyText: <Empty description="暂无执行历史" /> }}
      />
    </div>
  );
}

function ExecutionLogViewer({
  executionId,
  onClose,
}: {
  executionId: string;
  onClose: () => void;
}) {
  const { data, isLoading } = useQuery({
    queryKey: ['execution', executionId],
    queryFn: () => getExecution(executionId),
    enabled: !!executionId,
  });

  const getAgentConfig = (type: string) => {
    const found = PREDEFINED_AGENTS.find((a) => a.value === type);
    return found || { label: type, color: '#8c8c8c' };
  };

  const nodeTabs = useMemo(() => {
    if (!data?.node_outputs) return [];
    return Object.entries(data.node_outputs).map(([nodeId, output]) => {
      const config = getAgentConfig(nodeId);
      return {
        key: nodeId,
        label: config.label || nodeId,
        children: (
          <div>
            <Text type="secondary" style={{ fontSize: 12 }}>
              节点ID: {nodeId}
            </Text>
            <TextArea
              value={output}
              rows={20}
              readOnly
              style={{ fontFamily: 'monospace', fontSize: 12, marginTop: 8 }}
            />
          </div>
        ),
      };
    });
  }, [data]);

  return (
    <Drawer
      title="执行详情"
      open={true}
      onClose={onClose}
      width={700}
      extra={
        data && (
          <Space>
            <Tag color={data.success ? 'green' : 'red'}>
              {data.success ? '成功' : '失败'}
            </Tag>
            <Tag>{data.status}</Tag>
          </Space>
        )
      }
    >
      {isLoading ? (
        <div style={{ textAlign: 'center', padding: 40 }}>加载中...</div>
      ) : data ? (
        <div>
          <Row gutter={16} style={{ marginBottom: 16 }}>
            <Col span={12}>
              <Statistic title="工作流" value={data.workflow_name} />
            </Col>
            <Col span={12}>
              <Statistic title="版本" value={`V${data.workflow_version}`} />
            </Col>
          </Row>
          <Row gutter={16} style={{ marginBottom: 16 }}>
            <Col span={12}>
              <Statistic title="模式" value={data.mode === 'incremental' ? '增量' : '全新'} />
            </Col>
            <Col span={12}>
              <Statistic title="语言" value={data.language} />
            </Col>
          </Row>
          <Row gutter={16} style={{ marginBottom: 16 }}>
            <Col span={24}>
              <Text type="secondary">想法: {data.idea}</Text>
            </Col>
          </Row>
          <Divider>执行时间</Divider>
          <Row gutter={16} style={{ marginBottom: 16 }}>
            <Col span={12}>
              <Text type="secondary">开始: {new Date(data.created_at).toLocaleString('zh-CN')}</Text>
            </Col>
            <Col span={12}>
              <Text type="secondary">完成: {new Date(data.completed_at).toLocaleString('zh-CN')}</Text>
            </Col>
          </Row>
          {data.errors.length > 0 && (
            <>
              <Divider>错误信息</Divider>
              <Alert
                message="执行错误"
                description={
                  <ul style={{ margin: 0, paddingLeft: 20 }}>
                    {data.errors.map((err, i) => (
                      <li key={i}>{err}</li>
                    ))}
                  </ul>
                }
                type="error"
                showIcon
              />
            </>
          )}
          {nodeTabs.length > 0 && (
            <>
              <Divider>节点输出</Divider>
              <Tabs items={nodeTabs} />
            </>
          )}
        </div>
      ) : (
        <div style={{ textAlign: 'center', padding: 40 }}>加载失败</div>
      )}
    </Drawer>
  );
}

function CompareView({
  projectId,
  workflowId,
  executionA,
  executionB,
  onClose,
}: {
  projectId: string;
  workflowId: string;
  executionA: string;
  executionB: string;
  onClose: () => void;
}) {
  const compareQuery = useQuery({
    queryKey: ['compare', projectId, workflowId, executionA, executionB],
    queryFn: () => compareExecutions(projectId, workflowId, executionA, executionB),
    enabled: !!executionA && !!executionB,
  });

  const execAQuery = useQuery({
    queryKey: ['execution', executionA],
    queryFn: () => getExecution(executionA),
    enabled: !!executionA,
  });

  const execBQuery = useQuery({
    queryKey: ['execution', executionB],
    queryFn: () => getExecution(executionB),
    enabled: !!executionB,
  });

  return (
    <Modal
      title="版本对比"
      open={true}
      onCancel={onClose}
      footer={null}
      width={1000}
    >
      {compareQuery.isLoading ? (
        <div style={{ textAlign: 'center', padding: 40 }}>加载中...</div>
      ) : compareQuery.data ? (
        <Tabs
          items={compareQuery.data.diffs.map((diff: any) => {
            const node = PREDEFINED_AGENTS.find((a) => a.value === diff.node_id);
            const nodeName = node?.label || diff.node_id;
            const outputA = execAQuery.data?.node_outputs[diff.node_id] || '';
            const outputB = execBQuery.data?.node_outputs[diff.node_id] || '';

            return {
              key: diff.node_id,
              label: nodeName,
              children: (
                <div>
                  <Space style={{ marginBottom: 12 }}>
                    <Tag color={diff.in_a ? 'green' : 'default'}>版本A {diff.in_a ? '✓' : '✗'}</Tag>
                    <Tag color={diff.in_b ? 'green' : 'default'}>版本B {diff.in_b ? '✓' : '✗'}</Tag>
                    <Text type="secondary">相似度: {(diff.similarity * 100).toFixed(1)}%</Text>
                  </Space>
                  <TextArea
                    value={`=== 版本A ===\n${outputA}\n\n=== 版本B ===\n${outputB}`}
                    rows={15}
                    readOnly
                    style={{ fontFamily: 'monospace', fontSize: 12 }}
                  />
                </div>
              ),
            };
          })}
        />
      ) : (
        <div style={{ textAlign: 'center', padding: 40 }}>加载失败</div>
      )}
    </Modal>
  );
}

function WorkflowCanvas({
  workflow,
  onSave,
  onCancel,
}: {
  workflow: WorkflowResponse | null;
  onSave: (name: string, desc: string, nodes: WorkflowNodeSchema[], edges: WorkflowEdgeSchema[], tags?: string[], parameters?: WorkflowParameter[]) => void;
  onCancel: () => void;
}) {
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [name, setName] = useState(workflow?.name || '新工作流');
  const [description, setDescription] = useState(workflow?.description || '');
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [selectNodeModalOpen, setSelectNodeModalOpen] = useState(false);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [editForm] = Form.useForm();
  const [parameters, setParameters] = useState<WorkflowParameter[]>(workflow?.parameters || []);
  const [tags, setTags] = useState<string[]>(workflow?.tags || []);
  const [paramModalOpen, setParamModalOpen] = useState(false);
  const [editingParam, setEditingParam] = useState<WorkflowParameter | null>(null);
  const [paramForm] = Form.useForm();
  const { fitView } = useReactFlow();

  useEffect(() => {
    if (workflow) {
      const flowNodes: Node[] = workflow.nodes.map((node, idx) => ({
        id: node.id,
        type: 'workflowNode',
        position: { x: (idx % 3) * 280, y: Math.floor(idx / 3) * 150 },
        data: {
          label: node.name,
          agentType: node.agent_type,
          ragEnabled: node.rag_enabled,
        },
      }));

      const flowEdges: Edge[] = workflow.edges.map((edge) => ({
        id: `${edge.from_node}-${edge.to_node}`,
        source: edge.from_node,
        target: edge.to_node,
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#1890ff', strokeWidth: 2 },
      }));

      setNodes(flowNodes);
      setEdges(flowEdges);
      setName(workflow.name);
      setDescription(workflow.description);
      setParameters(workflow.parameters || []);
      setTags(workflow.tags || []);

      setTimeout(() => fitView({ padding: 0.2 }), 100);
    } else {
      setNodes([]);
      setEdges([]);
      setParameters([]);
      setTags([]);
    }
  }, [workflow, setNodes, setEdges, fitView]);

  const onConnect = useCallback(
    (params: Connection) => {
      setEdges((eds) =>
        addEdge({ ...params, type: 'smoothstep', animated: true, style: { stroke: '#1890ff', strokeWidth: 2 } }, eds),
      );
    },
    [setEdges],
  );

  // Parameter management
  const handleAddParameter = () => {
    setEditingParam(null);
    paramForm.resetFields();
    setParamModalOpen(true);
  };

  const handleEditParameter = (param: WorkflowParameter) => {
    setEditingParam(param);
    paramForm.setFieldsValue(param);
    setParamModalOpen(true);
  };

  const handleDeleteParameter = (name: string) => {
    setParameters((prev) => prev.filter((p) => p.name !== name));
  };

  const handleSaveParameter = () => {
    const values = paramForm.getFieldsValue();
    if (editingParam) {
      setParameters((prev) => prev.map((p) => p.name === editingParam.name ? { ...values, options: values.options || [] } as WorkflowParameter : p));
    } else {
      setParameters((prev) => [...prev, { ...values, options: values.options || [] } as WorkflowParameter]);
    }
    setParamModalOpen(false);
  };

  const onNodeClick = useCallback((_: React.MouseEvent, node: Node) => {
    setSelectedNode(node);
    const schema = workflow?.nodes.find((n) => n.id === node.id);
    if (schema) {
      editForm.setFieldsValue({
        name: schema.name,
        description: schema.description,
        agent_type: schema.agent_type,
        rag_enabled: schema.rag_enabled,
        timeout: schema.timeout || 300,
        retry_count: schema.retry_count || 0,
        retry_delay: schema.retry_delay || 5,
      });
    } else {
      editForm.setFieldsValue({
        name: node.data.label,
        description: '',
        agent_type: node.data.agentType,
        rag_enabled: node.data.ragEnabled || false,
        timeout: node.data.timeout || 300,
        retry_count: node.data.retry_count || 0,
        retry_delay: node.data.retry_delay || 5,
      });
    }
    setEditModalOpen(true);
  }, [workflow, editForm]);

  const handleAddNode = () => setSelectNodeModalOpen(true);

  const handleSelectNode = (agentType: string, label: string) => {
    const newId = `node_${Date.now()}`;
    const newNode: Node = {
      id: newId,
      type: 'workflowNode',
      position: { x: Math.random() * 400 + 50, y: Math.random() * 300 + 50 },
      data: { label, agentType, ragEnabled: false, timeout: 300, retry_count: 0, retry_delay: 5 },
    };
    setNodes((nds) => [...nds, newNode]);
    setSelectNodeModalOpen(false);
  };

  const handleDeleteNode = (nodeId: string) => {
    setNodes((nds) => nds.filter((n) => n.id !== nodeId));
    setEdges((eds) => eds.filter((e) => e.source !== nodeId && e.target !== nodeId));
  };

  const handleUpdateNode = () => {
    if (!selectedNode) return;
    const values = editForm.getFieldsValue();
    setNodes((nds) =>
      nds.map((n) =>
        n.id === selectedNode.id ? {
          ...n,
          data: {
            ...n.data,
            label: values.name,
            agentType: values.agent_type,
            ragEnabled: values.rag_enabled,
            timeout: values.timeout || 300,
            retry_count: values.retry_count || 0,
            retry_delay: values.retry_delay || 5,
          }
        } : n,
      ),
    );
    setEditModalOpen(false);
  };

  const handleSave = () => {
    const workflowNodes: WorkflowNodeSchema[] = nodes.map((n) => ({
      id: n.id,
      name: n.data.label as string,
      description: '',
      agent_type: n.data.agentType as string,
      prompt_template: description || '',
      llm_provider: '',
      llm_model: '',
      rag_enabled: n.data.ragEnabled as boolean,
      timeout: n.data.timeout as number || 300,
      retry_count: n.data.retry_count as number || 0,
      retry_delay: n.data.retry_delay as number || 5,
      input_docs: edges.filter((e) => e.target === n.id).map((e) => e.source),
      output_field: '',
      output_doc_type: '',
      metadata: {},
    }));

    const workflowEdges: WorkflowEdgeSchema[] = edges.map((e) => ({
      from_node: e.source,
      to_node: e.target,
    }));

    onSave(name, description, workflowNodes, workflowEdges, tags, parameters);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '12px 16px', background: '#fafafa', borderBottom: '1px solid #e8e8e8' }}>
        <Space>
          <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="工作流名称" style={{ width: 200, fontWeight: 600 }} />
          <Input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="描述" style={{ width: 200 }} />
        </Space>
        <Space>
          <Button icon={<PlusOutlined />} onClick={handleAddNode}>添加节点</Button>
          <Button icon={<SaveOutlined />} type="primary" onClick={handleSave}>保存</Button>
          <Button icon={<CloseOutlined />} onClick={onCancel}>关闭</Button>
        </Space>
      </div>

      <Collapse
        ghost
        style={{ background: '#fafafa', borderBottom: '1px solid #e8e8e8' }}
        items={[{
          key: 'params',
          label: <Text type="secondary"><SettingOutlined /> 参数配置 ({parameters.length})</Text>,
          children: (
            <div style={{ padding: '8px 16px' }}>
              <Space wrap style={{ marginBottom: 8 }}>
                {parameters.length === 0 && <Text type="secondary">暂无参数</Text>}
                {parameters.map((param) => (
                  <Tag
                    key={param.name}
                    closable
                    onClose={() => handleDeleteParameter(param.name)}
                    style={{ cursor: 'pointer' }}
                    onClick={() => handleEditParameter(param)}
                  >
                    {param.label || param.name} ({param.type})
                  </Tag>
                ))}
                <Button type="dashed" size="small" icon={<PlusOutlined />} onClick={handleAddParameter}>
                  添加参数
                </Button>
              </Space>
            </div>
          ),
        }]}
      />

      <div style={{ flex: 1, height: 'calc(100% - 120px)' }}>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={onNodeClick}
          nodeTypes={nodeTypes}
          fitView
          snapToGrid
          snapGrid={[20, 20]}
          defaultEdgeOptions={{ type: 'smoothstep', animated: true, style: { stroke: '#1890ff', strokeWidth: 2 } }}
        >
          <Controls />
          <MiniMap nodeColor={(n) => getAgentConfig((n.data as any)?.agentType || 'base').color} maskColor="rgba(0,0,0,0.1)" />
          <Background gap={20} size={1} />
        </ReactFlow>
      </div>

      <Modal title="选择节点类型" open={selectNodeModalOpen} onCancel={() => setSelectNodeModalOpen(false)} footer={null} width={500}>
        <List
          dataSource={PREDEFINED_AGENTS}
          renderItem={(item) => (
            <List.Item
              style={{ cursor: 'pointer', padding: 16 }}
              onClick={() => handleSelectNode(item.value, item.label)}
            >
              <List.Item.Meta
                avatar={<div style={{ width: 40, height: 40, borderRadius: 8, background: `${item.color}20`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <item.icon style={{ fontSize: 20, color: item.color }} />
                </div>}
                title={item.label}
                description={item.label}
              />
            </List.Item>
          )}
        />
      </Modal>

      <Modal title="编辑节点" open={editModalOpen} onCancel={() => setEditModalOpen(false)} onOk={handleUpdateNode} width={500}>
        <Form form={editForm} layout="vertical">
          <Form.Item name="name" label="节点名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="agent_type" label="Agent 类型">
            <Select disabled>
              {PREDEFINED_AGENTS.map((t) => <Select.Option key={t.value} value={t.value}>{t.label}</Select.Option>)}
            </Select>
          </Form.Item>
          <Form.Item name="rag_enabled" label="启用 RAG">
            <Select>
              <Select.Option value={false}>禁用</Select.Option>
              <Select.Option value={true}>启用</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="timeout" label="超时时间（秒）">
            <InputNumber min={30} max={3600} style={{ width: '100%' }} placeholder="300" />
          </Form.Item>
          <Form.Item name="retry_count" label="重试次数">
            <InputNumber min={0} max={5} style={{ width: '100%' }} placeholder="0" />
          </Form.Item>
          <Form.Item name="retry_delay" label="重试延迟（秒）">
            <InputNumber min={1} max={60} style={{ width: '100%' }} placeholder="5" />
          </Form.Item>
          {selectedNode && (
            <Popconfirm title="确定删除此节点？" onConfirm={() => { handleDeleteNode(selectedNode.id); setEditModalOpen(false); }}>
              <Button danger style={{ marginTop: 8 }}>删除节点</Button>
            </Popconfirm>
          )}
        </Form>
      </Modal>

      <Modal
        title={editingParam ? '编辑参数' : '添加参数'}
        open={paramModalOpen}
        onCancel={() => setParamModalOpen(false)}
        onOk={handleSaveParameter}
        width={400}
      >
        <Form form={paramForm} layout="vertical">
          <Form.Item name="name" label="参数名称" rules={[{ required: true }]}>
            <Input disabled={!!editingParam} placeholder="如: project_name" />
          </Form.Item>
          <Form.Item name="label" label="显示标签" rules={[{ required: true }]}>
            <Input placeholder="如: 项目名称" />
          </Form.Item>
          <Form.Item name="type" label="参数类型" rules={[{ required: true }]}>
            <Select>
              <Select.Option value="string">字符串</Select.Option>
              <Select.Option value="number">数字</Select.Option>
              <Select.Option value="boolean">布尔值</Select.Option>
              <Select.Option value="select">下拉选择</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="default" label="默认值">
            <Input placeholder="可选" />
          </Form.Item>
          <Form.Item name="required" label="是否必填" valuePropName="checked">
            <Input type="checkbox" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={2} placeholder="参数说明" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}

export default function ProjectWorkflows() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [selectedWorkflow, setSelectedWorkflow] = useState<WorkflowResponse | null>(null);
  const [canvasMode, setCanvasMode] = useState<'list' | 'edit'>('list');
  const [executeModalOpen, setExecuteModalOpen] = useState(false);
  const [historyDrawerOpen, setHistoryDrawerOpen] = useState(false);
  const [logViewerExecutionId, setLogViewerExecutionId] = useState<string | null>(null);
  const [compareData, setCompareData] = useState<{ a: string; b: string } | null>(null);
  const [idea, setIdea] = useState('');
  const [language, setLanguage] = useState('zh');
  const [mode, setMode] = useState('full');
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [templateModalOpen, setTemplateModalOpen] = useState(false);
  const [importModalOpen, setImportModalOpen] = useState(false);
  const [exportModalOpen, setExportModalOpen] = useState(false);
  const [statsModalOpen, setStatsModalOpen] = useState(false);
  const [selectedWorkflowForExport, setSelectedWorkflowForExport] = useState<WorkflowResponse | null>(null);
  const [validationResult, setValidationResult] = useState<WorkflowValidation | null>(null);

  const projectQuery = useQuery({
    queryKey: ['project', projectId],
    queryFn: () => getProject(projectId!),
    enabled: !!projectId,
  });

  const workflowsQuery = useQuery({
    queryKey: ['workflows', projectId],
    queryFn: () => listWorkflows(projectId!),
    enabled: !!projectId,
  });

  const templatesQuery = useQuery({
    queryKey: ['templates', projectId],
    queryFn: () => listTemplates(projectId!),
    enabled: !!projectId && templateModalOpen,
  });

  const statsQuery = useQuery({
    queryKey: ['workflow-stats', projectId, selectedWorkflowForExport?.id],
    queryFn: () => getWorkflowStats(projectId!, selectedWorkflowForExport!.id),
    enabled: !!projectId && !!selectedWorkflowForExport && statsModalOpen,
  });

  const createMutation = useMutation({
    mutationFn: (req: { name: string; description?: string; nodes?: WorkflowNodeSchema[]; edges?: WorkflowEdgeSchema[]; tags?: string[]; parameters?: WorkflowParameter[] }) =>
      createWorkflow(projectId!, req as any),
    onSuccess: (data) => {
      message.success('工作流创建成功');
      queryClient.invalidateQueries({ queryKey: ['workflows', projectId] });
      setSelectedWorkflow(data);
      setCanvasMode('edit');
    },
    onError: (err: Error) => message.error(`创建失败: ${err.message}`),
  });

  const updateMutation = useMutation({
    mutationFn: ({ workflowId, data }: { workflowId: string; data: any }) =>
      updateWorkflow(projectId!, workflowId, data),
    onSuccess: () => {
      message.success('工作流已保存');
      queryClient.invalidateQueries({ queryKey: ['workflows', projectId] });
    },
    onError: (err: Error) => message.error(`保存失败: ${err.message}`),
  });

  const deleteMutation = useMutation({
    mutationFn: (workflowId: string) => deleteWorkflow(projectId!, workflowId),
    onSuccess: () => {
      message.success('工作流已删除');
      queryClient.invalidateQueries({ queryKey: ['workflows', projectId] });
      setSelectedWorkflow(null);
    },
    onError: (err: Error) => message.error(`删除失败: ${err.message}`),
  });

  const executeMutation = useMutation({
    mutationFn: () => {
      if (!selectedWorkflow) throw new Error('未选择工作流');
      return executeWorkflow(projectId!, selectedWorkflow.id, { idea, language, mode });
    },
    onSuccess: (data) => {
      message.success('工作流已启动');
      setExecuteModalOpen(false);
      navigate(`/progress/${data.task_id}`);
    },
    onError: (err: Error) => message.error(`启动失败: ${err.message}`),
  });

  const cloneMutation = useMutation({
    mutationFn: (workflowId: string) => cloneWorkflow(projectId!, workflowId),
    onSuccess: () => {
      message.success('工作流克隆成功');
      queryClient.invalidateQueries({ queryKey: ['workflows', projectId] });
    },
    onError: (err: Error) => message.error(`克隆失败: ${err.message}`),
  });

  const importMutation = useMutation({
    mutationFn: ({ name, workflowJson }: { name: string; workflowJson: Record<string, unknown> }) =>
      importWorkflow(projectId!, name, workflowJson),
    onSuccess: (data) => {
      message.success('工作流导入成功');
      queryClient.invalidateQueries({ queryKey: ['workflows', projectId] });
      setImportModalOpen(false);
    },
    onError: (err: Error) => message.error(`导入失败: ${err.message}`),
  });

  const createFromTemplateMutation = useMutation({
    mutationFn: ({ templateId, name }: { templateId: string; name?: string }) =>
      createFromTemplate(projectId!, templateId, name),
    onSuccess: (data) => {
      message.success('从模板创建成功');
      queryClient.invalidateQueries({ queryKey: ['workflows', projectId] });
      setTemplateModalOpen(false);
      openEdit(data);
    },
    onError: (err: Error) => message.error(`创建失败: ${err.message}`),
  });

  const allWorkflows = useMemo(() => {
    return workflowsQuery.data || [];
  }, [workflowsQuery.data]);

  const openEdit = (workflow: WorkflowResponse) => {
    setSelectedWorkflow(workflow);
    setCanvasMode('edit');
  };

  const openExecute = (workflow: WorkflowResponse) => {
    setSelectedWorkflow(workflow);
    setIdea('');
    setExecuteModalOpen(true);
  };

  const openHistory = (workflow: WorkflowResponse) => {
    setSelectedWorkflow(workflow);
    setHistoryDrawerOpen(true);
  };

  const handleSaveWorkflow = (
    name: string,
    description: string,
    nodes: WorkflowNodeSchema[],
    edges: WorkflowEdgeSchema[],
    tags?: string[],
    parameters?: WorkflowParameter[],
  ) => {
    if (selectedWorkflow?.id) {
      updateMutation.mutate({ workflowId: selectedWorkflow.id, data: { name, description, nodes, edges, tags, parameters } as any });
    } else {
      createMutation.mutate({ name, description, nodes, edges, tags, parameters });
    }
  };

  const handleCompare = (a: string, b: string) => {
    setCompareData({ a, b });
    setHistoryDrawerOpen(false);
  };

  const handleExport = (wf: WorkflowResponse) => {
    setSelectedWorkflowForExport(wf);
    setExportModalOpen(true);
  };

  const handleStats = (wf: WorkflowResponse) => {
    setSelectedWorkflowForExport(wf);
    setStatsModalOpen(true);
  };

  if (canvasMode === 'edit') {
    return (
      <div style={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '12px 16px', background: '#fafafa', borderBottom: '1px solid #e8e8e8' }}>
          <Space>
            <Button icon={<HomeOutlined />} onClick={() => { setCanvasMode('list'); setSelectedWorkflow(null); }}>
              返回项目
            </Button>
            <Text strong>{projectQuery.data?.name || '项目'}</Text>
          </Space>
        </div>
        <div style={{ flex: 1 }}>
          <ReactFlowProvider>
            <WorkflowCanvas
              workflow={selectedWorkflow}
              onSave={handleSaveWorkflow}
              onCancel={() => { setCanvasMode('list'); setSelectedWorkflow(null); }}
            />
          </ReactFlowProvider>
        </div>
      </div>
    );
  }

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div style={{ padding: '16px 24px', background: '#fff', borderBottom: '1px solid #e8e8e8' }}>
        <Breadcrumb
          items={[
            { title: <a onClick={() => navigate('/projects')}>项目管理</a> },
            { title: projectQuery.data?.name || '加载中...' },
          ]}
        />
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px 24px', background: '#fff' }}>
        <Title level={2} style={{ margin: 0 }}>{projectQuery.data?.name || '项目'} - 工作流</Title>
        <Space>
          <Button icon={<UploadOutlined />} onClick={() => setImportModalOpen(true)}>导入</Button>
          <Button icon={<DownloadOutlined />} onClick={() => setExportModalOpen(true)} disabled={!selectedWorkflowForExport}>导出</Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateModalOpen(true)}>
            新建工作流
          </Button>
        </Space>
      </div>

      <div style={{ flex: 1, padding: '16px 24px', overflow: 'auto' }}>
        {workflowsQuery.isLoading ? (
          <Card loading />
        ) : allWorkflows.length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: 16 }}>
            {allWorkflows.map((wf) => (
              <Card key={wf.id} hoverable onClick={() => openEdit(wf)} style={{ borderRadius: 12 }} actions={[
                <Tooltip title="编辑"><EditOutlined key="edit" onClick={(e) => { e.stopPropagation(); openEdit(wf); }} /></Tooltip>,
                <Tooltip title="克隆"><CopyOutlined key="clone" onClick={(e) => { e.stopPropagation(); cloneMutation.mutate(wf.id); }} /></Tooltip>,
                <Tooltip title="执行"><PlayCircleOutlined key="play" onClick={(e) => { e.stopPropagation(); openExecute(wf); }} /></Tooltip>,
                <Tooltip title="统计"><BarChartOutlined key="stats" onClick={(e) => { e.stopPropagation(); handleStats(wf); }} /></Tooltip>,
                <Tooltip title="历史"><HistoryOutlined key="history" onClick={(e) => { e.stopPropagation(); openHistory(wf); }} /></Tooltip>,
                <Popconfirm title="确认删除？" onConfirm={() => deleteMutation.mutate(wf.id)}>
                  <DeleteOutlined key="delete" />
                </Popconfirm>,
              ]}>
                <Card.Meta avatar={<div style={{ width: 48, height: 48, borderRadius: 8, background: 'linear-gradient(135deg, #52c41a, #1890ff)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}><NodeIndexOutlined style={{ fontSize: 24, color: '#fff' }} /></div>} title={wf.name} description={<><Text type="secondary">{wf.description || '无描述'}</Text><div style={{ marginTop: 8 }}><Tag>{wf.nodes.length} 节点</Tag><Tag color="blue">V{wf.version}</Tag>{wf.tags?.map(tag => <Tag key={tag} color="orange">{tag}</Tag>)}</div></>} />
              </Card>
            ))}
          </div>
        ) : (
          <Empty description="暂无工作流，点击新建创建" />
        )}
      </div>

      <Modal title={`执行工作流: ${selectedWorkflow?.name}`} open={executeModalOpen} onCancel={() => setExecuteModalOpen(false)} onOk={() => executeMutation.mutate()} confirmLoading={executeMutation.isPending} okText="启动执行" width={600}>
        <Space direction="vertical" size="middle" style={{ width: '100%' }}>
          <Alert type="info" message={`将执行工作流: ${selectedWorkflow?.name}`} description={`包含 ${selectedWorkflow?.nodes.length || 0} 个节点`} />
          <div>
            <Text type="secondary" style={{ fontSize: 12, marginBottom: 4, display: 'block' }}>产品想法</Text>
            <TextArea rows={4} placeholder="描述产品的核心需求..." value={idea} onChange={(e) => setIdea(e.target.value)} />
          </div>
          <Space>
            <Select value={language} onChange={setLanguage} options={[{ value: 'zh', label: '中文' }, { value: 'en', label: '英文' }]} style={{ width: 100 }} />
            <Select value={mode} onChange={setMode} options={[{ value: 'full', label: '全新生成' }, { value: 'incremental', label: '增量更新' }]} style={{ width: 120 }} />
          </Space>
        </Space>
      </Modal>

      <Drawer title={`执行历史: ${selectedWorkflow?.name}`} open={historyDrawerOpen} onClose={() => setHistoryDrawerOpen(false)} width={500}>
        {selectedWorkflow && projectId && (
          <ExecutionHistory
            projectId={projectId}
            workflowId={selectedWorkflow.id}
            onCompare={handleCompare}
            onViewLog={setLogViewerExecutionId}
          />
        )}
      </Drawer>

      {compareData && projectId && selectedWorkflow && (
        <CompareView
          projectId={projectId}
          workflowId={selectedWorkflow.id}
          executionA={compareData.a}
          executionB={compareData.b}
          onClose={() => setCompareData(null)}
        />
      )}

      {logViewerExecutionId && (
        <ExecutionLogViewer
          executionId={logViewerExecutionId}
          onClose={() => setLogViewerExecutionId(null)}
        />
      )}

      {/* Create Workflow Modal */}
      <Modal
        title="创建工作流"
        open={createModalOpen}
        onCancel={() => setCreateModalOpen(false)}
        footer={null}
        width={400}
      >
        <Space direction="vertical" style={{ width: '100%' }}>
          <Button block size="large" icon={<PlusOutlined />} onClick={() => { setCreateModalOpen(false); setSelectedWorkflow(null); setCanvasMode('edit'); }}>
            从空白创建
          </Button>
          <Button block size="large" icon={<FileTextOutlined />} onClick={() => { setCreateModalOpen(false); setTemplateModalOpen(true); }}>
            从模板创建
          </Button>
        </Space>
      </Modal>

      {/* Templates Modal */}
      <Modal
        title="选择模板"
        open={templateModalOpen}
        onCancel={() => setTemplateModalOpen(false)}
        footer={null}
        width={700}
      >
        {templatesQuery.isLoading ? (
          <div style={{ textAlign: 'center', padding: 40 }}>加载中...</div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
            {templatesQuery.data?.map((template) => (
              <Card
                key={template.id}
                hoverable
                onClick={() => createFromTemplateMutation.mutate({ templateId: template.id })}
                style={{ borderRadius: 8 }}
              >
                <Card.Meta
                  title={template.name}
                  description={<><Text type="secondary">{template.description || '无描述'}</Text><div style={{ marginTop: 8 }}><Tag>{template.nodes.length} 节点</Tag></div></>}
                />
              </Card>
            ))}
          </div>
        )}
      </Modal>

      {/* Import Modal */}
      <Modal
        title="导入工作流"
        open={importModalOpen}
        onCancel={() => setImportModalOpen(false)}
        footer={null}
        width={500}
      >
        <Upload
          accept=".json"
          beforeUpload={(file) => {
            const reader = new FileReader();
            reader.onload = (e) => {
              try {
                const json = JSON.parse(e.target?.result as string);
                importMutation.mutate({ name: '', workflowJson: json.workflow || json });
              } catch {
                message.error('无效的JSON文件');
              }
            };
            reader.readAsText(file);
            return false;
          }}
        >
          <Button icon={<UploadOutlined />}>点击上传JSON文件</Button>
        </Upload>
      </Modal>

      {/* Export Modal */}
      <Modal
        title="导出工作流"
        open={exportModalOpen}
        onCancel={() => { setExportModalOpen(false); setSelectedWorkflowForExport(null); }}
        footer={null}
        width={500}
      >
        {selectedWorkflowForExport && (
          <div>
            <Alert type="info" message={`将导出工作流: ${selectedWorkflowForExport.name}`} style={{ marginBottom: 16 }} />
            <Button
              block
              type="primary"
              icon={<DownloadOutlined />}
              onClick={async () => {
                const data = await exportWorkflow(projectId!, selectedWorkflowForExport.id);
                const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `${selectedWorkflowForExport.name}.json`;
                a.click();
                URL.revokeObjectURL(url);
              }}
            >
              下载JSON文件
            </Button>
          </div>
        )}
      </Modal>

      {/* Stats Modal */}
      <Modal
        title={`统计: ${selectedWorkflowForExport?.name}`}
        open={statsModalOpen}
        onCancel={() => { setStatsModalOpen(false); setSelectedWorkflowForExport(null); }}
        footer={null}
        width={600}
      >
        {statsQuery.isLoading ? (
          <div style={{ textAlign: 'center', padding: 40 }}>加载中...</div>
        ) : statsQuery.data ? (
          <Row gutter={16}>
            <Col span={8}>
              <Card>
                <Statistic title="总执行次数" value={statsQuery.data.total_executions} />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="成功率"
                  value={statsQuery.data.success_rate}
                  suffix="%"
                  prefix={<CheckCircleFilled style={{ color: '#52c41a' }} />}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic
                  title="平均耗时"
                  value={statsQuery.data.avg_duration}
                  suffix="秒"
                  prefix={<ClockCircleOutlined />}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic title="成功次数" value={statsQuery.data.success_count} valueStyle={{ color: '#52c41a' }} />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic title="失败次数" value={statsQuery.data.failure_count} valueStyle={{ color: '#f5222d' }} />
              </Card>
            </Col>
            <Col span={8}>
              <Card>
                <Statistic title="最快耗时" value={statsQuery.data.min_duration} suffix="秒" />
              </Card>
            </Col>
          </Row>
        ) : (
          <Empty description="暂无执行数据" />
        )}
      </Modal>
    </div>
  );
}
