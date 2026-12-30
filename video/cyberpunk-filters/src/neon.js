// Helpers for layered additive neon planes and emissive billboards.
import * as THREE from 'three';

// Adds a neon plane with three states: invisible in RAW, dim painted in Fix 01, HDR additive from Fix 02.
const GAIN = 0.58; // keeps neon colours saturated instead of clipping to white

export function addNeon(W, parent, tex, opts = {}) {
  const {
    w = 1, h = 1, pos = [0, 0, 0], rot = [0, 0, 0], base: rawBase = 2.6, visibleFrom = 1,
    dimOpacity = 0.5, dimColor = 0x9a9aa2, side = THREE.DoubleSide, flicker = null, renderOrder = 6,
    name = 'neon',
  } = opts;
  const base = rawBase * GAIN;
  const dim = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: dimOpacity, depthWrite: false, color: dimColor, side, blending: THREE.NormalBlending, toneMapped: false });
  const neonMat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 1, depthWrite: false, color: new THREE.Color(base, base, base), side, blending: THREE.AdditiveBlending, toneMapped: false, fog: false });
  const m = W.addStates(parent, new THREE.PlaneGeometry(w, h), [null, dim, neonMat], { pos, rot, visibleFrom, cast: false, receive: false, name, renderOrder });
  m.userData.neonMat = neonMat;
  if (flicker) W.neonFlicker.push({ mesh: m, base, ...flicker });
  return m;
}

// Adds a holo / lit billboard plane that is dark until Fix 02, then HDR emissive.
export function addHolo(W, parent, tex, opts = {}) {
  const { w = 2, h = 1, pos = [0, 0, 0], rot = [0, 0, 0], base: rawBase = 1.9, visibleFrom = 2, rawColor = 0x8a8f98, frame = true, additive = false, name = 'holo' } = opts;
  const base = rawBase * 0.62;
  const dim = new THREE.MeshBasicMaterial({ map: tex, color: 0x15171c, toneMapped: false, side: THREE.DoubleSide });
  const bright = new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(base, base, base), toneMapped: false, side: THREE.DoubleSide, fog: false, transparent: additive, opacity: additive ? 0.85 : 1, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, depthWrite: !additive });
  const n = new THREE.Vector3(0, 0, 1).applyEuler(new THREE.Euler(rot[0], rot[1], rot[2])).multiplyScalar(0.052);
  const p2 = [pos[0] + n.x, pos[1] + n.y, pos[2] + n.z];
  const m = W.addStates(parent, new THREE.PlaneGeometry(w, h), [null, dim, bright], { pos: p2, rot, visibleFrom, cast: false, receive: false, name, renderOrder: 4 });
  if (frame) {
    const bw = 0.04;
    W.box(parent, W.M.metalDark, [w + bw * 2, h + bw * 2, 0.10], [pos[0], pos[1], pos[2]], { rot, raw: 0x4a4f58 });
  }
  return m;
}
