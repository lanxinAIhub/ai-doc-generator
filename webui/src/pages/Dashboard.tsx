import { useNavigate } from 'react-router-dom';
import {
  Card,
  Button,
  Typography,
  Row,
  Col,
  Space,
  Divider,
} from 'antd';
import {
  RocketOutlined,
  ProjectOutlined,
  AimOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';

const { Title, Text, Paragraph } = Typography;

export default function Dashboard() {
  const navigate = useNavigate();

  return (
    <div style={{ maxWidth: 900, margin: '0 auto' }}>
      {/* Hero Section */}
      <Card
        style={{
          marginBottom: 24,
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          border: 'none',
        }}
        styles={{ body: { padding: '48px 40px' } }}
      >
        <div style={{ textAlign: 'center' }}>
          <Title level={1} style={{ color: '#fff', marginBottom: 8, fontSize: 36 }}>
            AI 文档生成系统
          </Title>
          <Paragraph
            style={{ color: 'rgba(255,255,255,0.85)', fontSize: 16, marginBottom: 24 }}
          >
            基于 LLM 多 Agent 流水线，自动生成完整的产品与技术文档集
          </Paragraph>
          <Space size="middle">
            <Button
              type="primary"
              size="large"
              icon={<ProjectOutlined />}
              onClick={() => navigate('/projects')}
              style={{ background: '#fff', color: '#667eea', borderColor: '#fff' }}
            >
              进入项目管理
            </Button>
            <Button
              size="large"
              ghost
              icon={<AimOutlined />}
              onClick={() => navigate('/prompts')}
              style={{ color: '#fff', borderColor: 'rgba(255,255,255,0.6)' }}
            >
              提示词管理
            </Button>
          </Space>
        </div>
      </Card>

      {/* Feature Cards */}
      <Row gutter={[16, 16]}>
        <Col span={8}>
          <Card hoverable style={{ height: '100%' }} styles={{ body: { padding: 24 } }}>
            <RocketOutlined style={{ fontSize: 32, color: '#667eea', marginBottom: 12 }} />
            <Title level={4} style={{ marginBottom: 8 }}>一键生成</Title>
            <Text type="secondary">
              输入一句产品想法，AI 自动完成需求分析、技术调研、PRD、FSD、HLD、LLD 全套文档
            </Text>
          </Card>
        </Col>
        <Col span={8}>
          <Card hoverable style={{ height: '100%' }} styles={{ body: { padding: 24 } }}>
            <AimOutlined style={{ fontSize: 32, color: '#764ba2', marginBottom: 12 }} />
            <Title level={4} style={{ marginBottom: 8 }}>提示词管理</Title>
            <Text type="secondary">
              支持查看、编辑、AI 优化各 Agent 的提示词模板，适配不同模型
            </Text>
          </Card>
        </Col>
        <Col span={8}>
          <Card hoverable style={{ height: '100%' }} styles={{ body: { padding: 24 } }}>
            <ProjectOutlined style={{ fontSize: 32, color: '#52c41a', marginBottom: 12 }} />
            <Title level={4} style={{ marginBottom: 8 }}>项目管理</Title>
            <Text type="secondary">
              创建项目，生成多个版本，支持版本对比和历史追溯
            </Text>
          </Card>
        </Col>
        <Col span={8}>
          <Card hoverable style={{ height: '100%' }} styles={{ body: { padding: 24 } }}>
            <FileTextOutlined style={{ fontSize: 32, color: '#fa8c16', marginBottom: 12 }} />
            <Title level={4} style={{ marginBottom: 8 }}>多格式输出</Title>
            <Text type="secondary">
              支持 Markdown、PDF、HTML 多种文档格式导出
            </Text>
          </Card>
        </Col>
        <Col span={8}>
          <Card hoverable style={{ height: '100%' }} styles={{ body: { padding: 24 } }}>
            <DatabaseOutlined style={{ fontSize: 32, color: '#1890ff', marginBottom: 12 }} />
            <Title level={4} style={{ marginBottom: 8 }}>知识库增强</Title>
            <Text type="secondary">
              可指定知识库分类，RAG 检索相关上下文补充到提示词
            </Text>
          </Card>
        </Col>
        <Col span={8}>
          <Card hoverable style={{ height: '100%' }} styles={{ body: { padding: 24 } }}>
            <ThunderboltOutlined style={{ fontSize: 32, color: '#f5222d', marginBottom: 12 }} />
            <Title level={4} style={{ marginBottom: 8 }}>版本对比</Title>
            <Text type="secondary">
              任意两个版本之间逐行 diff，直观展示变更内容
            </Text>
          </Card>
        </Col>
      </Row>

      <Divider style={{ margin: '32px 0' }} />

      {/* Architecture Section */}
      <Card>
        <Title level={4}>系统架构</Title>
        <Paragraph type="secondary">
          系统采用 LLM Agent 流水线架构，5 个 Agent 串行协作：
        </Paragraph>
        <Row gutter={16}>
          {[
            { name: '需求分析', agent: 'requirement_analyzer', desc: '理解产品想法，输出 URS' },
            { name: 'PRD 生成', agent: 'prd_generator', desc: '产品需求文档' },
            { name: '技术调研', agent: 'research_agent', desc: '功能规格说明 FSD' },
            { name: '技术设计', agent: 'tech_design_agent', desc: '概要设计 HLD' },
            { name: '详细设计', agent: 'docs_agent', desc: '详细设计 LLD' },
          ].map((item) => (
            <Col span={8} key={item.agent}>
              <Card size="small" style={{ textAlign: 'center' }}>
                <Text strong>{item.name}</Text>
                <br />
                <Text type="secondary" style={{ fontSize: 12 }}>{item.desc}</Text>
              </Card>
            </Col>
          ))}
        </Row>
      </Card>
    </div>
  );
}
