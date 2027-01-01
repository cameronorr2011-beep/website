// Editorial copy for FizzArcade pages.
//
// GameMonetize feed descriptions are shared by every site that embeds a game,
// so FizzArcade does not publish them. This module writes its own notes from
// facts we hold: title, shelves, tags, two-player flag, the developer's
// controls text, the frame size and the snapshot date. Output is deterministic
// (a hash of the slug selects a phrasing variant), so builds stay byte-identical.

import { titleCaseTag, truncate } from './text.mjs';

export function hashString(value) {
  let h = 2166136261;
  const text = String(value ?? '');
  for (let i = 0; i < text.length; i += 1) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}

function listJoin(items) {
  const list = items.map((x) => String(x ?? '').trim()).filter(Boolean);
  if (!list.length) return '';
  if (list.length === 1) return list[0];
  return `${list.slice(0, -1).join(', ')} and ${list[list.length - 1]}`;
}

function capitalise(value) {
  const text = String(value ?? '');
  return text ? text.charAt(0).toUpperCase() + text.slice(1) : text;
}

// Tags that name the format, the site or a shelf already shown next to the
// game do not add information, so they stay out of the written copy.
const GENERIC_TAGS = new Set([
  'game', 'games', 'html5', 'html5 games', 'mobile', 'desktop', 'pc', 'android', 'ios',
  'webgl', 'unity', 'free', 'online', 'browser', 'phone', 'tablet', 'keyboard', 'mouse',
  'touch', '1 player', '1 player games', '2 player', '2 player games', '.io', '.io games',
  'play', 'fun', 'funny', 'new', 'hot', 'popular', 'best', 'boys', 'girls', 'kids',
  'multiplayer', 'single player',
]);

const TAG_LABELS = { ai: 'AI', fps: 'FPS', rpg: 'RPG', '3d': '3D', '2d': '2D', io: '.io', html5: 'HTML5' };

function cleanTags(game, c, collectionBySlug) {
  // Genre tags that repeat a shelf name (Action, Racing, Car) add nothing:
  // the shelf is already named right next to the game.
  const shelfNames = new Set(Object.values(collectionBySlug || {}).map((shelf) => shelf.name.toLowerCase()));
  shelfNames.add(c.name.toLowerCase());
  const seen = new Set();
  const out = [];
  for (const raw of game.tags || []) {
    const titled = titleCaseTag(raw);
    const lowRaw = titled.toLowerCase();
    if (!titled || GENERIC_TAGS.has(lowRaw)) continue;
    const base = titled.replace(/\s+games?$/i, '').trim();
    const trimmed = TAG_LABELS[base.toLowerCase()] || base;
    const low = trimmed.toLowerCase();
    if (!trimmed || trimmed.length > 22) continue;
    if (GENERIC_TAGS.has(low) || shelfNames.has(low)) continue;
    if (seen.has(low)) continue;
    seen.add(low);
    out.push(trimmed);
  }
  return out.slice(0, 3);
}

function extraCollections(game, c, collectionBySlug) {
  return (game.collections || [])
    .filter((slug) => slug !== c.slug && collectionBySlug[slug])
    .map((slug) => collectionBySlug[slug].name);
}

export function isTwoPlayer(game) {
  if (game.twoPlayer) return true;
  return (game.tags || []).some((tag) => /^(2|two)\s*player(\s*games)?$/i.test(String(tag).trim()));
}

function controlInfo(text) {
  const t = String(text || '').toLowerCase();
  const modes = [];
  if (/keyboard|\bkeys?\b|arrow|wasd|w a s d|\bspace\b|\bshift\b|\benter\b|\bctrl\b|\besc\b|\bpress [a-z0-9]\b|\bhold [a-z0-9]\b/.test(t)) modes.push('keyboard');
  if (/mouse|click/.test(t)) modes.push('mouse');
  if (/tap|touch|finger|swipe|drag|screen|joystick|mobile|phone|tablet/.test(t)) modes.push('touch');
  const marks = [];
  if (/wasd|w a s d/.test(t)) marks.push('WASD');
  if (/arrow/.test(t)) marks.push('arrow keys');
  if (/\bspace\b/.test(t)) marks.push('Space');
  if (/mouse/.test(t)) marks.push('the mouse');
  if (/\bclick\b/.test(t)) marks.push('mouse clicks');
  if (/swipe/.test(t)) marks.push('swipes');
  if (/drag/.test(t)) marks.push('dragging');
  const seen = new Set();
  let uniqMarks = marks.filter((m) => (seen.has(m) ? false : (seen.add(m), true)));
  if (uniqMarks.includes('mouse clicks')) uniqMarks = uniqMarks.filter((m) => m !== 'the mouse');
  return { modes, marks: uniqMarks.slice(0, 4) };
}

function controlSentence(game) {
  const info = controlInfo(game.instructions);
  if (!info.modes.length) {
    return 'The developer does not list separate controls, so try the mouse, the keyboard or the on-screen buttons.';
  }
  const marks = info.marks.length ? `, with ${listJoin(info.marks)}` : '';
  return `The developer lists ${listJoin(info.modes)} controls${marks}.`;
}

function frameInfo(game) {
  const w = Number(game.width) || 0;
  const h = Number(game.height) || 0;
  if (!w || !h) return { kind: '', sentence: '', label: '' };
  const ratio = w / h;
  if (ratio <= 0.8) {
    return {
      kind: 'portrait',
      sentence: `The frame is ${w} by ${h}, a tall layout that suits a phone held upright.`,
      label: `Portrait (${w} x ${h})`,
    };
  }
  if (ratio >= 1.2) {
    return {
      kind: 'landscape',
      sentence: `The frame is ${w} by ${h}, a wide layout that works best in landscape or fullscreen.`,
      label: `Landscape (${w} x ${h})`,
    };
  }
  return {
    kind: 'square',
    sentence: `The frame is ${w} by ${h}, a nearly square layout that fits either orientation.`,
    label: `Square (${w} x ${h})`,
  };
}

export function gameMetaTitle(game, c) {
  const long = `${game.title} - Play Free ${c.name} Game Online | FizzArcade`;
  if (long.length <= 68) return long;
  const mid = `${game.title} - Free ${c.name} Game | FizzArcade`;
  if (mid.length <= 72) return mid;
  return `${game.title} | FizzArcade`;
}

export function gameMetaDescription(game, c, collectionBySlug) {
  const tags = cleanTags(game, c, collectionBySlug);
  const tagText = tags.length ? listJoin(tags.slice(0, 2)) : '';
  const tw = isTwoPlayer(game);
  const templates = [
    `Play ${game.title} free online at FizzArcade. A ${c.name} browser game${tw ? ' for two players' : ''}${tagText ? ` with ${tagText} themes` : ''}, plus controls, tips and similar games.`,
    `${game.title} is a free ${c.name} game you play in your browser${tw ? ' with a friend' : ''}${tagText ? ` (${tagText})` : ''}. See controls, tips and related games at FizzArcade. No download.`,
    `Play ${game.title} in your browser for free. A ${c.name} game${tw ? ' for 2 players' : ''}${tagText ? ` tagged ${tagText}` : ''} at FizzArcade, with controls and picks to play next.`,
  ];
  let meta = templates[hashString(game.slug) % templates.length];
  if (meta.length < 100) meta = `${meta.replace(/\.$/, '')}. No download or sign-up needed.`;
  if (meta.length > 158) meta = truncate(meta, 158);
  return meta;
}

export function gameAbout(game, c, collectionBySlug) {
  const seed = hashString(`${game.slug}|about`);
  const tw = isTwoPlayer(game);
  const tags = cleanTags(game, c, collectionBySlug);
  const tagText = listJoin(tags);
  const extra = extraCollections(game, c, collectionBySlug);
  const extraList = listJoin(extra);
  const catLower = c.name.toLowerCase();
  const p1s = [
    `${game.title} is a free ${catLower} browser game on FizzArcade${tw ? ', listed for two players' : ''}. You will find it in the ${c.name} shelf${extra.length ? ` and in ${extraList}` : ''}${tagText ? `, tagged ${tagText}` : ''}.`,
    `In FizzArcade's ${c.name} shelf, ${game.title} is a browser game you can play without a download${tw ? ' and share with a second player' : ''}. Its listing${tagText ? ` carries tags such as ${tagText}` : ` sits beside the other ${catLower} games`}${extra.length ? `, and it also sits in ${extraList}` : ''}.`,
    `${game.title} joins the ${c.name} shelf at FizzArcade${tw ? ' as a two-player option' : ''}. It is a free ${catLower} game that runs inside a web page${tagText ? `, with tags that include ${tagText}` : ''}${extra.length ? `, and appears in ${extraList} too` : ''}.`,
  ];
  const ctrl = controlSentence(game);
  const frame = frameInfo(game);
  const p2s = [
    `Press Play and the official GameMonetize frame opens in the page. ${ctrl} ${frame.sentence}`,
    `Nothing loads until you press Play, which keeps the page light. ${ctrl} ${frame.sentence}`,
    `Start it with the Play button above; the game then loads from GameMonetize in place. ${ctrl} ${frame.sentence}`,
  ];
  const p1 = p1s[seed % p1s.length];
  const p2 = p2s[hashString(`${game.slug}|about2`) % p2s.length];
  return [p1, p2.replace(/\s+/g, ' ').trim()];
}

export function gameFacts(game, c, collectionBySlug, ctx) {
  const info = controlInfo(game.instructions);
  const frame = frameInfo(game);
  const extra = extraCollections(game, c, collectionBySlug);
  const tw = isTwoPlayer(game);
  const rows = [];
  rows.push(`<strong>Shelf:</strong> ${c.name}${extra.length ? `, also ${listJoin(extra)}` : ''}`);
  rows.push(`<strong>Players:</strong> ${tw ? '2 players' : '1 player'}`);
  rows.push(`<strong>Controls:</strong> ${info.modes.length ? info.modes.map(capitalise).join(', ') : 'Not listed by the developer'}`);
  if (frame.label) rows.push(`<strong>Screen:</strong> ${frame.kind}, ${Number(game.width)} x ${Number(game.height)}`);
  rows.push(`<strong>Listing:</strong> GameMonetize catalog, checked ${ctx.date}`);
  return rows;
}

export function gameFaqExtra(game, c, collectionBySlug) {
  const tags = cleanTags(game, c, collectionBySlug);
  const tagText = listJoin(tags);
  const extra = extraCollections(game, c, collectionBySlug);
  return {
    q: `What kind of game is ${game.title}?`,
    a: `${game.title} is listed in FizzArcade's ${c.name} shelf${extra.length ? ` and in ${listJoin(extra)}` : ''}${tagText ? `, with tags such as ${tagText}` : ''}. It runs in your browser from the official GameMonetize frame, so there is nothing to install.`,
  };
}

export function gameFooter(game, c, ctx) {
  const cat = c.name;
  const variants = [
    `${game.title} is one of ${ctx.categoryCount} games in FizzArcade's ${cat} shelf, checked on ${ctx.date}. The notes above are written by FizzArcade; the developer keeps the game and its controls, and GameMonetize serves the frame. Try more ${cat} games or head back to the <a href="${ctx.homeHref}">Orr Biologicals homepage</a>.`,
    `FizzArcade lists ${game.title} under ${cat}. This listing was checked on ${ctx.date} and written in our own words, with the developer's controls kept as a reference. Find similar games below, browse the ${cat} shelf, or visit the <a href="${ctx.homeHref}">Orr Biologicals homepage</a>.`,
    `Page notes for ${game.title} were written by FizzArcade and checked on ${ctx.date}. The game runs from GameMonetize's official frame; names and artwork stay with the developer. More ${cat} picks sit on the ${cat} shelf, and the <a href="${ctx.homeHref}">Orr Biologicals homepage</a> stays at /homepage.`,
  ];
  return variants[hashString(`${game.slug}|foot`) % variants.length];
}

export function categoryFooter(c, count, ctx) {
  const variants = [
    `That is the full ${c.name} shelf: ${count} free browser games at FizzArcade, checked on ${ctx.date}. Every game opens in the page from the official GameMonetize frame, with controls and tips on its own page. Try a related shelf or visit the <a href="${ctx.homeHref}">Orr Biologicals homepage</a>.`,
    `FizzArcade's ${c.name} shelf holds ${count} games, reviewed on ${ctx.date}. Pick one, check its controls and press Play; nothing loads before that. More genres sit in the <a href="${ctx.categoriesHref}">category index</a>, and the <a href="${ctx.homeHref}">Orr Biologicals homepage</a> stays at /homepage.`,
    `${count} ${c.name} games are listed on this page, all checked on ${ctx.date}. Each game page explains the controls and screen shape before you start. Browse another category or return to the <a href="${ctx.homeHref}">Orr Biologicals homepage</a>.`,
  ];
  return variants[hashString(`${c.slug}|catfoot`) % variants.length];
}

export function homeEditorial(games, collections, guides) {
  return {
    heading: 'How FizzArcade works',
    paragraphs: [
      `FizzArcade is a free browser arcade with ${games.length} games across ${collections.length} shelves and ${guides.length} plain guides. Every game comes from the public GameMonetize catalog, is screened before listing, and loads only after you press Play.`,
      'Each game page tells you the shelf, the controls the developer lists and the frame shape before anything loads. Use the heart to save games on this device after you choose Accept, or search by name, genre or tag.',
      `FizzArcade is visiting the root of orrbiologicals.com for a short time. The full Orr Biologicals site, with its store, guides and research pages, stays online at the <a href="/homepage">Orr Biologicals homepage</a>.`,
    ],
  };
}

export function homeFooter(games, collections, guides, ctx) {
  return `FizzArcade is a free browser arcade with ${games.length} games in ${collections.length} categories and ${guides.length} plain guides, checked on ${ctx.date}. Game notes are written in FizzArcade's own words, and nothing loads before you press Play. The full Orr Biologicals site, including its store, is at the <a href="${ctx.homeHref}">Orr Biologicals homepage</a>.`;
}
