// Melody in Frame — "Show Your SYMPHONY Prelude Notes".
//
// This program's entry picture is entry.png, drawn by render.py and committed
// beside this file: a framed presentation of the entrant's Your Melody
// section — the eight notes on a treble staff, each numbered and named, the
// melody spelled out in one line, and the Melody No. (the Prelude Pass
// number) large beneath. The grader runs this program and judges the picture
// it finds at /output/entry.png, so the one job here is to hand those exact
// bytes over — after proving they can pass the gate.
//
// The audit below is written for this entry. It walks the PNG chunk by chunk
// and checks every chunk's CRC, so a file truncated or corrupted in transit
// is caught here with a plain-language reason instead of scoring a silent 0
// at the sealed gate. It also holds the picture to the gate's own limits:
// a whole PNG, at most 1 MiB, at most 1024 by 1024 pixels.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { crc32 } from 'node:zlib';

const GATE = { maxBytes: 1_048_576, maxWidth: 1024, maxHeight: 1024 };
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

/** One problem with the picture, or nothing when it is gate-ready. */
function auditEntryPicture(bytes: Buffer): string | null {
  if (bytes.length > GATE.maxBytes) {
    return `entry.png is ${bytes.length} bytes, past the gate's 1 MiB limit of ${GATE.maxBytes}`;
  }
  if (bytes.length < PNG_SIGNATURE.length ||
      !PNG_SIGNATURE.every((byte, i) => bytes[i] === byte)) {
    return 'entry.png does not start with the PNG signature; re-render it with render.py';
  }
  // Walk the chunks: each is length(4) + type(4) + data(length) + CRC(4), and
  // the walk must land exactly on the end of the file, at an IEND chunk.
  let at = PNG_SIGNATURE.length;
  let sawEnd = false;
  while (at < bytes.length) {
    if (at + 8 > bytes.length) return `entry.png ends mid-chunk at byte ${at}; the file is truncated`;
    const length = bytes.readUInt32BE(at);
    const type = bytes.toString('ascii', at + 4, at + 8);
    const dataEnd = at + 8 + length;
    if (dataEnd + 4 > bytes.length) return `entry.png ends inside the ${type} chunk; the file is truncated`;
    const stored = bytes.readUInt32BE(dataEnd);
    const actual = crc32(bytes.subarray(at + 4, dataEnd));
    if (actual !== stored) return `entry.png has a bad CRC in the ${type} chunk; the file is corrupted`;
    if (type === 'IHDR') {
      const width = bytes.readUInt32BE(at + 8);
      const height = bytes.readUInt32BE(at + 12);
      if (width > GATE.maxWidth || height > GATE.maxHeight) {
        return `entry.png is ${width}x${height} pixels, past the gate's ${GATE.maxWidth}x${GATE.maxHeight} limit`;
      }
    }
    if (type === 'IEND') { sawEnd = true; at = dataEnd + 4; break; }
    at = dataEnd + 4;
  }
  if (!sawEnd) return 'entry.png has no IEND chunk; the file is not a whole PNG';
  if (at !== bytes.length) return `entry.png has ${bytes.length - at} stray bytes after IEND; the file is not clean`;
  return null;
}

const pictureUrl = new URL('./entry.png', import.meta.url);
const problem = auditEntryPicture(readFileSync(pictureUrl));
if (problem !== null) throw new Error(`entry audit: ${problem}`);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(pictureUrl, join(outDir, 'entry.png'));
console.log(`melody in frame: entry.png audited clean and written to ${join(outDir, 'entry.png')}`);
