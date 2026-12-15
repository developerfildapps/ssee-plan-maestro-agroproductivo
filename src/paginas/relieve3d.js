// Relieve del predio en 3D con three.js. Solo dibuja celdas con dato de altura.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { h, fmt } from '../util.js';
import { GRUPOS } from './predio.js';
const GR = { NUC: 'existente', HUE: 'existente', GRB: 'abierta', GRP: 'abierta', LAD: 'abierta', REC: 'ladera', SAF: 'secundaria', BAJ: 'anegable', BOS: 'bosque', VAL: 'ribera', RIB: 'ribera', PRO: 'proteccion' };
const b64 = (s, T) => { const bin = atob(s); const u8 = new Uint8Array(bin.length); for (let k = 0; k < bin.length; k++) u8[k] = bin.charCodeAt(k); return new T(u8.buffer); };
export async function montar(el, D) {
  const T = await fetch('./data/terreno.json').then(r => r.json());
  const ex = h('input', { type: 'range', min: 1, max: 5, step: .5, value: 2.5, id: 'exag' }), out = h('output', { for: 'exag' }, '2,5×');
  const modo = h('select', { 'aria-label': 'Color del relieve' }, h('option', { value: 'uso' }, 'Color por uso de la tierra'), h('option', { value: 'alt' }, 'Color por altura'), h('option', { value: 'src' }, 'Color por fuente del dato'));
  const barra = h('div', { style: 'position:absolute;left:10px;top:10px;z-index:2;background:rgba(255,255,255,.92);padding:8px 10px;border-radius:6px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;font-size:14px' },
    h('label', { for: 'exag' }, 'Exageración vertical '), ex, out, modo);
  const pie = h('div', { style: 'position:absolute;left:10px;bottom:10px;right:10px;z-index:2;background:rgba(255,255,255,.92);padding:6px 10px;border-radius:6px;font-size:13px' },
    'Arrastrá para girar, rueda o dos dedos para acercar. Volúmenes naranjas: secciones de galpón del diseño del sitio. Cilindro blanco: seminario. Cilindro negro: obra de Lepanto. Color por fuente: azul, levantamiento; ocre, relieve estimado.');
  el.append(barra, pie);
  const W = el.clientWidth, H = el.clientHeight;
  const ren = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); ren.setPixelRatio(Math.min(2, devicePixelRatio)); ren.setSize(W, H); el.prepend(ren.domElement);
  ren.domElement.setAttribute('role', 'img'); ren.domElement.setAttribute('aria-label', 'Relieve tridimensional del predio coloreado por uso de la tierra');
  const esc = new THREE.Scene(); esc.background = new THREE.Color('#ece6d8');
  const cam = new THREE.PerspectiveCamera(45, W / H, 1, 8000); const ctl = new OrbitControls(cam, ren.domElement); ctl.enableDamping = true;
  esc.add(new THREE.HemisphereLight(0xffffff, 0x8b7d5a, 1.1)); const sol = new THREE.DirectionalLight(0xffffff, 1.4); sol.position.set(-600, 900, 400); esc.add(sol);
  const z = b64(T.z_dm, Int16Array), cl = b64(T.clase, Uint8Array), src = b64(T.fuente, Uint8Array), nx = T.nx, ny = T.ny, d = T.d;
  let zmin = 1e9, zmax = -1e9; for (const v of z) if (v > 0) { zmin = Math.min(zmin, v / 10); zmax = Math.max(zmax, v / 10); }
  const cx = nx * d / 2, cy = ny * d / 2, pos = new Float32Array(nx * ny * 3), col = new Float32Array(nx * ny * 3), idx = [], geo = new THREE.BufferGeometry();
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i, b = a + 1, c = a + nx, e = c + 1; if (z[a] > 0 && z[b] > 0 && z[c] > 0 && z[e] > 0) idx.push(a, b, c, b, e, c); }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.setIndex(idx);
  esc.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })));
  const grupo = new THREE.Group(); esc.add(grupo);
  const altura = (E, N) => { const i = Math.round((E - T.E0) / d), j = Math.round((N - T.N0) / d); const v = z[j * nx + i]; return v > 0 ? v / 10 : null; };
  const pintar = (exag, m) => {
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i, v = z[k]; pos[k * 3] = i * d - cx; pos[k * 3 + 1] = v > 0 ? (v / 10 - zmin) * exag : 0; pos[k * 3 + 2] = -(j * d - cy);
      let c; if (m === 'alt') { const t = v > 0 ? (v / 10 - zmin) / (zmax - zmin) : 0; c = new THREE.Color().setHSL(.28 - .22 * t, .45, .32 + .35 * t); }
      else if (m === 'src') c = new THREE.Color(src[k] === 1 ? '#2f6f9f' : src[k] === 2 ? '#a87f2a' : '#cccccc');
      else { const g = GR[T.clases[cl[k] - 1]]; c = new THREE.Color(g ? GRUPOS[g][1] : '#b9b2a2'); }
      col[k * 3] = c.r; col[k * 3 + 1] = c.g; col[k * 3 + 2] = c.b;
    }
    geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals();
    grupo.clear();
    D.avicola.terr.galpones.forEach(g => { const hz = altura(g.cx, g.cy); if (hz === null) return;
      const bx = new THREE.Mesh(new THREE.BoxGeometry(12, 4 * exag, g.L), new THREE.MeshLambertMaterial({ color: '#ea580c' }));
      bx.position.set(g.cx - T.E0 - cx, (hz - zmin) * exag + 2 * exag, -(g.cy - T.N0 - cy)); bx.rotation.y = -(+D.avicola.terr.az) * Math.PI / 180; grupo.add(bx); });
    [[550383.9, 9817167.5, '#ffffff'], [550169.3, 9817403.1, '#111111']].forEach(([E, N, c]) => { const hz = altura(E, N); if (hz === null) return;
      const s = new THREE.Mesh(new THREE.CylinderGeometry(4, 4, 12 * exag, 12), new THREE.MeshLambertMaterial({ color: c })); s.position.set(E - T.E0 - cx, (hz - zmin) * exag + 6 * exag, -(N - T.N0 - cy)); grupo.add(s); });
  };
  const act = () => { out.textContent = fmt(+ex.value, 1) + '×'; pintar(+ex.value, modo.value); };
  ex.addEventListener('input', act); modo.addEventListener('change', act); act();
  cam.position.set(-300, 700, 900); ctl.update();
  let vivo = true; const loop = () => { if (!vivo) return; ctl.update(); ren.render(esc, cam); requestAnimationFrame(loop); }; loop();
  const ro = new ResizeObserver(() => { const w = el.clientWidth, hh = el.clientHeight; ren.setSize(w, hh); cam.aspect = w / hh; cam.updateProjectionMatrix(); }); ro.observe(el);
  return () => { vivo = false; ro.disconnect(); ren.dispose(); geo.dispose(); };
}
