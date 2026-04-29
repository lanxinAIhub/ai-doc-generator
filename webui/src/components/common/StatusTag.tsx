import { Tag } from 'antd';

const statusMap: Record<string, { color: string; label: string }> = {
  pending: { color: 'default', label: '等待中' },
  running: { color: 'processing', label: '运行中' },
  completed: { color: 'success', label: '已完成' },
  failed: { color: 'error', label: '失败' },
};

export default function StatusTag({ status }: { status: string }) {
  const info = statusMap[status] || { color: 'default', label: status };
  return <Tag color={info.color}>{info.label}</Tag>;
}
