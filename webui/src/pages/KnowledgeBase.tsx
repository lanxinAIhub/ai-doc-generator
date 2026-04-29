import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Card,
  Table,
  Button,
  Input,
  Select,
  Space,
  Typography,
  Statistic,
  Row,
  Col,
  Popconfirm,
  message,
  Spin,
  Alert,
} from 'antd';
import { DeleteOutlined, PlusOutlined, ReloadOutlined, DatabaseOutlined } from '@ant-design/icons';
import {
  listSources,
  getKnowledgeStats,
  deleteSource,
  ingestSource,
} from '../api/knowledge';

const { Title, Text } = Typography;

const SOURCE_TYPE_OPTIONS = [
  { value: 'local', label: '本地目录' },
  { value: 'git', label: 'Git 仓库' },
];

export default function KnowledgeBase() {
  const queryClient = useQueryClient();
  const [sourceType, setSourceType] = useState('local');
  const [sourcePath, setSourcePath] = useState('');

  const statsQuery = useQuery({
    queryKey: ['knowledge-stats'],
    queryFn: getKnowledgeStats,
  });

  const sourcesQuery = useQuery({
    queryKey: ['knowledge-sources'],
    queryFn: listSources,
  });

  const deleteMutation = useMutation({
    mutationFn: deleteSource,
    onSuccess: (data) => {
      message.success(`已删除数据源，剩余 ${data.remaining} 个 chunk`);
      queryClient.invalidateQueries({ queryKey: ['knowledge-sources'] });
      queryClient.invalidateQueries({ queryKey: ['knowledge-stats'] });
    },
    onError: (err: Error) => {
      message.error(`删除失败: ${err.message}`);
    },
  });

  const ingestMutation = useMutation({
    mutationFn: () => ingestSource({ source: sourcePath, type: sourceType }),
    onSuccess: (data) => {
      message.success(`导入完成: ${data.chunks_ingested} 个 chunk`);
      setSourcePath('');
      queryClient.invalidateQueries({ queryKey: ['knowledge-sources'] });
      queryClient.invalidateQueries({ queryKey: ['knowledge-stats'] });
    },
    onError: (err: Error) => {
      message.error(`导入失败: ${err.message}`);
    },
  });

  const columns = [
    { title: '名称', dataIndex: 'name', key: 'name' },
    { title: '类型', dataIndex: 'type', key: 'type', render: (t: string) => <Text code>{t}</Text> },
    { title: '路径', dataIndex: 'path', key: 'path', render: (v: string) => v || '-' },
    { title: 'URL', dataIndex: 'url', key: 'url', render: (v: string) => v || '-' },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: { name: string }) => (
        <Popconfirm
          title="确定删除此数据源？"
          onConfirm={() => deleteMutation.mutate(record.name)}
        >
          <Button size="small" danger icon={<DeleteOutlined />}>删除</Button>
        </Popconfirm>
      ),
    },
  ];

  return (
    <div style={{ maxWidth: 900 }}>
      <Title level={2}>知识库管理</Title>

      {/* Stats */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="知识库总 Chunk 数"
              value={statsQuery.data?.total_chunks ?? '-'}
              prefix={<DatabaseOutlined />}
              loading={statsQuery.isLoading}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="数据源数量"
              value={sourcesQuery.data?.length ?? '-'}
              loading={sourcesQuery.isLoading}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="集合名称"
              value={statsQuery.data?.collection ?? '-'}
              loading={statsQuery.isLoading}
            />
          </Card>
        </Col>
      </Row>

      {/* Sources table */}
      <Card
        title="已配置数据源"
        extra={
          <Button icon={<ReloadOutlined />} onClick={() => sourcesQuery.refetch()} size="small">
            刷新
          </Button>
        }
        style={{ marginBottom: 24 }}
      >
        {sourcesQuery.error && (
          <Alert type="error" message="加载失败" description={(sourcesQuery.error as Error).message} showIcon />
        )}
        <Table
          dataSource={sourcesQuery.data || []}
          columns={columns}
          rowKey="name"
          pagination={false}
          loading={sourcesQuery.isLoading}
          locale={{ emptyText: '暂无数据源，请添加' }}
        />
      </Card>

      {/* Add source form */}
      <Card title="添加数据源">
        <Space>
          <Select
            value={sourceType}
            options={SOURCE_TYPE_OPTIONS}
            onChange={setSourceType}
            style={{ width: 120 }}
          />
          <Input
            placeholder={sourceType === 'local' ? '本地目录路径，如 ./docs' : 'Git 仓库 URL'}
            value={sourcePath}
            onChange={(e) => setSourcePath(e.target.value)}
            style={{ width: 400 }}
          />
          <Button
            type="primary"
            icon={<PlusOutlined />}
            loading={ingestMutation.isPending}
            disabled={!sourcePath.trim()}
            onClick={() => ingestMutation.mutate()}
          >
            导入
          </Button>
        </Space>
      </Card>
    </div>
  );
}
