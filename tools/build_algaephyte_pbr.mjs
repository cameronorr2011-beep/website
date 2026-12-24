// Build the committed PBR-1 viewer bundle: Three.js GLB viewer + 2D canvas light template.
// The static site serves assets/algaephyte-pbr/app.js; no Node is needed at runtime.
import { build } from "esbuild";
import { stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const outfile = "assets/algaephyte-pbr/app.js";
const result = await build({
  absWorkingDir: root,
  entryPoints: ["js/algaephyte-pbr/main.js"],
  outfile,
  bundle: true,
  format: "iife",
  target: ["es2020"],
  minify: true,
  legalComments: "none",
  banner: { js: "/* Algaephyte PBR-1 — Three.js GLB viewer + canvas light template. Research concept UI. Built from js/algaephyte-pbr/. */" },
  metafile: true,
  logLevel: "warning",
});
const bytes = (await stat(path.join(root, outfile))).size;
const warnings = result.warnings?.length || 0;
console.log(`Built ${outfile} (${(bytes / 1024).toFixed(0)} KB, ${warnings} warnings)`);
