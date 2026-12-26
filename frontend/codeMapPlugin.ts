import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Plugin } from 'vite';
import { CODE_MAP, type CodeSpot, type CodeTopic } from './src/constants/codeMap.ts';

/** Dò dòng chứa `anchor` và lấy vài dòng code thật. `count` khác 1 nghĩa là anchor mất hoặc trùng. */
export function resolveSpot(root: string, spot: CodeSpot) {
  const path = resolve(root, spot.file);
  if (!existsSync(path)) return { count: 0, line: null, snippet: '' };
  const lines = readFileSync(path, 'utf-8').split(/\r?\n/);
  const hits = lines.flatMap((text, i) => (text.includes(spot.anchor) ? [i] : []));
  if (hits.length === 0) return { count: 0, line: null, snippet: '' };
  const picked = lines.slice(hits[0], hits[0] + (spot.lines ?? 1));
  const indent = Math.min(...picked.filter((l) => l.trim()).map((l) => l.length - l.trimStart().length));
  return { count: hits.length, line: hits[0] + 1, snippet: picked.map((l) => l.slice(indent)).join('\n') };
}

/**
 * Trả vị trí code cho nút "Mã nguồn": GET /__code-map/<chủ đề>. File được đọc lại ở mỗi lần gọi nên số dòng luôn mới.
 * Chỉ có khi chạy `vite` (dev); bản build không có đường dẫn này nên không lộ mã nguồn.
 */
export function codeMapPlugin(): Plugin {
  return {
    name: 'smartlap-code-map',
    apply: 'serve',
    configureServer(server) {
      const root = resolve(server.config.root, '..');
      server.middlewares.use('/__code-map', (req, res) => {
        const key = (req.url ?? '').split('?')[0].slice(1);
        const topic = Object.hasOwn(CODE_MAP, key) ? (CODE_MAP as Record<string, CodeTopic>)[key] : null;
        res.setHeader('Content-Type', 'application/json; charset=utf-8');
        res.setHeader('Cache-Control', 'no-store');
        try {
          if (!topic) {
            res.statusCode = 404;
            res.end(JSON.stringify({ error: 'Không có chủ đề này' }));
            return;
          }
          const spots = topic.spots.map((s) => {
            const { line, snippet } = resolveSpot(root, s);
            return { layer: s.layer, what: s.what, file: s.file, line, snippet, absPath: resolve(root, s.file).replace(/\\/g, '/') };
          });
          res.end(JSON.stringify({ spots }));
        } catch (err) {
          res.statusCode = 500;
          res.end(JSON.stringify({ error: err instanceof Error ? err.message : String(err) }));
        }
      });
    },
  };
}
