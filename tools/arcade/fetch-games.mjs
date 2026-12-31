#!/usr/bin/env node
// Pull the live GameMonetize catalog, screen it, check every iframe URL, and
// write the committed snapshot in tools/arcade/data/.
//
//   node tools/arcade/fetch-games.mjs           # fetch, screen and verify
//   node tools/arcade/fetch-games.mjs --dry     # print stats, write nothing
//
// No API key is needed: the GameMonetize publisher feed is public. Revenue
// tracking is configured separately through GameMonetize's publisher dashboard
// (see config.mjs).

import { writeFile, mkdir, readdir, rm } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { config } from './config.mjs';
import { collections } from './collections.mjs';
import { cleanText, cleanInstructions, slugify, titleCaseTag } from './lib/text.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DATA_DIR = path.join(HERE, 'data');
const FEED = config.gamemonetize.feedUrl;

// Feed buckets to sweep. "All" is newest-first and capped near 5,000 rows, so
// category sweeps are merged with it to reach more of the catalog.
const FEEDS = ['All', 'Action', 'Adventure', 'Arcade', 'Fighting', 'Hypercasual', 'Multiplayer', 'Puzzles', 'Racing', 'Shooting', 'Soccer', 'Sports', '2 Player', '.IO'];
const EXCLUDED_CATEGORIES = new Set(['girls', 'boys', 'cooking', 'clicker', 'kids', 'baby hazel', 'dress up']);

// Per-collection selection caps. A game can sit in more than one collection,
// so the final catalog is smaller than the sum.
const CAPS = { action: 26, 'two-player': 20, io: 18, racing: 18, car: 18, shooting: 20, puzzle: 24, sports: 16, arcade: 20, adventure: 16, fighting: 14, casual: 16 };

// Screen out content that ad networks and reviewers reject: adult, gambling,
// crypto, gore/horror, kid-directed games, and games built on someone else's
// protected characters or brands.
const BLOCK = /\b(?:casino|gambl(?:e|ing)|betting|sportsbook|roulette|blackjack|poker|lottery|jackpot|wagering|bookmaker|crypto|bitcoin|ethereum|nft|blockchain|porn|pornography|pussy|sex|sexy|nude|nudes|nudity|erotic|hentai|xxx|escort|milf|boobs|bikini|stripper|stripping|horror|scary|granny|exorcist|chainsaw|gore|gory|blood|bloody|murder|serial killer|suicide|creepy|fnaf|freddy|poppy playtime|huggy|wuggy|siren head|garten of banban|backrooms|mario|luigi|sonic|minecraft|roblox|pokemon|pikachu|among us|squid game|tetris|candy crush|flappy|spongebob|disney|elsa|barbie|spiderman|spider-man|batman|superman|iron man|hulk|naruto|goku|dragon ball|ben 10|power rangers|paw patrol|peppa|hello kitty|angry birds|plants vs zombies|subway surfers|temple run|geometry dash|clash of clans|clash royale|brawl stars|pubg|fortnite|gta|grand theft auto|call of duty|csgo|counter strike|need for speed|hot wheels|beyblade|transformers|avengers|marvel|star wars|harry potter|hogwarts|wednesday addams|rainbow friends|skibidi|brainrot|mrbeast|metal slug|crafting-?go|pet sniper|imposter|impostor|obblox|holecraft|messi|ronaldo|neymar|mbappe|toddler|preschool|kindergarten|nursery|baby|babies|kids|kid|children|child|educational|school|teacher|princess|makeup|dress up|dressup|dating|kissing|bully|bullying|holocaust|nazi|hitler|9\/11|terrorist|drugs?|weed|marijuana|vape|vaping|smoking|alcohol|beer|drunk|cocaine|heroin|meth)\b/i;

const BLOCKED_TAGS = new Set(['kids', 'educational', 'for kids', 'girls', 'dress up', 'baby', 'preschool', 'toddler', 'cooking', 'clicker']);
const JUNK_TAGS = new Set([
  'mapi games', 'free html5 games for your website', 'best games', 'best', 'amazing', 'new', '2026 games', '2025 games',
  'html5', 'unity3d', 'unity', 'webgl', 'android', 'ios', 'mobile', 'game', 'games', 'boy',
]);

async function fetchFeed(category) {
  const url = new URL(FEED);
  url.search = new URLSearchParams({ format: 'json', category, type: 'html5', popularity: 'newest', company: 'All', amount: 'All' }).toString();
  for (let attempt = 1; attempt <= 3; attempt += 1) {
    try {
      const res = await fetch(url, { signal: AbortSignal.timeout(90000), headers: { accept: 'application/json' } });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const body = await res.json();
      if (!Array.isArray(body)) throw new Error('feed did not return an array');
      console.log(`feed ${category.padEnd(11)} ${String(body.length).padStart(5)} rows`);
      return body;
    } catch (error) {
      if (attempt === 3) throw new Error(`feed ${category}: ${error.message}`);
      await new Promise((resolve) => setTimeout(resolve, 1200 * attempt));
    }
  }
  return [];
}

function normalize(raw, feedCategory) {
  const title = cleanText(raw.title);
  const description = cleanText(raw.description);
  const instructions = cleanInstructions(raw.instructions);
  const url = String(raw.url || '').trim().replace(/^http:\/\//i, 'https://');
  const tokenMatch = url.match(/^https:\/\/html5\.gamemonetize\.(?:co|com)\/([a-z0-9]{12,64})\/?$/i);
  if (!tokenMatch) return null;
  const token = tokenMatch[1];
  let thumb = String(raw.thumb || '').trim().replace(/^http:\/\//i, 'https://');
  if (!/^https:\/\/img\.gamemonetize\.com\/[a-z0-9]+\/512x384\.jpg$/i.test(thumb)) {
    thumb = `https://img.gamemonetize.com/${token}/512x384.jpg`;
  }
  const width = Number(raw.width) || 0;
  const height = Number(raw.height) || 0;
  const tags = [...new Set(String(raw.tags || '').split(',').map((tag) => cleanText(tag)).filter(Boolean))];
  return {
    id: String(raw.id || '').trim(),
    token,
    title,
    description,
    instructions,
    url: `https://html5.gamemonetize.co/${token}/`,
    thumb,
    width: width >= 200 && width <= 4096 ? width : 0,
    height: height >= 200 && height <= 4096 ? height : 0,
    tags,
    feedCategories: [feedCategory],
    category: cleanText(raw.category),
  };
}

function screen(game) {
  if (!/^\d{2,12}$/.test(game.id)) return 'bad id';
  if (game.title.length < 3 || game.title.length > 64) return 'title length';
  if (/[<>{}\\]/.test(game.title)) return 'title characters';
  if (game.description.length < 110) return 'thin description';
  if (game.instructions.length < 25) return 'thin instructions';
  const cats = game.feedCategories.map((c) => c.toLowerCase());
  if (cats.some((c) => EXCLUDED_CATEGORIES.has(c))) return 'excluded category';
  if (String(game.category).toLowerCase() === 'girls' || String(game.category).toLowerCase() === 'boys') return 'excluded category';
  if (game.tags.some((tag) => BLOCKED_TAGS.has(tag.toLowerCase()))) return 'blocked tag';
  const haystack = [game.title, game.description, game.instructions, game.tags.join(' '), game.category].join(' \n ');
  const hit = haystack.match(BLOCK);
  if (hit) return `blocked word: ${hit[0]}`;
  return null;
}

function tagSet(game) {
  return new Set(game.tags.map((tag) => tag.toLowerCase()));
}

function memberships(game) {
  const cats = new Set(game.feedCategories);
  const tags = tagSet(game);
  const text = `${game.title} ${game.category} ${game.tags.join(' ')}`.toLowerCase();
  const hasTag = (re) => [...tags].some((tag) => re.test(tag));
  const out = new Set();
  if (cats.has('Action')) out.add('action');
  // .io shelf: only games that are .io by name, by the .IO feed, or from the
  // Multiplayer feed tagged ".io Games". A loose ".io" tag alone is not enough.
  if (cats.has('.IO') || /\.io\b/i.test(game.title) || (cats.has('Multiplayer') && hasTag(/^\.io games$/))) out.add('io');
  if (cats.has('2 Player') || hasTag(/^(2|two) ?players?( games)?$/)) out.add('two-player');
  const carish = hasTag(/^(car|cars|truck|trucks|driving|driver|parking|taxi|drift|motorcycle|motorbike|monster truck|offroad|off-road|bus|bus driving)$/);
  // Car and racing both come from the Racing feed; car games carry car-ish
  // tags, so tycoon or sorting games that merely mention a car stay out.
  if (cats.has('Racing') && carish) out.add('car');
  if (cats.has('Racing') && !out.has('car')) {
    const racingText = `${game.title} ${game.description} ${game.tags.join(' ')}`.toLowerCase();
    if (/\b(rac(?:e|er|ers|ing)|kart(?:ing)?|drift(?:ing)?|rally|grand prix|time trial|lap|checkpoint|circuit|speedboat|sled|bobsled|skii?ng|downhill|motocross|bmx|stunt|burnout|nitro|turbo|traffic|highway|track)\b/.test(racingText)
      && !/\b(throw color|color path|house evolution|sort|merge)\b/i.test(game.title)) out.add('racing');
  }
  if (cats.has('Shooting')) out.add('shooting');
  if (cats.has('Puzzles') || cats.has('Bejeweled')) out.add('puzzle');
  if (cats.has('Sports') || cats.has('Soccer')) out.add('sports');
  if (cats.has('Arcade')) out.add('arcade');
  if (cats.has('Adventure')) out.add('adventure');
  if (cats.has('Fighting')) out.add('fighting');
  if (cats.has('Hypercasual')) out.add('casual');
  if (/arcade/.test(text) && !out.size) out.add('arcade');
  return out;
}

function cleanTags(game) {
  const seen = new Set();
  const out = [];
  for (const raw of game.tags) {
    const tag = titleCaseTag(raw);
    const key = tag.toLowerCase();
    if (!tag || tag.length > 26 || JUNK_TAGS.has(key) || seen.has(key)) continue;
    if (/[<>]/.test(tag)) continue;
    seen.add(key);
    out.push(tag);
    if (out.length === 8) break;
  }
  return out;
}

async function checkUrl(url, kind, attempt = 1) {
  try {
    const res = await fetch(url, {
      redirect: 'follow',
      signal: AbortSignal.timeout(20000),
      headers: { 'user-agent': 'Mozilla/5.0 (compatible; FizzArcadeLinkCheck/1.0)', accept: kind === 'game' ? 'text/html,*/*' : 'image/*,*/*' },
    });
    if (kind === 'game') {
      const type = res.headers.get('content-type') || '';
      const xfo = (res.headers.get('x-frame-options') || '').toUpperCase();
      const csp = (res.headers.get('content-security-policy') || '').toLowerCase();
      const frameAncestors = csp.match(/frame-ancestors[^;]*/)?.[0] || '';
      await res.body?.cancel();
      if (res.status !== 200) return { ok: false, reason: `game HTTP ${res.status}` };
      if (!/text\/html/i.test(type)) return { ok: false, reason: `game type ${type}` };
      if (xfo && !xfo.includes('ALLOWALL')) return { ok: false, reason: `x-frame-options ${xfo}` };
      if (frameAncestors && !frameAncestors.includes('*')) return { ok: false, reason: 'csp frame-ancestors' };
      if (!/html5\.gamemonetize\.(co|com)$/i.test(new URL(res.url).hostname)) return { ok: false, reason: `game host ${new URL(res.url).hostname}` };
      return { ok: true };
    }
    const type = res.headers.get('content-type') || '';
    const status = res.status;
    await res.body?.cancel();
    if (status !== 200) return { ok: false, reason: `thumb HTTP ${status}` };
    if (!/^image\//i.test(type)) return { ok: false, reason: `thumb type ${type}` };
    return { ok: true };
  } catch (error) {
    if (attempt < 2) {
      await new Promise((resolve) => setTimeout(resolve, 900));
      return checkUrl(url, kind, attempt + 1);
    }
    return { ok: false, reason: `${kind} fetch failed: ${error.message}` };
  }
}

async function mapLimit(items, limit, fn) {
  const results = new Array(items.length);
  let next = 0;
  async function worker() {
    while (next < items.length) {
      const index = next;
      next += 1;
      results[index] = await fn(items[index], index);
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return results;
}

async function main() {
  const started = Date.now();
  const dry = process.argv.includes('--dry');
  const byToken = new Map();

  for (const feed of FEEDS) {
    const rows = await fetchFeed(feed);
    for (const raw of rows) {
      const game = normalize(raw, feed);
      if (!game) continue;
      const existing = byToken.get(game.token);
      if (existing) {
        if (!existing.feedCategories.includes(feed)) existing.feedCategories.push(feed);
        continue;
      }
      byToken.set(game.token, game);
    }
  }
  console.log(`unique raw games: ${byToken.size}`);

  const dropReasons = {};
  const drop = (reason) => { const key = reason.replace(/:.*/, ''); dropReasons[key] = (dropReasons[key] || 0) + 1; };
  const pool = [];
  const seenTitles = new Set();
  const sorted = [...byToken.values()].sort((a, b) => Number(b.id) - Number(a.id));

  for (const raw of sorted) {
    const reason = screen(raw);
    if (reason) { drop(reason); continue; }
    const titleKey = raw.title.toLowerCase().replace(/[^a-z0-9]+/g, '');
    if (seenTitles.has(titleKey)) { drop('duplicate title'); continue; }
    const membership = memberships(raw);
    if (!membership.size) { drop('no matching collection'); continue; }
    seenTitles.add(titleKey);
    raw.memberships = membership;
    raw.tags = cleanTags(raw);
    if (raw.tags.length < 2) { drop('thin tags'); continue; }
    // Prefer games in the order the catalog returns them (newest first), but
    // require enough description + instructions to give the page real content.
    raw.score = Math.min(raw.description.length, 420) + Math.min(raw.instructions.length, 240) * 0.6;
    pool.push(raw);
  }
  console.log(`screened pool: ${pool.length}`);
  console.log('screen drops:', JSON.stringify(dropReasons));

  // Candidate list: newest first per collection, a few extra for failed checks.
  const candidates = new Map();
  const shortlist = {};
  for (const [slug, cap] of Object.entries(CAPS)) {
    const list = pool.filter((g) => g.memberships.has(slug)).sort((a, b) => Number(b.id) - Number(a.id));
    const picked = list.slice(0, cap + 10);
    shortlist[slug] = picked.map((g) => g.token);
    for (const game of picked) if (!candidates.has(game.token)) candidates.set(game.token, game);
    console.log(`shortlist ${slug.padEnd(11)} pool=${String(list.length).padStart(4)} picked=${picked.length}`);
  }
  const candidateList = [...candidates.values()];
  console.log(`checking ${candidateList.length} games live (iframe + thumbnail)...`);

  let checked = 0;
  const checks = await mapLimit(candidateList, 8, async (game) => {
    const [gameCheck, thumbCheck] = await Promise.all([checkUrl(game.url, 'game'), checkUrl(game.thumb, 'thumb')]);
    checked += 1;
    if (checked % 25 === 0) console.log(`  checked ${checked}/${candidateList.length}`);
    return gameCheck.ok ? thumbCheck : gameCheck;
  });
  const failed = {};
  candidateList.forEach((game, index) => {
    game.check = checks[index];
    if (!checks[index].ok) {
      const key = checks[index].reason.replace(/:.*/, '').replace(/\d+/g, 'N');
      failed[key] = (failed[key] || 0) + 1;
    }
  });
  console.log('live check failures:', JSON.stringify(failed));

  const verified = candidateList.filter((g) => g.check.ok);
  const chosen = new Map();
  const collectionMap = Object.fromEntries(collections.map((c) => [c.slug, []]));
  for (const [slug, cap] of Object.entries(CAPS)) {
    let count = 0;
    for (const token of shortlist[slug]) {
      const game = verified.find((g) => g.token === token);
      if (!game) continue;
      if (!chosen.has(token)) chosen.set(token, game);
      collectionMap[slug].push(game.token);
      count += 1;
      if (count >= cap) break;
    }
  }

  const today = new Date().toISOString().slice(0, 10);
  const usedSlugs = new Map();
  const order = ['action', 'two-player', 'io', 'racing', 'car', 'shooting', 'puzzle', 'sports', 'arcade', 'adventure', 'fighting', 'casual'];
  const games = [...chosen.values()].map((game) => {
    let slug = slugify(game.title) || `game-${game.id}`;
    if (usedSlugs.has(slug)) slug = `${slug}-${game.id}`;
    usedSlugs.set(slug, true);
    const member = order.filter((name) => collectionMap[name]?.includes(game.token));
    return {
      id: game.id,
      token: game.token,
      slug,
      title: game.title,
      description: game.description,
      instructions: game.instructions,
      url: game.url,
      thumb: game.thumb,
      width: game.width,
      height: game.height,
      tags: game.tags,
      feedCategories: game.feedCategories,
      collections: member,
      primary: member[0],
    };
  }).sort((a, b) => Number(b.id) - Number(a.id));

  const slugByToken = new Map(games.map((g) => [g.token, g.slug]));
  for (const slug of Object.keys(collectionMap)) {
    collectionMap[slug] = collectionMap[slug].map((token) => slugByToken.get(token)).filter(Boolean);
  }
  const byCollection = Object.fromEntries(collections.map((c) => [c.slug, games.filter((g) => g.collections.includes(c.slug)).map((g) => g.slug)]));
  const out = {
    source: FEED,
    fetchedAt: new Date().toISOString(),
    date: today,
    note: 'Real games from the public GameMonetize publisher feed. Every iframe URL and thumbnail was checked when this snapshot was written.',
    counts: Object.fromEntries(collections.map((c) => [c.slug, byCollection[c.slug].length])),
    screenDrops: dropReasons,
    liveCheckFailures: failed,
    games,
    collections: byCollection,
  };
  const coverage = {};
  for (const game of games) for (const tag of game.tags.map((t) => t.toLowerCase())) coverage[tag] = (coverage[tag] || 0) + 1;
  console.log(`selected ${games.length} games across ${collections.length} collections`);
  console.log('collection counts:', JSON.stringify(out.counts));
  if (dry) {
    console.log('dry run: nothing written');
    return;
  }
  await mkdir(DATA_DIR, { recursive: true });
  for (const name of await readdir(DATA_DIR)) {
    if (/^games(?:-\d+)?\.json$/.test(name)) await rm(path.join(DATA_DIR, name));
  }
  const trimmed = games.map((g) => ({
    id: g.id, slug: g.slug, title: g.title, description: g.description, instructions: g.instructions,
    url: g.url, thumb: g.thumb, width: g.width, height: g.height, tags: g.tags, collections: g.collections, primary: g.primary,
  }));
  const PART_COUNT = 4;
  const perPart = Math.ceil(trimmed.length / PART_COUNT);
  for (let i = 0; i < PART_COUNT; i += 1) {
    const chunk = { date: today, source: FEED, note: out.note, counts: out.counts, part: i + 1, parts: PART_COUNT, games: trimmed.slice(i * perPart, (i + 1) * perPart) };
    await writeFile(path.join(DATA_DIR, `games-${i + 1}.json`), `${JSON.stringify(chunk)}\n`, 'utf8');
  }
  console.log(`wrote tools/arcade/data/games-1.json ... games-${PART_COUNT}.json in ${((Date.now() - started) / 1000).toFixed(1)}s`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
