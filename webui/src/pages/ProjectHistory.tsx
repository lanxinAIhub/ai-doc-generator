import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  Card,
  Typography,
  Breadcrumb,
  Tag,
  Table,
  Space,
  Button,
} from 'antd';
import {
  HomeOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons';
import { getProject, listProjectVersions, type ProjectVersionResponse } from '../api/projects';

const { Title, Text } = Typography;

export default function ProjectHistory() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();

  const projectQuery = useQuery({
    queryKey: ['project', projectId],
    queryFn: () => getProject(projectId!),
    enabled: !!projectId,
  });

  const versionsQuery = useQuery({
    queryKey: ['project-versions', projectId],
    queryFn: () => listProjectVersions(projectId!),
    enabled: !!projectId,
  });

  const getStatusIcon = (success: boolean) => {
    if (success) return <CheckCircleOutlined style={{ color: '#52c41a' }} />;
    return <CloseCircleOutlined style={{ color: '#f5222d' }} />;
  };

  const columns = [
    {
      title: '版本',
      dataIndex: 'version',
      key: 'version',
      render: (version: number) => <Tag color="blue">V{version}</Tag>,
    },
    {
      title: '状态',
      dataIndex: 'success',
      key: 'success',
      render: (success: boolean) => getStatusIcon(success),
    },
    {
      title: '模式',
      dataIndex: 'mode',
      key: 'mode',
      render: (mode: string) => (
        <Tag color={mode === 'incremental' ? 'orange' : 'blue'}>
          {mode === 'incremental' ? '增量更新' : '全新生成'}
        </Tag>
      ),
    },
    {
      title: '想法',
      dataIndex: 'idea',
      key: 'idea',
      ellipsis: true,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (createdAt: string) => new Date(createdAt).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: ProjectVersionResponse) => (
        <Space>
          <Button size="small" onClick={() => navigate(`/documents/${projectId}/${record.version}`)}>
            查看文档
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      <Breadcrumb
        items={[
          { title: <a onClick={() => navigate('/projects')}>项目管理</a> },
          { title: projectQuery.data?.name || '加载中...' },
          { title: '版本历史' },
        ]}
        style={{ marginBottom: 16 }}
      />

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>
          {projectQuery.data?.name || '项目'} - 版本历史
        </Title>
      </div>

      <Card>
        <Table
          dataSource={versionsQuery.data || []}
          columns={columns}
          rowKey="version"
          loading={versionsQuery.isLoading}
          pagination={{ pageSize: 10 }}
        />
      </Card>
    </div>
  );
}
