import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Card,
  Button,
  Space,
  Typography,
  Modal,
  Form,
  Input,
  message,
  Popconfirm,
  Empty,
  Tag,
  List,
} from 'antd';
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  ProjectOutlined,
  FileTextOutlined,
  HistoryOutlined,
} from '@ant-design/icons';
import {
  listProjects,
  createProject,
  updateProject,
  deleteProject,
  type ProjectResponse,
} from '../api/projects';

const { Title, Text } = Typography;
const { TextArea } = Input;

export default function Projects() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [selectedProject, setSelectedProject] = useState<ProjectResponse | null>(null);
  const [createForm] = Form.useForm();
  const [editForm] = Form.useForm();

  const projectsQuery = useQuery({
    queryKey: ['projects'],
    queryFn: listProjects,
  });

  const createMutation = useMutation({
    mutationFn: createProject,
    onSuccess: (data) => {
      message.success('项目创建成功');
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      setCreateModalOpen(false);
      createForm.resetFields();
      // Navigate to the project's workflows
      navigate(`/projects/${data.id}/workflows`);
    },
    onError: (err: Error) => message.error(`创建失败: ${err.message}`),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: { name?: string; description?: string } }) =>
      updateProject(id, data),
    onSuccess: () => {
      message.success('项目已更新');
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      setEditModalOpen(false);
    },
    onError: (err: Error) => message.error(`更新失败: ${err.message}`),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteProject,
    onSuccess: () => {
      message.success('项目已删除');
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
    onError: (err: Error) => message.error(`删除失败: ${err.message}`),
  });

  const openEdit = (project: ProjectResponse) => {
    setSelectedProject(project);
    editForm.setFieldsValue({
      name: project.name,
      description: project.description,
    });
    setEditModalOpen(true);
  };

  const handleCreate = () => {
    const values = createForm.getFieldsValue();
    createMutation.mutate({
      name: values.name,
      description: values.description || '',
    });
  };

  const handleUpdate = () => {
    if (!selectedProject) return;
    const values = editForm.getFieldsValue();
    updateMutation.mutate({
      id: selectedProject.id,
      data: {
        name: values.name,
        description: values.description,
      },
    });
  };

  return (
    <div style={{ padding: 24 }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 24,
        }}
      >
        <Title level={2} style={{ margin: 0 }}>
          <ProjectOutlined /> 项目管理
        </Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateModalOpen(true)}>
          创建项目
        </Button>
      </div>

      {projectsQuery.isLoading ? (
        <Card loading />
      ) : projectsQuery.data && projectsQuery.data.length > 0 ? (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
            gap: 16,
          }}
        >
          {projectsQuery.data.map((project) => (
            <Card
              key={project.id}
              hoverable
              onClick={() => navigate(`/projects/${project.id}/workflows`)}
              actions={[
                <Button
                  key="workflows"
                  type="text"
                  icon={<FileTextOutlined />}
                  onClick={(e) => {
                    e.stopPropagation();
                    navigate(`/projects/${project.id}/workflows`);
                  }}
                >
                  工作流
                </Button>,
                <Button
                  key="history"
                  type="text"
                  icon={<HistoryOutlined />}
                  onClick={(e) => {
                    e.stopPropagation();
                    navigate(`/projects/${project.id}/history`);
                  }}
                >
                  历史
                </Button>,
                <EditOutlined
                  key="edit"
                  onClick={(e) => {
                    e.stopPropagation();
                    openEdit(project);
                  }}
                />,
                <Popconfirm
                  key="delete"
                  title="确认删除此项目？"
                  description="删除后将无法恢复"
                  onConfirm={(e) => {
                    e?.stopPropagation();
                    deleteMutation.mutate(project.id);
                  }}
                  onCancel={(e) => e?.stopPropagation()}
                >
                  <DeleteOutlined
                    onClick={(e) => e.stopPropagation()}
                    style={{ color: '#ff4d4f' }}
                  />
                </Popconfirm>,
              ]}
            >
              <Card.Meta
                title={project.name}
                description={
                  <div>
                    <Text type="secondary">{project.description || '无描述'}</Text>
                    <div style={{ marginTop: 8 }}>
                      <Tag color="blue">V{project.current_version || 0}</Tag>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        {new Date(project.created_at).toLocaleDateString('zh-CN')}
                      </Text>
                    </div>
                  </div>
                }
              />
            </Card>
          ))}
        </div>
      ) : (
        <Empty description="暂无项目，点击创建开始" />
      )}

      {/* Create Modal */}
      <Modal
        title="创建项目"
        open={createModalOpen}
        onCancel={() => {
          createForm.resetFields();
          setCreateModalOpen(false);
        }}
        onOk={handleCreate}
        confirmLoading={createMutation.isPending}
      >
        <Form form={createForm} layout="vertical">
          <Form.Item name="name" label="项目名称" rules={[{ required: true }]}>
            <Input placeholder="例如：电商平台文档" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <TextArea rows={3} placeholder="项目描述..." />
          </Form.Item>
        </Form>
      </Modal>

      {/* Edit Modal */}
      <Modal
        title={`编辑项目: ${selectedProject?.name}`}
        open={editModalOpen}
        onCancel={() => setEditModalOpen(false)}
        onOk={handleUpdate}
        confirmLoading={updateMutation.isPending}
      >
        <Form form={editForm} layout="vertical">
          <Form.Item name="name" label="项目名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <TextArea rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
