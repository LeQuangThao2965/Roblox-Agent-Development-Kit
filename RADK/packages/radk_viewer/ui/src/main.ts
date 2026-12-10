import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import {
  App,
  applyDocumentTheme,
  applyHostStyleVariables,
} from '@modelcontextprotocol/ext-apps';

type TabId = 'glb' | 'ref_vs_3d' | 'before_after' | 'playtest';

interface EvidenceState {
  mode: string;
  selectedAsset?: any;
  selectedPlaytest?: any;
  assets?: any[];
  playtests?: any[];
}

const state: {
  isMcp: boolean;
  app: App | null;
  tab: TabId;
  data: EvidenceState;
  wireframe: boolean;
  gridVisible: boolean;
  autoRotate: boolean;
  playingAnim: boolean;
} = {
  isMcp: false,
  app: null,
  tab: 'glb',
  data: { mode: 'loading' },
  wireframe: false,
  gridVisible: true,
  autoRotate: false,
  playingAnim: true,
};

let scene: THREE.Scene;
let camera: THREE.PerspectiveCamera;
let renderer: THREE.WebGLRenderer;
let controls: OrbitControls;
let gridHelper: THREE.GridHelper;
let currentModel: THREE.Object3D | null = null;
let mixer: THREE.AnimationMixer | null = null;
let clock = new THREE.Clock();
const blobCache = new Map<string, { base64: string; mime: string }>();

async function loadBlob(path: string): Promise<{ base64: string; mime: string }> {
  if (blobCache.has(path)) return blobCache.get(path)!;
  let res: any;
  if (state.isMcp && state.app) {
    const out = await state.app.callServerTool({
      name: 'viewer_load_blob',
      arguments: { path },
    });
    res = out.structuredContent || JSON.parse((out.content?.[0] as any)?.text || '{}');
  } else {
    const resp = await fetch(`/api/blob?path=${encodeURIComponent(path)}`);
    res = await resp.json();
  }
  if (!res.ok || typeof res.base64 !== 'string') throw new Error('Evidence media unavailable');
  const val = { base64: res.base64 as string, mime: res.mime as string };
  blobCache.set(path, val);
  return val;
}

function base64ToArrayBuffer(b64: string): ArrayBuffer {
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

function initThree() {
  const wrap = document.getElementById('canvas-wrap')!;
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(45, wrap.clientWidth / Math.max(wrap.clientHeight, 1), 0.05, 200);
  camera.position.set(2.4, 1.8, 2.8);

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(wrap.clientWidth, wrap.clientHeight);
  wrap.innerHTML = '';
  wrap.appendChild(renderer.domElement);

  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  const hemi = new THREE.HemisphereLight(0xffffff, 0x334155, 1.1);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff6e5, 1.6);
  key.position.set(4, 6, 4);
  scene.add(key);
  const fill = new THREE.DirectionalLight(0xcbd5e1, 0.7);
  fill.position.set(-4, 3, -3);
  scene.add(fill);

  gridHelper = new THREE.GridHelper(10, 20, 0x475569, 0x262f3f);
  scene.add(gridHelper);

  const ro = new ResizeObserver(() => {
    if (!wrap.clientWidth || !wrap.clientHeight) return;
    camera.aspect = wrap.clientWidth / wrap.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
  });
  ro.observe(wrap);

  function animate() {
    requestAnimationFrame(animate);
    const dt = clock.getDelta();
    if (mixer && state.playingAnim) mixer.update(dt);
    controls.autoRotate = state.autoRotate;
    controls.update();
    renderer.render(scene, camera);
  }
  animate();
}

function fitCameraToObject(obj: THREE.Object3D) {
  const box = new THREE.Box3().setFromObject(obj);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  const maxDim = Math.max(size.x, size.y, size.z, 0.5);
  const dist = maxDim * 1.85;
  camera.position.set(center.x + dist * 0.75, center.y + dist * 0.55, center.z + dist * 0.85);
  controls.target.copy(center);
  controls.update();
}

function applyWireframe(obj: THREE.Object3D, wf: boolean) {
  obj.traverse((child: any) => {
    if (child.isMesh && child.material) {
      const mats = Array.isArray(child.material) ? child.material : [child.material];
      mats.forEach((m: any) => { m.wireframe = wf; });
    }
  });
}

async function loadGlbIntoScene(glbPath: string) {
  const animStatus = document.getElementById('anim-status')!;
  if (!glbPath) {
    animStatus.textContent = 'No GLB';
    return;
  }
  try {
    const { base64 } = await loadBlob(glbPath);
    const buf = base64ToArrayBuffer(base64);
    const loader = new GLTFLoader();
    const gltf = await loader.parseAsync(buf, '');
      if (currentModel) scene.remove(currentModel);
      currentModel = gltf.scene;
      scene.add(currentModel);
      applyWireframe(currentModel, state.wireframe);
      fitCameraToObject(currentModel);

      if (gltf.animations && gltf.animations.length > 0) {
        mixer = new THREE.AnimationMixer(currentModel);
        mixer.clipAction(gltf.animations[0]).play();
        animStatus.textContent = `Anim: ${gltf.animations.length} clip(s)`;
      } else {
        mixer = null;
        animStatus.textContent = 'Static mesh (0 clips)';
      }
  } catch (err: any) {
    animStatus.textContent = `GLB error: ${err?.message || err}`;
  }
}

async function renderImageInto(imgEl: HTMLImageElement, path?: string) {
  if (!path) {
    imgEl.removeAttribute('src');
    return;
  }
  try {
    const { base64, mime } = await loadBlob(path);
    imgEl.src = `data:${mime};base64,${base64}`;
  } catch {
    imgEl.removeAttribute('src');
  }
}

function escapeHtml(value: unknown): string {
  const node = document.createElement('span');
  node.textContent = String(value ?? '');
  return node.innerHTML;
}

function renderInspector(asset: any) {
  const panel = document.getElementById('inspector-panel')!;
  if (!asset) {
    panel.innerHTML = '<div class="section-title">No asset selected</div>';
    return;
  }
  const glb = asset.glb_verification || {};
  const bm = glb.bounds_m || [0, 0, 0];
  const bs = glb.bounds_studs || [0, 0, 0];
  const mats = glb.materials || [];
  const tech = asset.technical_qa || {};
  const qa = tech.qa || {};

  panel.innerHTML = `
    <div>
      <div class="section-title">Asset Metrics</div>
      <div class="kv-row"><span>Name</span><strong>${escapeHtml(asset.name)}</strong></div>
      <div class="kv-row"><span>Triangles</span><strong>${escapeHtml(glb.total_tris ?? '-')}</strong></div>
      <div class="kv-row"><span>Meshes</span><strong>${escapeHtml(glb.mesh_count ?? '-')}</strong></div>
      <div class="kv-row"><span>Size (m)</span><strong>${escapeHtml(bm.join(' x '))}</strong></div>
      <div class="kv-row"><span>Size (studs)</span><strong>${escapeHtml(bs.join(' x '))}</strong></div>
      <div class="kv-row"><span>Tech QA</span><strong class="badge ${tech.status === 'PASS' ? 'pass' : 'fail'}">${escapeHtml(tech.status || '-')}</strong></div>
      <div class="kv-row"><span>Artistic QA</span><strong>${escapeHtml(asset.artistic_qa?.status ?? '-')}</strong></div>
      <div class="kv-row"><span>Before -> After</span><strong>${escapeHtml((qa.before_defects || []).length)} -> ${escapeHtml((qa.after_defects || []).length)}</strong></div>
    </div>
    <div>
      <div class="section-title">Materials (${escapeHtml(mats.length)})</div>
      <div class="mat-list">
        ${mats.map((m: any) => {
          const c = m.baseColorFactor || [1, 1, 1, 1];
          const rgb = `rgb(${Math.round(c[0]*255)}, ${Math.round(c[1]*255)}, ${Math.round(c[2]*255)})`;
          return `<div class="mat-item"><span class="swatch" style="background:${rgb}"></span><span>${escapeHtml(m.name)} (R:${escapeHtml(m.roughnessFactor)} M:${escapeHtml(m.metallicFactor)})</span></div>`;
        }).join('')}
      </div>
    </div>
  `;
}

async function renderPlaytest(pt: any) {
  const wrap = document.getElementById('playtest-view')!;
  if (!pt) {
    wrap.innerHTML = '<div class="compare-wrap">No playtest evidence found.</div>';
    return;
  }
  const res = pt.result || {};
  const con = pt.console_summary || {};
  const shots: string[] = pt.screenshots || [];
  wrap.innerHTML = `
    <div class="compare-wrap">
      <div class="topbar">
        <strong>Playtest: ${escapeHtml(pt.run_id)} (${escapeHtml(res.placeName || 'Sandbox')})</strong>
        <span class="badge ${res.passed === true ? 'pass' : 'fail'}">${res.passed === true ? 'PASS' : 'FAIL'}</span>
      </div>
      <div class="playtest-grid" id="pt-shots"></div>
      <div class="side-by-side">
        <div class="panel-card">
          <div class="section-title">Client & Server Assertions</div>
          <div class="kv-row"><span>Distance (studs)</span><strong>${escapeHtml(res.client?.distanceStuds ?? '-')}</strong></div>
          <div class="kv-row"><span>Client Activated</span><strong>${escapeHtml(res.client?.activated ?? '-')}</strong></div>
          <div class="kv-row"><span>Server Activated</span><strong>${escapeHtml(res.server?.activated ?? '-')}</strong></div>
        </div>
        <div class="panel-card">
          <div class="section-title">Console (${escapeHtml(con.unique_lines ?? 0)} unique / ${escapeHtml(con.raw_lines ?? 0)} raw, Errors: ${escapeHtml(con.error_count ?? 0)})</div>
          <div>${(con.lines || []).slice(0, 8).map((l: any) => `<div class="log-line">[${escapeHtml(l.level)}] (x${escapeHtml(l.count)}) ${escapeHtml(l.text)}</div>`).join('')}</div>
        </div>
      </div>
    </div>
  `;
  const shotsEl = document.getElementById('pt-shots')!;
  for (const s of shots) {
    const box = document.createElement('div');
    box.className = 'img-box';
    const img = document.createElement('img');
    const cap = document.createElement('div');
    cap.textContent = s.split(/[\\/]/).pop() || s;
    box.appendChild(img);
    box.appendChild(cap);
    shotsEl.appendChild(box);
    await renderImageInto(img, s);
  }
}

async function applyState(data: EvidenceState) {
  state.data = data;
  if (data.mode === 'playtest') state.tab = 'playtest';
  else if (data.mode === 'compare') state.tab = 'ref_vs_3d';
  else if (data.mode === 'asset') state.tab = 'glb';

  const sel = document.getElementById('item-select') as HTMLSelectElement;
  const assets = data.assets || (data.selectedAsset ? [data.selectedAsset] : []);
  sel.replaceChildren(...assets.map((a: any, i: number) => new Option(`${a.name} (${a.run_id})`, String(i))));

  const asset = data.selectedAsset || assets[0];
  const selIdx = assets.findIndex((a: any) => a === asset || (a.name === asset?.name && a.run_id === asset?.run_id));
  if (selIdx >= 0) sel.value = String(selIdx);
  renderInspector(asset);
  if (asset?.glb_path) await loadGlbIntoScene(asset.glb_path);
  if (asset) {
    await renderImageInto(document.getElementById('img-ref') as HTMLImageElement, asset.reference_image);
    await renderImageInto(document.getElementById('img-3d') as HTMLImageElement, asset.after_contact_sheet);
    await renderImageInto(document.getElementById('img-before') as HTMLImageElement, asset.before_contact_sheet);
    await renderImageInto(document.getElementById('img-after') as HTMLImageElement, asset.after_contact_sheet);
  }
  const pt = data.selectedPlaytest || (data.playtests || [])[0];
  const playtestSelect = document.getElementById('playtest-select') as HTMLSelectElement;
  const playtests = data.playtests || [];
  playtestSelect.replaceChildren(...playtests.map((run, i) => new Option(run.run_id, String(i))));
  const playtestIndex = playtests.findIndex((run) => run.run_id === pt?.run_id);
  if (playtestIndex >= 0) playtestSelect.value = String(playtestIndex);
  await renderPlaytest(pt);
  syncTabs();
}

function syncTabs() {
  document.querySelectorAll('.tab-btn').forEach((b) => {
    b.classList.toggle('active', b.getAttribute('data-tab') === state.tab);
  });
  document.getElementById('view-glb')!.classList.toggle('hidden', state.tab !== 'glb');
  document.getElementById('view-ref')!.classList.toggle('hidden', state.tab !== 'ref_vs_3d');
  document.getElementById('view-ba')!.classList.toggle('hidden', state.tab !== 'before_after');
  document.getElementById('playtest-view')!.classList.toggle('hidden', state.tab !== 'playtest');
  document.getElementById('playtest-select')!.classList.toggle('hidden', state.tab !== 'playtest' || !state.data.playtests?.length);
  document.getElementById('item-select')!.classList.toggle('hidden', state.tab === 'playtest' || !state.data.assets?.length);
}

function bindUI() {
  document.getElementById('playtest-select')!.addEventListener('change', (event) => {
    const index = Number((event.target as HTMLSelectElement).value);
    void renderPlaytest(state.data.playtests?.[index]);
  });
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.tab = btn.getAttribute('data-tab') as TabId;
      syncTabs();
    });
  });

  document.getElementById('btn-wireframe')!.addEventListener('click', (e) => {
    state.wireframe = !state.wireframe;
    (e.target as HTMLElement).classList.toggle('active', state.wireframe);
    if (currentModel) applyWireframe(currentModel, state.wireframe);
  });
  document.getElementById('btn-grid')!.addEventListener('click', (e) => {
    state.gridVisible = !state.gridVisible;
    (e.target as HTMLElement).classList.toggle('active', state.gridVisible);
    gridHelper.visible = state.gridVisible;
  });
  document.getElementById('btn-rotate')!.addEventListener('click', (e) => {
    state.autoRotate = !state.autoRotate;
    (e.target as HTMLElement).classList.toggle('active', state.autoRotate);
  });
  document.getElementById('btn-reset')!.addEventListener('click', () => {
    if (currentModel) fitCameraToObject(currentModel);
  });
  document.getElementById('item-select')!.addEventListener('change', async (e) => {
    const idx = Number((e.target as HTMLSelectElement).value);
    const assets = state.data.assets || [];
    if (assets[idx]) {
      const a = assets[idx];
      renderInspector(a);
      if (a.glb_path) await loadGlbIntoScene(a.glb_path);
      await renderImageInto(document.getElementById('img-ref') as HTMLImageElement, a.reference_image);
      await renderImageInto(document.getElementById('img-3d') as HTMLImageElement, a.after_contact_sheet);
      await renderImageInto(document.getElementById('img-before') as HTMLImageElement, a.before_contact_sheet);
      await renderImageInto(document.getElementById('img-after') as HTMLImageElement, a.after_contact_sheet);
    }
  });
}

async function boot() {
  initThree();
  bindUI();

  if (window.parent !== window) {
    try {
      const app = new App({ name: 'RADK Viewer', version: '0.1.0' }, {});
      app.ontoolresult = (result: any) => {
        if (result?.structuredContent) applyState(result.structuredContent);
      };
      app.onhostcontextchanged = (ctx: any) => {
        if (ctx.theme) applyDocumentTheme(ctx.theme);
        if (ctx.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
      };
      await app.connect();
      state.isMcp = true;
      state.app = app;
      const ctx = app.getHostContext();
      if (ctx?.theme) applyDocumentTheme(ctx.theme);
      if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
      return;
    } catch {
      // Fallback to HTTP mode when not inside MCP App host
    }
  }

  const resp = await fetch('/api/evidence');
  const data = await resp.json();
  await applyState(data);
}

boot();
