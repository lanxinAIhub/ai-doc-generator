import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  Table,
  Button,
  Space,
  Typography,
  Card,
  Alert,
} from 'antd';
import {
  FileTextOutlined,
  EyeOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { listTasks } from '../api/generation';
import StatusTag from '../components/common/StatusTag';

const { Title, Text } = Typography;

export default function TaskHistory() {
  const navigate = useNavigate();

  const tasksQuery = useQuery({
    queryKey: ['task-list'],
    queryFn: listTasks,
    refetchInterval: 10000,
  });

  const columns = [
    {
      title: '项目名称',
      dataIndex: 'project_name',
      key: 'project_name',
      render: (v: string) => v || '-',
    },
    {
      title: '版本',
      dataIndex: 'version',
      key: 'version',
      render: (v: number) => (v > 0 ? `V${v}` : '-'),
    },
    {
      title: '模型',
      dataIndex: 'model',
      key: 'model',
      render: (v: string) => v || '-',
    },
    {
      title: '任务 ID',
      dataIndex: 'task_id',
      key: 'task_id',
      render: (id: string) => <Text code>{id}</Text>,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => <StatusTag status={status} />,
    },
    {
      title: '进度',
      dataIndex: 'progress',
      key: 'progress',
      render: (v: string) => v || '-',
    },
    {
      title: '步骤',
      key: 'step',
      render: (_: unknown, r: { step: number; total_steps: number }) =>
        r.total_steps > 0 ? `${r.step} / ${r.total_steps}` : '-',
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (v: string) => {
        if (!v) return '-';
        try {
          return new Date(v).toLocaleString('zh-CN');
        } catch {
          return v;
        }
      },
    },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: { task_id: string; status: string; project_id: string; version: number }) => (
        <Space>
          {record.status === 'running' && (
            <Button
              size="small"
              icon={<EyeOutlined />}
              onClick={() => navigate(`/progress/${record.task_id}`)}
            >
              查看进度
            </Button>
          )}
          {record.status === 'completed' && (
            <Button
              size="small"
              type="primary"
              icon={<FileTextOutlined />}
              onClick={() => {
                if (record.project_id && record.version > 0) {
                  navigate(`/documents/${record.project_id}/${record.version}`);
                } else {
                  navigate(`/documents/${record.task_id}`);
                }
              }}
            >
              查看文档
            </Button>
          )}
        </Space>
      ),
    },
  ];

  // Reverse order: newest first
  const tasks = [...(tasksQuery.data?.tasks || [])].reverse();

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={2}>任务历史</Title>
        <Button
          icon={<ReloadOutlined />}
          onClick={() => tasksQuery.refetch()}
          loading={tasksQuery.isFetching}
        >
          刷新
        </Button>
      </div>

      {tasksQuery.error && (
        <Alert
          type="error"
          message="加载失败"
          description={(tasksQuery.error as Error).message}
          showIcon
          style={{ marginBottom: 16 }}
        />
      )}

      <Card>
        <Table
          dataSource={tasks}
          columns={columns}
          rowKey="task_id"
          pagination={{ pageSize: 10 }}
          loading={tasksQuery.isLoading}
          locale={{ emptyText: '暂无任务，去首页创建一个吧' }}
        />
      </Card>
    </div>
  );
}
