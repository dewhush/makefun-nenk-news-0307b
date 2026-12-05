import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });

const source = new URL("./entry.png", import.meta.url);
const dest = join(outDir, "entry.png");
copyFileSync(source, dest);

console.log(`copied entry.png -> ${dest}`);
