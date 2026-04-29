import { useNavigate, useLocation } from 'react-router-dom';
import { Menu } from 'antd';
import {
  HomeOutlined,
  FileTextOutlined,
  DatabaseOutlined,
  SettingOutlined,
  HistoryOutlined,
  AimOutlined,
  NodeIndexOutlined,
  ControlOutlined,
  ProjectOutlined,
} from '@ant-design/icons';
import type { MenuProps } from 'antd';

const items: MenuProps['items'] = [
  { key: '/', icon: <HomeOutlined />, label: '首页' },
  { key: '/projects', icon: <ProjectOutlined />, label: '项目管理' },
  { key: '/workflows', icon: <NodeIndexOutlined />, label: '工作流' },
  { key: '/workflow-nodes', icon: <ControlOutlined />, label: '节点配置' },
  { key: '/history', icon: <HistoryOutlined />, label: '任务历史' },
  { key: '/knowledge', icon: <DatabaseOutlined />, label: '知识库' },
  { key: '/prompts', icon: <AimOutlined />, label: '提示词管理' },
  { key: '/settings', icon: <SettingOutlined />, label: '配置' },
];

export default function Sidebar() {
  const navigate = useNavigate();
  const location = useLocation();

  // Determine selected key from current path
  const selectedKey = (() => {
    const path = location.pathname;
    if (path === '/') return '/';
    if (path.startsWith('/projects')) return '/projects';
    if (path.startsWith('/workflows')) return '/workflows';
    if (path.startsWith('/workflow-nodes')) return '/workflow-nodes';
    if (path.startsWith('/history')) return '/history';
    if (path.startsWith('/documents')) return '/history';
    if (path.startsWith('/knowledge')) return '/knowledge';
    if (path.startsWith('/prompts')) return '/prompts';
    if (path.startsWith('/settings')) return '/settings';
    return '/';
  })();

  return (
    <Menu
      mode="inline"
      selectedKeys={[selectedKey]}
      items={items}
      onClick={({ key }) => navigate(key)}
      style={{ height: '100%', borderRight: 0 }}
    />
  );
}
