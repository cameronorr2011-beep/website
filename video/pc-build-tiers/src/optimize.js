// Collapse static opaque meshes into one mesh per material to cut draw calls for
// software WebGL (SwiftShader). Rotors and transparent parts stay untouched.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export function mergeStaticMeshes(root, excludeMats = null) {
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const buckets = new Map();
  root.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh) return;
    const m = o.material;
    if (!m || Array.isArray(m) || m.transparent) return;
    if (excludeMats && excludeMats.has(m)) return;
    if (m.isShaderMaterial || m.isRawShaderMaterial) return;
    if (o.renderOrder !== 0) return;
    let p = o, dyn = false;
    while (p && p !== root) { if (p.userData && p.userData.dynamic) { dyn = true; break; } p = p.parent; }
    if (dyn) return;
    const g = o.geometry;
    if (!g || !g.attributes || !g.attributes.position) return;
    const attrs = Object.keys(g.attributes).sort().join(',');
    const neg = o.matrixWorld.determinant() < 0 ? 'n' : 'p';
    const col = (c) => c ? c.getHexString() : '';
    const sig = [m.type, col(m.color), m.roughness, m.metalness, col(m.emissive), m.emissiveIntensity, m.side, m.opacity, m.alphaTest, m.depthWrite, m.flatShading ? 1 : 0, m.vertexColors ? 1 : 0,
      m.map ? m.map.uuid : '', m.alphaMap ? m.alphaMap.uuid : '', m.normalMap ? m.normalMap.uuid : '', m.roughnessMap ? m.roughnessMap.uuid : '', m.metalnessMap ? m.metalnessMap.uuid : '', m.emissiveMap ? m.emissiveMap.uuid : '', m.envMapIntensity].join('~');
    const key = sig + '|' + attrs + '|' + (g.index ? 'i' : 'x') + '|' + neg;
    let b = buckets.get(key);
    if (!b) { b = { mat: m, geos: [], meshes: [] }; buckets.set(key, b); }
    const rel = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld);
    const gc = g.clone();
    gc.applyMatrix4(rel);
    b.geos.push(gc); b.meshes.push(o);
  });
  let merged = 0, removed = 0, failed = 0;
  for (const b of buckets.values()) {
    if (b.geos.length < 2) continue;
    let mg = null;
    try { mg = mergeGeometries(b.geos, false); } catch (e) { mg = null; }
    if (!mg) { failed++; continue; }
    for (const o of b.meshes) { if (o.parent) o.parent.remove(o); removed++; }
    const mesh = new THREE.Mesh(mg, b.mat);
    mesh.frustumCulled = false;
    mesh.matrixAutoUpdate = false;
    mesh.userData.merged = true;
    root.add(mesh);
    merged++;
  }
  return { merged, removed, failed };
}
