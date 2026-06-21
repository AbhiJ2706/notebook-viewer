#!/usr/bin/env node
/**
 * Smoke-test directive parsing against notebooks in demo/public/notebooks/.
 * Runs without a browser — validates MIME + legacy shebang parsing.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');

// Babel-less import: use dynamic import after ensuring deps exist
const { parseNbviewDirective } = await import('../src/directives/mime.js');
const { parseLegacySliders, buildOutputRenderList } = await import('../src/directives/legacy.js');

const notebooksDir = path.join(root, 'public/notebooks');
const files = fs.readdirSync(notebooksDir).filter((f) => f.endsWith('.ipynb'));

let mimeCount = 0;
let legacySliderCount = 0;
let interleavedCount = 0;

for (const file of files) {
  const nb = JSON.parse(fs.readFileSync(path.join(notebooksDir, file), 'utf8'));
  console.log(`\n=== ${file} (${nb.cells?.length ?? 0} cells) ===`);

  for (const cell of nb.cells || []) {
    if (cell.cell_type !== 'code') continue;
    const outputs = cell.outputs || [];
    const items = buildOutputRenderList(outputs, { parseDirective: parseNbviewDirective });

    for (const output of outputs) {
      if (parseNbviewDirective(output)) mimeCount += 1;
      if (output.output_type === 'stream' && parseLegacySliders(output.text)) legacySliderCount += 1;
    }

    for (const item of items) {
      if (item.kind === 'slider') {
        const frames = item.directive?.frames?.length ?? 0;
        console.log(`  slider: ${frames} frames${item.minimizedByDefault ? ' (collapsed)' : ''}`);
        if (item.directive?.frames?.some((f) => f.type === 'image')) interleavedCount += 1;
      }
    }
  }
}

console.log(`\nSummary: ${files.length} notebooks, ${mimeCount} MIME directives, ${legacySliderCount} legacy stream sliders`);
if (files.length === 0) {
  console.error('No notebooks found — copy one into demo/public/notebooks/');
  process.exit(1);
}

console.log('Directive parsing smoke test passed.');
