// Detail pass entry: builds the shared decal texture set and calls the ground, wall and life builders.
import * as TX from './textures.js';
import * as TD from './textures_detail.js';
import { buildGroundDetail } from './details_ground.js';
import { buildWallDetail } from './details_walls.js';
import { buildFixtureDetail } from './details_fixtures.js';
import { buildLifeDetail } from './details_life.js';

export function buildDetails(W) {
  const D = W.DT = {};
  const ctex = (canvas, o = {}) => TX.canvasTex(canvas, { srgb: true, wrap: false, ...o });
  D.ctex = ctex;
  D.crack = [ctex(TD.makeCrackDecal(3)), ctex(TD.makeCrackDecal(7)), ctex(TD.makeCrackDecal(11))];
  D.oil = [ctex(TD.makeOilDecal(2)), ctex(TD.makeOilDecal(5))];
  D.puddle = [TD.makePuddleCanvas(1), TD.makePuddleCanvas(2), TD.makePuddleCanvas(3), TD.makePuddleCanvas(4)];
  D.streak = [
    ctex(TD.makeStreakCanvas({ seed: 3, heavy: 1.0, moss: 0.5 })),
    ctex(TD.makeStreakCanvas({ seed: 8, heavy: 0.85, moss: 0.35 })),
    ctex(TD.makeStreakCanvas({ seed: 13, heavy: 1.15, moss: 0.65 })),
  ];
  D.baseGrime = [ctex(TD.makeBaseGrimeCanvas({ seed: 2 })), ctex(TD.makeBaseGrimeCanvas({ seed: 9 }))];
  D.manhole = ctex(TD.makeManholeCanvas(1));
  D.ring = ctex(TD.makeRingCanvas(128), { srgb: false });
  const flyerSpecs = [
    { title: 'LOST CAT', sub: 'REWARD ¥5000', accent: '#ff2f7d' },
    { title: 'UPGRADE', sub: 'EYES · REFLEXES · CREDIT', accent: '#19b5d1' },
    { title: 'ROOM 4 RENT', sub: 'CASH · NO ID · LEVEL 4', accent: '#d1471f' },
    { title: 'NOODLES', sub: 'NIGHT OWL · 24H · ¥880', accent: '#d1471f' },
    { title: 'WANTED', sub: 'K-07 · DELIVERY RUNNER', accent: '#ff2f7d' },
    { title: 'LIVE MUSIC', sub: 'VOID FM · TONIGHT 02:00', accent: '#19b5d1' },
  ];
  D.flyers = flyerSpecs.map((f, i) => ctex(TD.makeFlyerCanvas({ seed: i + 1, ...f })));
  D.stickers = {};
  for (const k of ['hazard', 'k07', 'void', 'synth', 'barcode', 'arrow', 'warn', 'price', 'round', 'live']) D.stickers[k] = ctex(TD.makeStickerCanvas(k));
  D.menu = ctex(TD.makeMenuBoardCanvas({ seed: 2 }));

  const root = W.group(W.scene, 'details');
  W.wallGlowList = [];
  W.detailAnim = [];
  buildGroundDetail(W, D, root);
  buildWallDetail(W, D, root);
  buildFixtureDetail(W, D, root);
  buildLifeDetail(W, D, root);
  W.animators.push((t, stage) => { for (const f of W.detailAnim) f(t, stage); });
}
