// HDR post pipeline built directly on WebGL2 render targets.
// Scene -> HDR RT (linear, RGBA16F + depth texture) -> bloom / DOF blur chains -> final composite.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

const VERT = /* glsl */`
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}`;

const BRIGHT_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
uniform vec2 uTexel;
uniform float uThreshold;
uniform float uKnee;
vec3 fetch(vec2 uv) {
  vec3 c = texture2D(tDiffuse, uv).rgb;
  return min(c, vec3(24.0));
}
void main() {
  vec3 c = fetch(vUv + uTexel * vec2(-0.5, -0.5)) + fetch(vUv + uTexel * vec2(0.5, -0.5))
         + fetch(vUv + uTexel * vec2(-0.5, 0.5)) + fetch(vUv + uTexel * vec2(0.5, 0.5));
  c *= 0.25;
  float br = max(c.r, max(c.g, c.b));
  float soft = clamp(br - uThreshold + uKnee, 0.0, 2.0 * uKnee);
  soft = soft * soft / (4.0 * uKnee + 1e-5);
  float contrib = max(soft, br - uThreshold) / max(br, 1e-5);
  gl_FragColor = vec4(c * contrib, 1.0);
}`;

const BLUR_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
uniform vec2 uDir; // texel step * radius
vec3 T(vec2 uv) { return texture2D(tDiffuse, uv).rgb; }
void main() {
  vec3 c = T(vUv) * 0.2270270270;
  c += (T(vUv + uDir * 1.3846153846) + T(vUv - uDir * 1.3846153846)) * 0.3162162162;
  c += (T(vUv + uDir * 3.2307692308) + T(vUv - uDir * 3.2307692308)) * 0.0702702703;
  gl_FragColor = vec4(c, 1.0);
}`;

const DOWN_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
uniform vec2 uTexel;
void main() {
  vec3 c = texture2D(tDiffuse, vUv + uTexel * vec2(-0.5, -0.5)).rgb
         + texture2D(tDiffuse, vUv + uTexel * vec2( 0.5, -0.5)).rgb
         + texture2D(tDiffuse, vUv + uTexel * vec2(-0.5,  0.5)).rgb
         + texture2D(tDiffuse, vUv + uTexel * vec2( 0.5,  0.5)).rgb;
  gl_FragColor = vec4(min(c * 0.25, vec3(24.0)), 1.0);
}`;

const COPY_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
void main() { gl_FragColor = vec4(texture2D(tDiffuse, vUv).rgb, 1.0); }`;

const FINAL_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tScene;
uniform sampler2D tDof;
uniform sampler2D tBloomA;
uniform sampler2D tBloomC;
uniform sampler2D tDepth;
uniform vec2 uRes;
uniform float uTime;
uniform float uSeed;
uniform float uBloom;      // 0 / 1
uniform float uDof;        // 0 / 1
uniform float uGrade;      // 0..1
uniform float uCA;         // 0..1
uniform float uGrain;      // 0 / 1
uniform float uVig;        // 0 / 1
uniform float uFilmic;     // 0 / 1
uniform float uExposure;
uniform float uBloomAmt;
uniform float uNear;
uniform float uFar;
uniform float uFocus;
uniform float uGrainAmt;
uniform float uVigAmt;
uniform float uCAAmt;
uniform float uFlash;

float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

vec3 sceneCA(vec2 uv, float amt) {
  if (amt <= 0.0) return texture2D(tScene, uv).rgb;
  vec2 c = uv - 0.5;
  float r2 = dot(c, c);
  vec2 off = c * r2 * amt;
  float cr = texture2D(tScene, clamp(uv + off, vec2(0.001), vec2(0.999))).r;
  float cg = texture2D(tScene, clamp(uv, vec2(0.001), vec2(0.999))).g;
  float cb = texture2D(tScene, clamp(uv - off, vec2(0.001), vec2(0.999))).b;
  return vec3(cr, cg, cb);
}

float linearDepth(float d) {
  float z = d * 2.0 - 1.0;
  return (2.0 * uNear * uFar) / (uFar + uNear - z * (uFar - uNear));
}

vec3 aces(vec3 x) {
  // ACES filmic (Narkowicz fit) with a gentle pre-exposure
  x = max(x, vec3(0.0));
  return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

vec3 lin2srgb(vec3 c) {
  c = clamp(c, 0.0, 1.0);
  return mix(12.92 * c, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c));
}

void main() {
  float ca = uCA * uCAAmt;
  vec3 col = sceneCA(vUv, ca);

  if (uDof > 0.5) {
    float d = texture2D(tDepth, vUv).x;
    float z = linearDepth(d);
    // Only the far skyline / billboard plane and very close debris fall out of focus;
    // the shopfronts and signs (about 7-13 m) stay crisp enough to read.
    float farCoc = smoothstep(uFocus + 5.4, uFocus + 14.5, z) * 0.88;
    float nearCoc = (1.0 - smoothstep(uFocus - 4.5, uFocus - 3.0, z)) * 0.38;
    vec2 cc = vUv - vec2(0.5, 0.43);
    float centre = smoothstep(0.16, 0.44, length(cc * vec2(1.0, 0.72)));
    float coc = clamp(max(farCoc, nearCoc) * mix(0.6, 1.0, centre), 0.0, 0.82);
    vec3 blur = texture2D(tDof, vUv).rgb;
    col = mix(col, blur, coc * uDof);
  }

  if (uBloom > 0.5) {
    vec3 b = texture2D(tBloomA, vUv).rgb * 0.52 + texture2D(tBloomC, vUv).rgb * 0.80;
    col += b * uBloomAmt * uBloom;
  }

  col *= uExposure;

  if (uFilmic > 0.5) {
    col = aces(col);
    // -- cinematic grade (uGrade = 0 still leaves a neutral filmic base) --
    float g = uGrade;
    if (g > 0.001) {
      // contrast around a filmic mid-grey pivot
      vec3 gc = col;
      gc = (gc - 0.36) * 1.15 + 0.36;
      gc = max(gc, vec3(0.0));
      float l = dot(gc, vec3(0.2126, 0.7152, 0.0722));
      // saturation
      gc = mix(vec3(l), gc, 1.19);
      // split tone: teal/indigo in shadows, amber-pink in the highlights
      float sh = 1.0 - smoothstep(0.02, 0.42, l);
      float hi = smoothstep(0.46, 0.95, l);
      gc += vec3(-0.020, 0.016, 0.050) * sh;
      gc += vec3(0.050, 0.018, -0.020) * hi;
      // deep-blue lift instead of grey blacks, slight cool-magenta bias
      gc = gc * vec3(1.018, 0.995, 1.028) + vec3(0.004, 0.006, 0.012);
      gc = mix(gc, clamp(gc, 0.0, 1.0), g);
      col = clamp(gc, 0.0, 1.0);
    }
  } else {
    col = clamp(col, 0.0, 1.0);
  }

  col = lin2srgb(col);

  if (uVig > 0.5) {
    vec2 vc = (vUv - 0.5) * vec2(1.02, 0.94);
    float vr = length(vc) * 1.62;
    float vig = smoothstep(0.44, 1.04, vr);
    col *= 1.0 - uVigAmt * vig;
  }

  if (uGrain > 0.5) {
    vec2 px = floor(vUv * uRes);
    float n1 = hash12(px + vec2(uSeed * 13.31, uSeed * 7.17));
    float n2 = hash12(px * 1.73 + vec2(uSeed * 3.71 + 19.0, uSeed * 11.37 + 5.0));
    float n3 = hash12(px * 0.51 + vec2(uSeed * 5.13 + 3.0, uSeed * 21.9 + 7.0));
    float grain = (n1 + n2 * 0.62 + n3 * 0.38) / 2.0 - 0.5; // roughly -0.5..0.5
    float lum = dot(col, vec3(0.2126, 0.7152, 0.0722));
    float amp = uGrainAmt * (0.42 + 0.72 * (1.0 - abs(lum - 0.40) * 1.25));
    col += grain * amp * vec3(0.97, 0.99, 1.04);
    // a tiny trace of chroma noise
    col.r += (n3 - 0.5) * amp * 0.05;
    col.b -= (n2 - 0.5) * amp * 0.045;
  }

  // white-hot beat flash for the reveal hit (subtle, only UI-driven)
  col += uFlash * vec3(1.0, 0.96, 0.82);

  gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}`;

function makeRT(w, h, { depth = false, depthTex = false } = {}) {
  const rt = new THREE.WebGLRenderTarget(w, h, {
    type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter,
    depthBuffer: depth, stencilBuffer: false, generateMipmaps: false,
  });
  if (depthTex) {
    rt.depthTexture = new THREE.DepthTexture(w, h);
    rt.depthTexture.format = THREE.DepthFormat;
    rt.depthTexture.type = THREE.UnsignedIntType;
    rt.depthTexture.minFilter = THREE.NearestFilter;
    rt.depthTexture.magFilter = THREE.NearestFilter;
  }
  rt.texture.colorSpace = THREE.NoColorSpace;
  return rt;
}

function shader(frag, uniforms) {
  return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false });
}

export class PostPipeline {
  constructor(renderer, W, H, renderScale = 1) {
    this.renderer = renderer; this.W = W; this.H = H;
    // The scene is rendered at SW x SH (renderScale) and upscaled in the final composite; the DOM overlay is always full res.
    const SW = this.SW = Math.round(W * renderScale), SH = this.SH = Math.round(H * renderScale);
    this.sceneRT = makeRT(SW, SH, { depth: true, depthTex: true });
    this.sceneRT.texture.colorSpace = THREE.NoColorSpace;
    this.reflectionRT = makeRT(Math.round(SW * 0.48), Math.round(SH * 0.48), { depth: true });
    this.reflectionRT.texture.colorSpace = THREE.NoColorSpace;

    const hw = Math.round(SW / 2), hh = Math.round(SH / 2), qw = Math.round(SW / 4), qh = Math.round(SH / 4);
    this.half = [makeRT(hw, hh), makeRT(hw, hh)];
    this.quarter = [makeRT(qw, qh), makeRT(qw, qh)];
    this.dofRT = [makeRT(hw, hh), makeRT(hw, hh)];
    this.dim = { hw, hh, qw, qh };

    this.matBright = shader(BRIGHT_FRAG, { tDiffuse: { value: null }, uTexel: { value: new THREE.Vector2() }, uThreshold: { value: 0.82 }, uKnee: { value: 0.42 } });
    this.matBlur = shader(BLUR_FRAG, { tDiffuse: { value: null }, uDir: { value: new THREE.Vector2() } });
    this.matDown = shader(DOWN_FRAG, { tDiffuse: { value: null }, uTexel: { value: new THREE.Vector2() } });
    this.matCopy = shader(COPY_FRAG, { tDiffuse: { value: null } });
    this.matFinal = shader(FINAL_FRAG, {
      tScene: { value: this.sceneRT.texture }, tDof: { value: this.dofRT[0].texture },
      tBloomA: { value: this.half[0].texture }, tBloomC: { value: this.quarter[0].texture },
      tDepth: { value: this.sceneRT.depthTexture },
      uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uSeed: { value: 0 },
      uBloom: { value: 0 }, uDof: { value: 0 }, uGrade: { value: 0 }, uCA: { value: 0 }, uGrain: { value: 0 }, uVig: { value: 0 },
      uFilmic: { value: 0 }, uExposure: { value: 1.0 }, uBloomAmt: { value: 0.9 },
      uNear: { value: 0.08 }, uFar: { value: 140.0 }, uFocus: { value: 5.0 },
      uGrainAmt: { value: 0.115 }, uVigAmt: { value: 0.34 }, uCAAmt: { value: 0.017 }, uFlash: { value: 0 },
    });
    this.quad = new FullScreenQuad(this.matFinal);
  }

  _draw(mat, target) {
    this.quad.material = mat;
    this.renderer.setRenderTarget(target);
    this.quad.render(this.renderer);
  }

  // Scene has already been rendered into sceneRT (call renderScene()).
  renderScene(scene, camera) {
    const r = this.renderer;
    r.setRenderTarget(this.sceneRT);
    r.clear();
    r.render(scene, camera);
  }

  // flags: {bloom, dof, grade, ca, grain, vig, filmic, exposure, bloomAmt, time, frame, focus, flash}
  finish(flags) {
    const r = this.renderer, { hw, hh, qw, qh } = this.dim;
    if (flags.bloom) {
      // bright threshold + downsample to half
      this.matBright.uniforms.tDiffuse.value = this.sceneRT.texture;
      this.matBright.uniforms.uTexel.value.set(1 / this.SW, 1 / this.SH);
      this.matBright.uniforms.uThreshold.value = flags.bloomThreshold ?? 0.82;
      this._draw(this.matBright, this.half[0]);
      // half blur H -> temp, V -> half[0]
      this.matBlur.uniforms.tDiffuse.value = this.half[0].texture; this.matBlur.uniforms.uDir.value.set(1 / hw, 0); this._draw(this.matBlur, this.half[1]);
      this.matBlur.uniforms.tDiffuse.value = this.half[1].texture; this.matBlur.uniforms.uDir.value.set(0, 1 / hh); this._draw(this.matBlur, this.half[0]);
      // quarter
      this.matDown.uniforms.tDiffuse.value = this.half[0].texture; this.matDown.uniforms.uTexel.value.set(1 / hw, 1 / hh); this._draw(this.matDown, this.quarter[0]);
      // two larger blur iterations for a wide, soft falloff
      for (let i = 0; i < 2; i++) {
        const rad = i === 0 ? 1.0 : 1.7;
        this.matBlur.uniforms.tDiffuse.value = this.quarter[0].texture; this.matBlur.uniforms.uDir.value.set(rad / qw, 0); this._draw(this.matBlur, this.quarter[1]);
        this.matBlur.uniforms.tDiffuse.value = this.quarter[1].texture; this.matBlur.uniforms.uDir.value.set(0, rad / qh); this._draw(this.matBlur, this.quarter[0]);
      }
    }
    if (flags.dof) {
      // half-res downsample then two separable Gaussian blurs
      this.matDown.uniforms.tDiffuse.value = this.sceneRT.texture; this.matDown.uniforms.uTexel.value.set(1 / this.SW, 1 / this.SH); this._draw(this.matDown, this.dofRT[0]);
      const pairs = [[1.25, 1.25], [2.8, 2.8], [3.2, 3.2]];
      for (const [rx, ry] of pairs) {
        this.matBlur.uniforms.tDiffuse.value = this.dofRT[0].texture; this.matBlur.uniforms.uDir.value.set(rx / hw, 0); this._draw(this.matBlur, this.dofRT[1]);
        this.matBlur.uniforms.tDiffuse.value = this.dofRT[1].texture; this.matBlur.uniforms.uDir.value.set(0, ry / hh); this._draw(this.matBlur, this.dofRT[0]);
      }
    }
    const u = this.matFinal.uniforms;
    u.tScene.value = this.sceneRT.texture; u.tDof.value = this.dofRT[0].texture; u.tDepth.value = this.sceneRT.depthTexture;
    u.tBloomA.value = this.half[0].texture; u.tBloomC.value = this.quarter[0].texture;
    u.uBloom.value = flags.bloom ? 1 : 0; u.uDof.value = flags.dof ? 1 : 0;
    u.uGrade.value = flags.grade ? 1 : 0; u.uCA.value = flags.ca ? 1 : 0;
    u.uGrain.value = flags.grain ? 1 : 0; u.uVig.value = flags.vig ? 1 : 0;
    u.uFilmic.value = flags.filmic ? 1 : 0; u.uExposure.value = flags.exposure ?? 1.0;
    u.uBloomAmt.value = flags.bloomAmt ?? 0.9; u.uFocus.value = flags.focus ?? 5.0;
    u.uSeed.value = flags.seed ?? 0; u.uTime.value = flags.time ?? 0; u.uFlash.value = flags.flash ?? 0;
    u.uGrainAmt.value = flags.grainAmt ?? 0.115; u.uVigAmt.value = flags.vigAmt ?? 0.34; u.uCAAmt.value = flags.caaAmt ?? 0.017;
    this._draw(this.matFinal, null);
  }
}
