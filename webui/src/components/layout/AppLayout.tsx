import { Layout } from 'antd';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import Header from './Header';

const { Sider, Content } = Layout;

interface Props {
  isDark: boolean;
  onToggleTheme: (dark: boolean) => void;
}

export default function AppLayout({ isDark, onToggleTheme }: Props) {
  return (
    <Layout style={{ height: '100vh' }}>
      <Sider width={200} theme={isDark ? 'dark' : 'light'}>
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderBottom: '1px solid',
            borderColor: isDark ? '#303030' : '#f0f0f0',
          }}
        >
          <span style={{ fontWeight: 'bold', fontSize: 16, color: isDark ? '#fff' : '#000' }}>
            AI DocGen
          </span>
        </div>
        <Sidebar />
      </Sider>
      <Layout>
        <Header isDark={isDark} onToggleTheme={onToggleTheme} />
        <Content
          style={{
            padding: 24,
            margin: 0,
            minHeight: 280,
            overflow: 'auto',
            background: isDark ? '#141414' : '#fff',
          }}
        >
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
