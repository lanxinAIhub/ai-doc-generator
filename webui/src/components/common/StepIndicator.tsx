import { Steps } from 'antd';

const STEP_LABELS = [
  '需求分析',
  '技术调研',
  'PRD 生成',
  '技术设计',
  '文档生成',
];

interface Props {
  current: number;    // 0-indexed
  status: string;     // pending | running | completed | failed
}

export default function StepIndicator({ current, status }: Props) {
  const antStatus = status === 'failed' ? 'error' : status === 'completed' ? 'finish' : 'process';

  return (
    <Steps
      current={current}
      status={antStatus}
      items={STEP_LABELS.map((label) => ({ title: label }))}
      style={{ marginTop: 24, marginBottom: 24 }}
    />
  );
}
