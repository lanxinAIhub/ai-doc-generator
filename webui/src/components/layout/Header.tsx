import { Layout, Switch, Space, Typography } from 'antd';
import { BulbOutlined, BulbFilled } from '@ant-design/icons';

const { Header: AntHeader } = Layout;
const { Text } = Typography;

interface Props {
  isDark: boolean;
  onToggleTheme: (dark: boolean) => void;
}

export default function Header({ isDark, onToggleTheme }: Props) {
  return (
    <AntHeader
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        background: isDark ? '#141414' : '#fff',
        padding: '0 24px',
        borderBottom: '1px solid #f0f0f0',
      }}
    >
      <Text strong style={{ fontSize: 18 }}>
        AI Doc Generator
      </Text>
      <Space>
        <Text type="secondary" style={{ fontSize: 12 }}>v0.1.0</Text>
        <Switch
          checkedChildren={<BulbFilled />}
          unCheckedChildren={<BulbOutlined />}
          checked={isDark}
          onChange={onToggleTheme}
        />
      </Space>
    </AntHeader>
  );
}
