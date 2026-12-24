// Interactive Three.js viewer for the PBR-1 GLB exported from Blender.
// The GLB is a research-concept CAD scene, not a manufactured product.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const GLB_URL = "/assets/algaephyte-pbr/algaephyte-pbr-1.glb";
const HIDE_IN_CUTAWAY = ["Glass_Vessel", "Liquid_Culture", "Liquid_Meniscus", "Foam_Surface", "Core_Diffuser"];
const BUBBLE_OBJECTS = ["Bubble_Curtain", "Foam_Surface"];
const baseName = (name) => String(name || "").replace(/\.\d+$/, "");

const PRESETS = {
  hero: { pos: [0.86, 0.84, 1.86], target: [0, 0.44, 0] },
  core: { pos: [0.58, 0.6, 1.06], target: [0, 0.43, 0] },
  base: { pos: [0.38, 0.43, 0.96], target: [0, 0.24, 0] },
  rear: { pos: [-0.9, 0.82, -1.68], target: [0, 0.44, 0] },
  top: { pos: [0.72, 1.52, 1.16], target: [0, 0.59, 0] },
};

export function initViewer() {
  const canvas = document.getElementById("pbrViewerCanvas");
  if (!canvas) return;
  const stage = canvas.closest(".pbr-viewer-stage") || canvas.parentElement;
  const loading = document.getElementById("viewerLoading");
  const loadingText = document.getElementById("viewerLoadingText");
  const fallback = document.getElementById("viewerFallback");
  const status = document.getElementById("viewerStatus");
  const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const ui = {
    cutaway: document.getElementById("viewCutaway"),
    bubbles: document.getElementById("viewBubbles"),
    auto: document.getElementById("viewAuto"),
    reset: document.getElementById("viewReset"),
    views: Array.from(document.querySelectorAll(".pbr-view-btn[data-view]")),
  };
  const state = { cutaway: false, bubbles: true, auto: !reduced, ready: false, view: "hero" };

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  } catch (err) {
    showFallback("This browser could not start WebGL.");
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.setClearColor(0x000000, 0);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 0.05, 30);
  camera.position.set(...PRESETS.hero.pos);

  let pmrem;
  try {
    pmrem = new THREE.PMREMGenerator(renderer);
    const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
    scene.environment = envRT.texture;
    scene.environmentIntensity = 0.3;
  } catch (err) {
    pmrem = null;
  }

  const hemi = new THREE.HemisphereLight(0xc4e3d2, 0x0b120d, 0.45);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff0dc, 1.6);
  key.position.set(-1.5, 2.4, 2.2);
  scene.add(key);
  const fill = new THREE.DirectionalLight(0xa9d5f2, 0.5);
  fill.position.set(2.2, 1.0, 1.2);
  scene.add(fill);
  const rim = new THREE.DirectionalLight(0xbfe0ff, 1.05);
  rim.position.set(1.2, 1.8, -2.2);
  scene.add(rim);
  const under = new THREE.DirectionalLight(0x8fb6a0, 0.28);
  under.position.set(0.2, -1.0, 1.4);
  scene.add(under);
  const coreGlow = new THREE.PointLight(0xffb25c, 1.5, 1.1, 2);
  coreGlow.position.set(0, 0.46, 0);
  scene.add(coreGlow);
  const baseGlow = new THREE.PointLight(0x9ed7c1, 0.35, 0.7, 2);
  baseGlow.position.set(0, 0.13, 0.34);
  scene.add(baseGlow);

  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.enablePan = false;
  controls.minDistance = 0.55;
  controls.maxDistance = 3.8;
  controls.minPolarAngle = 0.12;
  controls.maxPolarAngle = 1.7;
  controls.rotateSpeed = 0.72;
  controls.zoomSpeed = 0.8;
  controls.target.set(...PRESETS.hero.target);
  controls.autoRotate = state.auto;
  controls.autoRotateSpeed = 0.55;
  controls.update();

  // Simple transparent materials keep the core readable in every browser.
  const glassMat = new THREE.MeshPhysicalMaterial({
    color: 0xc6ebdb, metalness: 0, roughness: 0.06, transparent: true, opacity: 0.13,
    depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.25, clearcoat: 1, clearcoatRoughness: 0.04,
  });
  const quartzMat = new THREE.MeshPhysicalMaterial({
    color: 0xe7fff4, metalness: 0, roughness: 0.08, transparent: true, opacity: 0.12,
    depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.4,
  });
  const polyMat = new THREE.MeshPhysicalMaterial({
    color: 0xd9ebe4, metalness: 0, roughness: 0.1, transparent: true, opacity: 0.24,
    depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.2,
  });
  const liquidMat = new THREE.MeshPhysicalMaterial({
    color: 0x246b1f, metalness: 0, roughness: 0.34, transparent: true, opacity: 0.58, depthWrite: false, envMapIntensity: 0.85,
    side: THREE.DoubleSide, clearcoat: 0.42, clearcoatRoughness: 0.2, emissive: 0x0a2408, emissiveIntensity: 0.42,
  });
  const meniscusMat = liquidMat.clone();
  meniscusMat.opacity = 0.8;

  let root = null;
  const found = { glass: [], liquid: [], bubbles: [], diffuser: [], leds: [], screens: [] };
  let tween = null;
  let visible = true;

  function showFallback(message) {
    if (loading) loading.hidden = true;
    if (fallback) fallback.hidden = false;
    if (status) status.textContent = message;
    window.__pbr1 = Object.assign(window.__pbr1 || {}, { ready: false, error: message });
  }

  function applyVisibility() {
    const showShell = !state.cutaway;
    found.glass.forEach((o) => { o.visible = showShell; });
    found.liquid.forEach((o) => { o.visible = showShell; });
    found.diffuser.forEach((o) => { o.visible = showShell; });
    found.bubbles.forEach((o) => {
      const isFoam = baseName(o.name) === "Foam_Surface";
      o.visible = state.bubbles && (!isFoam || showShell);
    });
    for (const m of found.leds) m.emissiveIntensity = state.cutaway ? 3.2 : 2.2;
    if (ui.cutaway) ui.cutaway.setAttribute("aria-pressed", String(state.cutaway));
    if (ui.bubbles) ui.bubbles.setAttribute("aria-pressed", String(state.bubbles));
  }

  function updateUi() {
    if (ui.auto) ui.auto.setAttribute("aria-pressed", String(state.auto));
    ui.views.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === state.view)));
  }

  function flyTo(name) {
    const preset = PRESETS[name];
    if (!preset) return;
    state.view = name;
    const toPos = new THREE.Vector3(...preset.pos);
    const toTarget = new THREE.Vector3(...preset.target);
    if (reduced) {
      camera.position.copy(toPos);
      controls.target.copy(toTarget);
      controls.update();
      tween = null;
    } else {
      tween = {
        t0: performance.now(), dur: 780,
        fromPos: camera.position.clone(), toPos,
        fromTarget: controls.target.clone(), toTarget,
      };
    }
    updateUi();
  }

  function onLoaded(gltf) {
    root = gltf.scene;
    scene.add(root);
    const ledMats = new Map();
    root.traverse((obj) => {
      if (!obj.isMesh) return;
      obj.frustumCulled = true;
      const base = baseName(obj.name);
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      mats.forEach((mat) => {
        if (!mat) return;
        const mname = baseName(mat.name);
        if (base === "Glass_Vessel") {
          obj.material = glassMat;
          obj.renderOrder = 6;
          return;
        }
        if (base === "Liquid_Culture") {
          obj.material = liquidMat;
          obj.renderOrder = 2;
          return;
        }
        if (base === "Liquid_Meniscus") {
          obj.material = meniscusMat;
          obj.renderOrder = 3;
          return;
        }
        if (base === "Core_Diffuser") {
          mat.emissive = new THREE.Color(0xffb25c);
          mat.emissiveIntensity = 2.6;
          mat.roughness = 0.5;
          mat.transparent = false;
          mat.depthWrite = true;
          obj.renderOrder = 1;
          return;
        }
        if (base === "OLED_Screen" || mname.startsWith("OLED")) {
          obj.material = mat;
          mat.emissive = new THREE.Color(0xffffff);
          mat.emissiveMap = mat.map || mat.emissiveMap || null;
          mat.emissiveIntensity = 1.25;
          mat.toneMapped = false;
          found.screens.push(obj);
          return;
        }
        if (mname === "Quartz_Sleeve") {
          obj.material = quartzMat;
          obj.renderOrder = 5;
          return;
        }
        if (mname === "Polycarbonate_Clear") {
          obj.material = polyMat;
          obj.renderOrder = 3;
          return;
        }
        if (mname.startsWith("LED_") || mname === "OD_680nm_Emitter" || mname === "OD_850nm_Emitter" || mname === "Camera_RingLight") {
          if (!ledMats.has(mat)) {
            mat.emissiveIntensity = 2.2;
            ledMats.set(mat, true);
            found.leds.push(mat);
          }
        }
        if (base === "Bubble_Curtain" || base === "Foam_Surface") {
          mat.emissiveIntensity = 0.9;
          mat.roughness = Math.min(mat.roughness ?? 0.2, 0.25);
        }
      });
      if (base === "Glass_Vessel") found.glass.push(obj);
      else if (base === "Liquid_Culture" || base === "Liquid_Meniscus") found.liquid.push(obj);
      else if (base === "Bubble_Curtain" || base === "Foam_Surface") found.bubbles.push(obj);
      else if (base === "Core_Diffuser") found.diffuser.push(obj);
    });
    let meshCount = 0;
    root.traverse((o) => { if (o.isMesh) meshCount += 1; });
    state.ready = true;
    if (loading) loading.hidden = true;
    applyVisibility();
    updateUi();
    if (status) status.textContent = `Loaded · ${meshCount} mesh parts · drag to orbit, scroll to zoom`;
    window.__pbr1 = Object.assign(window.__pbr1 || {}, { ready: true, meshCount, renderer: "three", toggles: { ...state } });
    renderFrame();
  }

  applyVisibility();
  updateUi();

  const loader = new GLTFLoader();
  loader.load(
    GLB_URL,
    onLoaded,
    (ev) => {
      if (!loadingText) return;
      if (ev && ev.total) loadingText.textContent = `Loading PBR-1 model · ${Math.round((ev.loaded / ev.total) * 100)}%`;
      else if (ev && ev.loaded) loadingText.textContent = `Loading PBR-1 model · ${(ev.loaded / 1048576).toFixed(1)} MB`;
    },
    (err) => {
      console.warn("PBR-1 GLB failed to load", err);
      showFallback("The 3D model could not load here. Use the render gallery below or download the GLB.");
    }
  );

  // Controls
  if (ui.cutaway) {
    ui.cutaway.addEventListener("click", () => {
      state.cutaway = !state.cutaway;
      applyVisibility();
      if (window.__pbr1) window.__pbr1.toggles = { ...state };
      renderFrame();
    });
  }
  if (ui.bubbles) {
    ui.bubbles.addEventListener("click", () => {
      state.bubbles = !state.bubbles;
      applyVisibility();
      if (window.__pbr1) window.__pbr1.toggles = { ...state };
      renderFrame();
    });
  }
  if (ui.auto) {
    ui.auto.addEventListener("click", () => {
      state.auto = !state.auto;
      controls.autoRotate = state.auto;
      updateUi();
      if (window.__pbr1) window.__pbr1.toggles = { ...state };
    });
  }
  if (ui.reset) {
    ui.reset.addEventListener("click", () => {
      state.cutaway = false;
      state.bubbles = true;
      state.auto = !reduced;
      controls.autoRotate = state.auto;
      applyVisibility();
      flyTo("hero");
      updateUi();
      if (window.__pbr1) window.__pbr1.toggles = { ...state };
    });
  }
  ui.views.forEach((btn) => {
    btn.addEventListener("click", () => flyTo(btn.dataset.view));
  });
  controls.addEventListener("start", () => { tween = null; });

  function resize() {
    const rect = stage.getBoundingClientRect();
    const w = Math.max(260, Math.round(rect.width));
    const h = Math.max(320, Math.round(rect.height));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // On narrow portrait stages, pull the camera back slightly so the full unit fits.
    camera.fov = camera.aspect < 0.78 ? 30 : 26;
    camera.updateProjectionMatrix();
  }
  if ("ResizeObserver" in window) new ResizeObserver(resize).observe(stage);
  else window.addEventListener("resize", resize);
  resize();

  if ("IntersectionObserver" in window) {
    new IntersectionObserver((entries) => {
      for (const e of entries) visible = e.isIntersecting;
    }, { threshold: 0.02 }).observe(stage);
  }

  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  function renderFrame() {
    if (tween) {
      const k = Math.min(1, (performance.now() - tween.t0) / tween.dur);
      const e = ease(k);
      camera.position.lerpVectors(tween.fromPos, tween.toPos, e);
      controls.target.lerpVectors(tween.fromTarget, tween.toTarget, e);
      if (k >= 1) tween = null;
    }
    controls.update();
    renderer.render(scene, camera);
  }

  function loop() {
    requestAnimationFrame(loop);
    if (!visible || document.hidden) return;
    renderFrame();
  }
  requestAnimationFrame(loop);

  window.__pbr1 = Object.assign(window.__pbr1 || {}, {
    ready: false,
    stage: (name) => { if (PRESETS[name]) flyTo(name); },
    toggle: (which) => { if (ui[which]) ui[which].click(); },
    getState: () => ({ ...state, camera: camera.position.toArray(), target: controls.target.toArray() }),
  });
}
