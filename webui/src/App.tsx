import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ConfigProvider, theme as antTheme } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import AppLayout from './components/layout/AppLayout';
import Dashboard from './pages/Dashboard';
import GenerationProgress from './pages/GenerationProgress';
import DocumentViewer from './pages/DocumentViewer';
import KnowledgeBase from './pages/KnowledgeBase';
import Settings from './pages/Settings';
import TaskHistory from './pages/TaskHistory';
import Prompts from './pages/Prompts';
import Workflows from './pages/Workflows';
import WorkflowNodes from './pages/WorkflowNodes';
import Projects from './pages/Projects';
import ProjectWorkflows from './pages/ProjectWorkflows';
import ProjectHistory from './pages/ProjectHistory';

export default function App() {
  const [isDark, setIsDark] = useState(() => {
    return localStorage.getItem('theme') === 'dark';
  });

  useEffect(() => {
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
  }, [isDark]);

  const themeConfig = {
    algorithm: isDark ? antTheme.darkAlgorithm : antTheme.defaultAlgorithm,
    token: {
      colorPrimary: '#1677ff',
      borderRadius: 6,
    },
  };

  return (
    <ConfigProvider theme={themeConfig} locale={zhCN}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout isDark={isDark} onToggleTheme={setIsDark} />}>
            <Route index element={<Dashboard />} />
            <Route path="progress/:taskId" element={<GenerationProgress />} />
            <Route path="documents/:projectId/:version" element={<DocumentViewer />} />
            <Route path="documents/:taskId" element={<DocumentViewer />} />
            <Route path="knowledge" element={<KnowledgeBase />} />
            <Route path="settings" element={<Settings />} />
            <Route path="history" element={<TaskHistory />} />
            <Route path="workflows" element={<Workflows />} />
            <Route path="workflow-nodes" element={<WorkflowNodes />} />
            <Route path="prompts" element={<Prompts />} />
            <Route path="projects" element={<Projects />} />
            <Route path="projects/:projectId/workflows" element={<ProjectWorkflows />} />
            <Route path="projects/:projectId/history" element={<ProjectHistory />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}
