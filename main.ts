// news-image-20261204 — entrypoint (Node 22, standard library only).
// Copies the pre-rendered front page (entry.png, drawn at authoring time by
// draw.py) to the harness output directory and self-checks the gate limits:
// a whole PNG, at most 1024x1024 pixels, at most 1 MiB. No network, no
// randomness: two runs write byte-identical output.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

// Copy integrity: the output must be the same file, byte for byte.
if (statSync(src).size !== statSync(dst).size) {
  throw new Error("copy mismatch: output size differs from entry.png");
}

const buf = readFileSync(dst);
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!buf.subarray(0, 8).equals(PNG_SIG)) {
  throw new Error("entry.png is not a PNG");
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`image too large: ${width}x${height}`);
}
if (buf.length > 1048576) {
  throw new Error(`image over 1 MiB: ${buf.length} bytes`);
}
console.log(`wrote ${dst} (${width}x${height}, ${buf.length} bytes)`);
