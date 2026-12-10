import esbuild from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';

const outDir = path.resolve('dist');
fs.mkdirSync(outDir, { recursive: true });

const jsRes = await esbuild.build({
  entryPoints: ['src/main.ts'],
  bundle: true,
  minify: true,
  format: 'iife',
  write: false,
  metafile: true,
});

const bundledPackages = new Set();
for (const output of Object.values(jsRes.metafile.outputs)) {
  for (const [file, input] of Object.entries(output.inputs)) {
    if (!input.bytesInOutput) continue;
    const match = file.replaceAll('\\', '/').match(/(?:^|\/)node_modules\/(@[^/]+\/[^/]+|[^/]+)\//g);
    if (match) bundledPackages.add(match.at(-1).split('node_modules/')[1].slice(0, -1));
  }
}
const notices = [...bundledPackages].sort().map((name) => {
  const dir = path.join('node_modules', name);
  const pkg = JSON.parse(fs.readFileSync(path.join(dir, 'package.json'), 'utf8'));
  const files = fs.readdirSync(dir).filter((file) => /^(LICENSE|NOTICE)(\.|$)/i.test(file));
  if (!files.length) throw new Error(`Missing license notice for ${name}`);
  return [`${name} ${pkg.version}`, ...files.map((file) => fs.readFileSync(path.join(dir, file), 'utf8').trim())].join('\n\n');
}).join('\n\n------------------------------------------------------------\n\n');
fs.writeFileSync('THIRD_PARTY_NOTICES.txt', notices + '\n', 'utf8');

const css = fs.readFileSync('src/styles.css', 'utf8');
const js = jsRes.outputFiles[0].text;

const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RADK Interactive Viewer</title>
  <style>${css}</style>
</head>
<body>
  <div class="app-shell">
    <div class="topbar">
      <div class="brand">
        <span>RADK Viewer</span>
        <select id="item-select"></select>
        <select id="playtest-select" aria-label="Playtest run" class="hidden"></select>
      </div>
      <div class="tabs">
        <button class="tab-btn active" data-tab="glb">3D GLB</button>
        <button class="tab-btn" data-tab="ref_vs_3d">Ref vs 3D</button>
        <button class="tab-btn" data-tab="before_after">Before vs After</button>
        <button class="tab-btn" data-tab="playtest">Playtest Report</button>
      </div>
    </div>

    <div id="view-glb" class="main-grid">
      <div class="viewport-card">
        <div class="toolbar">
          <button id="btn-wireframe" class="ctrl-btn">Wireframe</button>
          <button id="btn-grid" class="ctrl-btn active">Grid</button>
          <button id="btn-rotate" class="ctrl-btn">Auto-Rotate</button>
          <button id="btn-reset" class="ctrl-btn">Reset Cam</button>
          <span id="anim-status" class="badge">Static mesh</span>
        </div>
        <div id="canvas-wrap" class="canvas-wrap"></div>
      </div>
      <div id="inspector-panel" class="panel-card"></div>
    </div>

    <div id="view-ref" class="viewport-card compare-wrap hidden">
      <div class="side-by-side">
        <div class="img-box"><img id="img-ref" alt="Reference" /><div>Concept Reference</div></div>
        <div class="img-box"><img id="img-3d" alt="Rendered 3D" /><div>Rendered 3D (After QA)</div></div>
      </div>
    </div>

    <div id="view-ba" class="viewport-card compare-wrap hidden">
      <div class="side-by-side">
        <div class="img-box"><img id="img-before" alt="Before QA" /><div>Before QA</div></div>
        <div class="img-box"><img id="img-after" alt="After Auto-Fix" /><div>After Auto-Fix</div></div>
      </div>
    </div>

    <div id="playtest-view" class="viewport-card hidden"></div>
  </div>
  <script>${js}</script>
  <!-- Third-party notices
${notices.replaceAll('--', '—')}
  -->
</body>
</html>`;

fs.writeFileSync(path.join(outDir, 'app.html'), html, 'utf8');
console.log('Built dist/app.html:', (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1), 'KB');
