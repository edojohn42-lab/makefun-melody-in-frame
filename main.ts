// Melody in Frame — "Show Your SYMPHONY Prelude Notes", entry program (v5).
//
// The entry picture is entry.png, drawn by render.py and committed beside
// this file: the entrant's own Your Melody section — Prelude Pass
// No. 841, the eight notes the chain derives from the holder's wallet
// (A5 G4 D5 C4 G5 D4 D5 A4, beats 1 1/2 1 1/2 1 1/2 1 1) — presented in a double gold
// frame — the eight notes on a treble staff, a data card for every note,
// the melody's pitch contour, and the Melody No. in its own panel. The
// grader runs this program and judges the picture it leaves at
// /output/entry.png.
//
// Before handing the bytes over, the program proves the picture can pass
// the competition's gate: a whole PNG (signature, every chunk's CRC, a
// final IEND with nothing after it), at most 1 MiB and at most 1024 by
// 1024 pixels. A picture that fails is refused here with the reason in
// plain words, rather than scoring a silent 0 at the sealed gate.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { crc32 } from 'node:zlib';

const LIMITS = { bytes: 1_048_576, width: 1024, height: 1024 };
const SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

interface Chunk {
  type: string;
  dataStart: number;
  dataLength: number;
  end: number; // one past the chunk's CRC
}

/** Split a PNG into its chunks, or return the reason it is not whole. */
function splitChunks(bytes: Buffer): Chunk[] | string {
  if (bytes.length < SIGNATURE.length ||
      !bytes.subarray(0, SIGNATURE.length).equals(SIGNATURE)) {
    return 'not a PNG: the signature bytes are missing or wrong';
  }
  const chunks: Chunk[] = [];
  let at = SIGNATURE.length;
  while (at < bytes.length) {
    if (at + 8 > bytes.length) return `truncated: a chunk header starts at byte ${at} but the file ends`;
    const dataLength = bytes.readUInt32BE(at);
    const type = bytes.toString('ascii', at + 4, at + 8);
    const dataStart = at + 8;
    const end = dataStart + dataLength + 4;
    if (end > bytes.length) return `truncated: the ${type} chunk runs past the end of the file`;
    const storedCrc = bytes.readUInt32BE(dataStart + dataLength);
    if (crc32(bytes.subarray(at + 4, dataStart + dataLength)) !== storedCrc) {
      return `corrupt: the ${type} chunk fails its CRC check`;
    }
    chunks.push({ type, dataStart, dataLength, end });
    at = end;
    if (type === 'IEND') break;
  }
  return chunks;
}

/** The gate's verdict on the picture: a problem, or null when it passes. */
function gateProblem(bytes: Buffer): string | null {
  if (bytes.length > LIMITS.bytes) {
    return `the picture is ${bytes.length} bytes, over the gate's 1 MiB limit`;
  }
  const split = splitChunks(bytes);
  if (typeof split === 'string') return split;
  const header = split.find((chunk) => chunk.type === 'IHDR');
  if (!header) return 'not a whole PNG: there is no IHDR chunk';
  if (split[0].type !== 'IHDR') return 'not a whole PNG: IHDR is not the first chunk';
  const width = bytes.readUInt32BE(header.dataStart);
  const height = bytes.readUInt32BE(header.dataStart + 4);
  if (width > LIMITS.width || height > LIMITS.height) {
    return `the picture is ${width}x${height}, over the gate's 1024x1024 limit`;
  }
  const last = split[split.length - 1];
  if (!last || last.type !== 'IEND') return 'not a whole PNG: there is no IEND chunk';
  if (last.end !== bytes.length) {
    return `${bytes.length - last.end} stray bytes follow the IEND chunk`;
  }
  return null;
}

const picture = new URL('./entry.png', import.meta.url);
const problem = gateProblem(readFileSync(picture));
if (problem !== null) throw new Error(`entry picture refused: ${problem}`);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(picture, join(outDir, 'entry.png'));
console.log(`melody in frame: entry.png passed the gate audit and was written to ${join(outDir, 'entry.png')}`);
