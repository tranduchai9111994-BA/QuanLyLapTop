#!/usr/bin/env node
/** Kiểm tra mỗi `anchor` trong src/constants/codeMap.ts còn tồn tại và chỉ xuất hiện một lần. Chạy: npm run check:code-map */
import { join } from 'node:path';
import { resolveSpot } from '../codeMapPlugin.ts';
import { CODE_MAP } from '../src/constants/codeMap.ts';

const root = join(import.meta.dirname, '..', '..');
const verbose = process.argv.includes('--list');
let bad = 0;
let total = 0;
for (const [key, topic] of Object.entries(CODE_MAP)) {
  for (const spot of topic.spots) {
    total++;
    const { count, line } = resolveSpot(root, spot);
    if (count !== 1) {
      bad++;
      console.error(`✗ ${key}: "${spot.anchor}" xuất hiện ${count} lần trong ${spot.file}`);
    } else if (verbose) console.log(`${key}\t${spot.file}:${line}\t${spot.what}`);
  }
}
if (bad) process.exit(1);
console.log(`✓ ${total} vị trí code đều tìm thấy đúng một chỗ.`);
