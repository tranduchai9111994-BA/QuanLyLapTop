import { useState } from 'react';
import { Alert, Button, Popover, Spin, Tag, Typography } from 'antd';
import { CodeOutlined } from '@ant-design/icons';
import { CODE_MAP, type CodeLayer, type CodeTopicKey } from '../../constants/codeMap';
import { t } from '../../theme/tokens';

interface ResolvedSpot {
  layer: CodeLayer;
  what: string;
  file: string;
  line: number | null;
  snippet: string;
  absPath: string;
}

const LAYER_COLOR: Record<CodeLayer, string> = { 'Giao diện': 'blue', Backend: 'green', ML: 'purple' };

/**
 * Nút nhỏ "Mã nguồn" cạnh một bước giải thích: cho biết bước đó nằm ở file nào, dòng nào và mở thẳng trong VS Code.
 * Nội dung khai báo ở constants/codeMap.ts; số dòng do codeMapPlugin.ts dò lại mỗi lần mở. Chỉ hiện khi chạy dev.
 */
export function CodeHint({ topic }: { topic: CodeTopicKey }) {
  const [spots, setSpots] = useState<ResolvedSpot[] | null>(null);
  const [failed, setFailed] = useState(false);
  if (!import.meta.env.DEV) return null;
  const { title, tip } = CODE_MAP[topic];

  async function load() {
    setFailed(false);
    try {
      const res = await fetch(`/__code-map/${topic}`);
      if (!res.ok) throw new Error(String(res.status));
      setSpots((await res.json()).spots);
    } catch {
      setSpots(null);
      setFailed(true);
    }
  }

  const content = (
    <div style={{ width: 'min(620px, 84vw)', maxHeight: '60vh', overflowY: 'auto' }}>
      <div style={{ background: t.primary50, borderRadius: 8, padding: '6px 10px', marginBottom: 10 }}>
        <strong>Nơi đặt mã nguồn:</strong> {tip}
      </div>
      {failed && <Alert type="error" showIcon message="Chưa tải được vị trí mã nguồn. Vui lòng thử lại sau giây lát." />}
      {!spots && !failed && <Spin />}
      {spots?.map((s) => (
        <div key={s.what} style={{ borderTop: `1px solid ${t.border}`, padding: '8px 0' }}>
          <div>
            <Tag color={LAYER_COLOR[s.layer]}>{s.layer}</Tag>
            {s.what}
          </div>
          {s.line === null ? (
            <Typography.Text type="secondary">{s.file}: vị trí này vừa thay đổi, đang chờ cập nhật</Typography.Text>
          ) : (
            <>
              <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
                {/* Chép dạng "file:dòng" để dán vào ô Ctrl+P của VS Code */}
                <Typography.Text strong copyable={{ text: `${s.file}:${s.line}`, tooltips: ['Sao chép đường dẫn', 'Đã sao chép'] }}>
                  {s.file}:{s.line}
                </Typography.Text>
                <Button size="small" type="link" style={{ padding: 0 }} href={`vscode://file/${encodeURI(s.absPath).replace(/#/g, '%23')}:${s.line}`}>
                  Mở trong VS Code
                </Button>
              </div>
              <pre style={{ margin: '4px 0 0', padding: 8, background: t.bgSubtle, borderRadius: 6, fontSize: 12, overflowX: 'auto' }}>{s.snippet}</pre>
            </>
          )}
        </div>
      ))}
    </div>
  );

  return (
    <Popover title={title} content={content} trigger="click" placement="bottomLeft" onOpenChange={(open) => open && load()}>
      <Button size="small" type="text" icon={<CodeOutlined />} aria-label={`Xem vị trí mã nguồn: ${title}`} style={{ marginLeft: 6, color: t.textTertiary }}>
        Mã nguồn
      </Button>
    </Popover>
  );
}
