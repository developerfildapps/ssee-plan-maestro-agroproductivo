import { h, fmt, state, nota } from '../util.js';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const COLORES = { NUC: '#c2410c', HUE: '#fb923c', GRB: '#7dd3fc', BAJ: '#0284c7', GRP: '#facc15', LAD: '#a3e635', SAF: '#16a34a', REC: '#a16207', BOS: '#3f6212', VAL: '#5eead4', RIB: '#0f766e', PRO: '#14532d' };
const b64 = (s, T) => { const bin = atob(s); const u8 = new Uint8Array(bin.length); for (let k = 0; k < bin.length; k++) u8[k] = bin.charCodeAt(k); return new T(u8.buffer); };

export async function render(main, { D }) {
  const T = await fetch('./data/terreno.json').then(r => r.json());
  const el = h('div', { id: 'vista3d' }), ex = h('input', { type: 'range', min: 1, max: 5, step: .5, value: 2.5, 'aria-label': 'Exageración vertical' }), out = h('output', {}, '2,5×');
  const modo = h('select', { 'aria-label': 'Color' }, h('option', { value: 'uso' }, 'Color por unidad de terreno'), h('option', { value: 'alt' }, 'Color por altura'), h('option', { value: 'src' }, 'Color por fuente del dato'));
  main.append(h('div', { class: 'fila' }, h('label', { class: 'ctrl' }, 'Exageración vertical ', out, ex), modo), el);
  el.append(h('div', { class: 'v3d-nota' }, T.nota, ' Arrastrá para girar, rueda para acercar. Los galpones del sitio sur-sudeste se muestran como volúmenes proyectados.'));
  main.append(nota('El 3D usa solo el relieve disponible. Donde no hay dato el terreno no se dibuja: no se completa con topografía inventada.', 'cond'));
  const W = el.clientWidth, H = el.clientHeight;
  const ren = new THREE.WebGLRenderer({ antialias: true }); ren.setPixelRatio(Math.min(2, devicePixelRatio)); ren.setSize(W, H); el.prepend(ren.domElement);
  const esc = new THREE.Scene(); esc.background = new THREE.Color('#e9e4d8');
  const cam = new THREE.PerspectiveCamera(45, W / H, 1, 8000);
  const ctl = new OrbitControls(cam, ren.domElement); ctl.enableDamping = true;
  esc.add(new THREE.HemisphereLight(0xffffff, 0x8b7d5a, 1.1)); const sol = new THREE.DirectionalLight(0xffffff, 1.4); sol.position.set(-600, 900, 400); esc.add(sol);
  const z = b64(T.z_dm, Int16Array), cl = b64(T.clase, Uint8Array), src = b64(T.fuente, Uint8Array), nx = T.nx, ny = T.ny, d = T.d;
  let zmin = 1e9, zmax = -1e9; for (const v of z) if (v > 0) { zmin = Math.min(zmin, v / 10); zmax = Math.max(zmax, v / 10); }
  const cx = nx * d / 2, cy = ny * d / 2;
  const pos = new Float32Array(nx * ny * 3), col = new Float32Array(nx * ny * 3), idx = [];
  const geo = new THREE.BufferGeometry();
  const pintar = (exag, m) => {
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i, v = z[k]; const hz = v > 0 ? (v / 10 - zmin) * exag : 0;
      pos[k * 3] = i * d - cx; pos[k * 3 + 1] = hz; pos[k * 3 + 2] = -(j * d - cy);
      let c;
      if (m === 'alt') { const t = v > 0 ? (v / 10 - zmin) / (zmax - zmin) : 0; c = new THREE.Color().setHSL(.28 - .22 * t, .45, .32 + .35 * t); }
      else if (m === 'src') c = new THREE.Color(src[k] === 1 ? '#2f6f9f' : src[k] === 2 ? '#b8913a' : '#cccccc');
      else c = new THREE.Color(COLORES[T.clases[cl[k] - 1]] || '#b9b2a2');
      col[k * 3] = c.r; col[k * 3 + 1] = c.g; col[k * 3 + 2] = c.b;
    }
    geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals();
  };
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const a = j * nx + i, b = a + 1, c = a + nx, e = c + 1;
    if (z[a] > 0 && z[b] > 0 && z[c] > 0 && z[e] > 0) idx.push(a, b, c, b, e, c);
  }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.setIndex(idx);
  const mesh = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })); esc.add(mesh);
  // galpones y puntos
  const grupo = new THREE.Group(); esc.add(grupo);
  const altura = (E, N) => { const i = Math.round((E - T.E0) / d), j = Math.round((N - T.N0) / d); const v = z[j * nx + i]; return v > 0 ? v / 10 : null; };
  const ponerExtras = exag => {
    grupo.clear();
    D.avicola.terr.galpones.forEach(g => {
      const hz = altura(g.cx, g.cy); if (hz === null) return;
      const bx = new THREE.Mesh(new THREE.BoxGeometry(12, 4 * exag, g.L), new THREE.MeshLambertMaterial({ color: '#ea580c' }));
      bx.position.set(g.cx - T.E0 - cx, (hz - zmin) * exag + 2 * exag, -(g.cy - T.N0 - cy)); bx.rotation.y = -D.avicola.terr.az * Math.PI / 180; grupo.add(bx);
    });
    [[550383.9, 9817167.5, '#ffffff'], [550169.3, 9817403.1, '#111111']].forEach(([E, N, c]) => {
      const hz = altura(E, N); if (hz === null) return; const s = new THREE.Mesh(new THREE.CylinderGeometry(4, 4, 30 * exag / 2.5, 12), new THREE.MeshLambertMaterial({ color: c }));
      s.position.set(E - T.E0 - cx, (hz - zmin) * exag + 15 * exag / 2.5, -(N - T.N0 - cy)); grupo.add(s);
    });
  };
  const actualizar = () => { const e = +ex.value; out.textContent = fmt(e, 1) + '×'; pintar(e, modo.value); ponerExtras(e); };
  ex.addEventListener('input', actualizar); modo.addEventListener('change', actualizar); actualizar();
  cam.position.set(-300, 700, 900); ctl.target.set(0, 0, 0); ctl.update();
  let vivo = true; const loop = () => { if (!vivo) return; ctl.update(); ren.render(esc, cam); requestAnimationFrame(loop); }; loop();
  const rs = () => { const w = el.clientWidth, hh = el.clientHeight; ren.setSize(w, hh); cam.aspect = w / hh; cam.updateProjectionMatrix(); }; window.addEventListener('resize', rs);
  main.append(h('p', { class: 'nota' }, 'Leyenda: cilindro blanco, seminario; cilindro negro, obra de Lepanto; volúmenes naranjas, los tres galpones proyectados. Color por fuente: azul, levantamiento topográfico; ocre, relieve estimado.'));
  return () => { vivo = false; window.removeEventListener('resize', rs); ren.dispose(); geo.dispose(); };
}
