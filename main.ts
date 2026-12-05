import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });

const source = new URL("./entry.png", import.meta.url);
copyFileSync(source, join(outDir, "entry.png"));

console.log(`copied entry.png -> ${join(outDir, "entry.png")}`);
