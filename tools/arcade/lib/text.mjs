// Small text helpers for the GameMonetize feed and the static renderer.

const NAMED = {
  amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', mdash: '-', ndash: '-',
  rsquo: "'", lsquo: "'", ldquo: '"', rdquo: '"', hellip: '...', copy: '(c)', reg: '(R)',
  trade: 'TM', times: 'x', divide: '/', frac12: '1/2', deg: 'deg', bull: '-', middot: '-',
  eacute: 'e', egrave: 'e', agrave: 'a', ccedil: 'c', uuml: 'u', ouml: 'o', auml: 'a',
  szlig: 'ss', ntilde: 'n', iacute: 'i', oacute: 'o', uacute: 'u', laquo: '"', raquo: '"',
  ldquo: '"', rdquo: '"', shy: '', zwj: '', zwnj: '', ensp: ' ', emsp: ' ', thinsp: ' ',
  atilde: 'a', otilde: 'o', acirc: 'a', ecirc: 'e', ocirc: 'o', Agrave: 'A', Aacute: 'A', Eacute: 'E', Oacute: 'O', Uacute: 'U',
  frac14: '1/4', frac34: '3/4', sup2: '2', sup3: '3', plusmn: '+/-', euro: 'EUR', pound: 'GBP', yen: 'JPY', cent: 'c',
};

/** Decode HTML entities repeatedly, strip tags, and collapse whitespace. */
export function cleanText(value) {
  let out = String(value ?? '');
  for (let pass = 0; pass < 5; pass += 1) {
    const next = out
      .replace(/&#x([0-9a-f]+);/gi, (_, hex) => safeCodePoint(parseInt(hex, 16)))
      .replace(/&#(\d+);/g, (_, dec) => safeCodePoint(Number(dec)))
      .replace(/&([a-z][a-z0-9]+);/gi, (match, name) => NAMED[name.toLowerCase()] ?? match);
    if (next === out) break;
    out = next;
  }
  return out
    .replace(/<br\s*\/?>/gi, ' ')
    .replace(/<[^>]*>/g, ' ')
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function safeCodePoint(code) {
  if (!Number.isFinite(code) || code < 0 || code > 0x10ffff) return '';
  try {
    return String.fromCodePoint(code);
  } catch {
    return '';
  }
}

export function escapeHtml(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/** Escape for a JSON-LD <script> block: no raw closing tags can break out. */
export function jsonLd(value) {
  return JSON.stringify(value, null, 2).replace(/</g, '\\u003c').replace(/>/g, '\\u003e').replace(/&/g, '\\u0026');
}

export function slugify(value) {
  return String(value ?? '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/['\u2019]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .replace(/-{2,}/g, '-')
    .slice(0, 70)
    .replace(/-+$/g, '');
}

export function titleCaseTag(tag) {
  const value = String(tag ?? '').trim().replace(/\s+/g, ' ');
  if (!value) return '';
  if (/^[a-z0-9 .+-]+$/.test(value)) {
    return value
      .split(' ')
      .map((word) => (word === '.io' || word === 'io' ? '.io' : word.charAt(0).toUpperCase() + word.slice(1)))
      .join(' ');
  }
  return value;
}

export function truncate(text, max) {
  const value = String(text ?? '').replace(/\s+/g, ' ').trim();
  if (value.length <= max) return value;
  const cut = value.slice(0, max - 1);
  const at = cut.lastIndexOf(' ');
  return `${(at > max * 0.6 ? cut.slice(0, at) : cut).replace(/[,;:.\-\s]+$/, '')}...`;
}

export function firstSentence(text, max = 170) {
  const value = String(text ?? '').replace(/\s+/g, ' ').trim();
  const match = value.match(/^.+?[.!?](?=\s|$)/);
  const sentence = match ? match[0] : value;
  return truncate(sentence, max);
}

/** Split real control instructions into readable rows without inventing facts. */
export function instructionRows(text) {
  const value = cleanText(text);
  if (!value) return [];
  const parts = value
    .replace(/\s+(Desktop|Mobile|Phone|Keyboard|Touch|Controls?:|How to play:?|PC|Laptop|On mobile|On desktop)\b/gi, ' | $1')
    .split(/\s*\|\s*|\s*;\s*/)
    .map((part) => part.trim().replace(/^[-•]\s*/, ''))
    .filter(Boolean);
  // If the split produced one long blob, break on sentence endings and " - ".
  const rows = [];
  for (const part of parts) {
    if (part.length <= 180) {
      rows.push(part);
      continue;
    }
    for (const piece of part.split(/(?<=[.!?])\s+|\s+-\s+/)) {
      const trimmed = piece.trim();
      if (trimmed) rows.push(trimmed);
    }
  }
  return rows.map((row) => row.replace(/[|;]+$/g, '').trim()).filter(Boolean).slice(0, 12);
}

/** The feed sometimes ships broken entity names ("bull", "ndash", "amp")
 *  where "&bull;" was stripped. Repair those known artifacts in controls. */
export function cleanInstructions(value) {
  return cleanText(value)
    .replace(/\s+amp\s+/g, ' & ')
    .replace(/\s+bull\s+/g, ' \u00b7 ')
    .replace(/^bull\s+/g, '\u00b7 ')
    .replace(/\s+bull$/g, ' \u00b7')
    .replace(/\bndash\b/g, '-')
    .replace(/\bmdash\b/g, '-')
    .replace(/\s+([,.;:])/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}
