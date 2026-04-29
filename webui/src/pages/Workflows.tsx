import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Result, Button } from 'antd';

/**
 * Workflows page - redirects to projects since workflows are now project-scoped.
 * @deprecated Use /projects/:projectId/workflows instead.
 */
export default function Workflows() {
  const navigate = useNavigate();

  useEffect(() => {
    // Redirect to projects page
    navigate('/projects', { replace: true });
  }, [navigate]);

  return (
    <Result
      status="info"
      title="工作流已迁移"
      subTitle="工作流现在需要在项目下管理，请前往项目管理页面。"
      extra={
        <Button type="primary" onClick={() => navigate('/projects')}>
          前往项目管理
        </Button>
      }
    />
  );
}
