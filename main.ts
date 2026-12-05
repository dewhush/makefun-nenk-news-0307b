import { copyFile, mkdir } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const png = resolve(dirname(fileURLToPath(import.meta.url)), "entry.png");
const dest = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(dest, "entry.png");

await mkdir(dest, { recursive: true });
await copyFile(png, target);
console.log(`entry.png -> ${target}`);
