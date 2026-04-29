import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Typography, Spin, Alert, Button, Space } from 'antd';
import { CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';
import { useTaskPolling } from '../hooks/useTaskPolling';
import StepIndicator from '../components/common/StepIndicator';
import StatusTag from '../components/common/StatusTag';

const { Title, Text } = Typography;

export default function GenerationProgress() {
  const { taskId } = useParams<{ taskId: string }>();
  const navigate = useNavigate();
  const { data: task, isLoading, error } = useTaskPolling(taskId!);

  useEffect(() => {
    if (task?.status === 'completed') {
      const timer = setTimeout(() => {
        navigate(`/documents/${taskId}`);
      }, 1500);
      return () => clearTimeout(timer);
    }
  }, [task?.status, taskId, navigate]);

  if (isLoading) {
    return (
      <div style={{ textAlign: 'center', paddingTop: 100 }}>
        <Spin size="large" />
      </div>
    );
  }

  if (error) {
    return (
      <Alert
        type="error"
        message="加载任务失败"
        description={(error as Error).message}
        showIcon
      />
    );
  }

  if (!task) {
    return <Alert type="warning" message="任务不存在" showIcon />;
  }

  const currentStep = Math.max(0, task.step - 1);

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      <Title level={2}>文档生成中</Title>

      <Card>
        <Space direction="vertical" size="middle" style={{ width: '100%' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Text>任务 ID: <Text code>{task.task_id}</Text></Text>
            <StatusTag status={task.status} />
          </div>

          <StepIndicator current={currentStep} status={task.status} />

          {task.status === 'running' && (
            <div style={{ textAlign: 'center' }}>
              <Spin />
              <Text style={{ marginLeft: 12 }}>{task.progress || '准备中...'}</Text>
            </div>
          )}

          {task.status === 'completed' && (
            <Alert
              type="success"
              message="文档生成完成！"
              description="正在跳转到文档查看页面..."
              icon={<CheckCircleOutlined />}
              showIcon
            />
          )}

          {task.status === 'failed' && (
            <>
              <Alert
                type="error"
                message="生成失败"
                description={task.error || '未知错误'}
                icon={<CloseCircleOutlined />}
                showIcon
              />
              <Space>
                <Button onClick={() => navigate('/')}>返回首页</Button>
                <Button type="primary" onClick={() => window.location.reload()}>
                  重试
                </Button>
              </Space>
            </>
          )}
        </Space>
      </Card>
    </div>
  );
}
