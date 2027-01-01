// FizzArcade configuration.
//
// The arcade is served temporarily at the root of https://orrbiologicals.com
// while the `.arcade-live` flag file exists in the repository root. Remove that
// flag file and push to put the Orr Biologicals homepage back at "/".
//
// Nothing here is a secret. Everything is a public identifier or a build option.

export const config = {
  brand: 'FizzArcade',
  domain: 'orrbiologicals.com',
  // Canonical origin. Every arcade page is served from this root.
  baseUrl: (process.env.ARCADE_BASE_URL || 'https://orrbiologicals.com').replace(/\/+$/, ''),
  tagline: 'Free browser games, poured fresh.',
  description:
    'Play free online games at FizzArcade. Action, racing, car, shooting, puzzle, 2 player and .io games load in your browser. No downloads, no sign-up.',
  contactEmail: 'cameronorr2011@gmail.com',
  ownerName: 'Cameron Orr',
  locale: 'en_US',
  twitter: '',
  // Where the arcade is written at build time. This folder is mapped to the
  // root URLs below by the .htaccess rules while `.arcade-live` exists.
  outputDir: 'arcade',
  // Files stay under /arcade/ on disk but are served from root paths.
  routes: {
    home: '/',
    game: '/games/',
    category: '/category/',
    categories: '/categories/',
    guides: '/game-guides/',
    search: '/search/',
    favorites: '/favorites/',
    recentlyPlayed: '/recently-played/',
    about: '/arcade-about/',
    privacy: '/arcade-privacy/',
    terms: '/arcade-terms/',
    backup: '/backup/',
    assets: '/arcade-assets/',
    sitemap: '/arcade-sitemap.xml',
    legacyHome: '/homepage',
  },
  // --- Backup mirrors -------------------------------------------------------
  // Every mirror serves the same built arcade from another free host or
  // hostname. Each mirror page keeps its canonical link on
  // https://orrbiologicals.com/ so search engines treat the main site as the
  // canonical copy. Only list live, working mirrors: the build writes them to
  // the noindex /backup/ page, and tools/arcade/check-mirrors.mjs fails when a
  // listed mirror is down or serves a different build than the main site.
  //
  // `host: 'github-pages'` is the mirror deployed from this repo by
  // .github/workflows/mirror-pages.yml. The mirror path prefix is read from
  // the URL pathname (here /website/).
  mirrors: [
    {
      id: 'github-pages',
      name: 'GitHub Pages',
      url: 'https://cameronorr2011-beep.github.io/website/',
      host: 'github-pages',
    },
  ],
  // --- GameMonetize publisher settings -------------------------------------
  // The public feed needs no account, API key or site id. Games from the feed
  // load with GameMonetize's own in-game ads.
  //
  // To collect the publisher share for orrbiologicals.com:
  //   1. Sign in at https://gamemonetize.com and open Account > ads.txt
  //      (the page is called "Websites and Ads.txt Management"). Add
  //      "orrbiologicals.com" there and wait for review. The root domain is
  //      required; GameMonetize does not pay on free subdomains.
  //   2. Copy the ads.txt snippet shown on that page exactly as it appears
  //      (all lines the dashboard lists for GameMonetize, comment lines
  //      included) into `adsTxtLines` below. Do not retype or invent lines.
  //      Keep lines from other networks that already earn on the domain.
  //   3. If the dashboard shows a website/site id or verification meta tag,
  //      paste it into `publisherSiteId` / `verificationMeta`.
  //   4. Run `npm run arcade:build`, commit, and push. The build writes
  //      /ads.txt at the site root from `adsTxtLines`. The "Ads.txt
  //      authorized" column on the same dashboard page shows "Verified" when
  //      the live file matches.
  gamemonetize: {
    feedUrl: 'https://rss.gamemonetize.com/rssfeed.php',
    publisherSiteId: '',
    // ads.txt lines for orrbiologicals.com. Cameron committed the
    // "#GameMonetize.com" comment and two Google lines on 2026-12-30; the
    // build keeps the root /ads.txt in sync with this list. Paste the exact
    // lines from GameMonetize Account > ads.txt here if the dashboard shows
    // more or different lines, then rebuild: one step updates /ads.txt.
    adsTxtLines: [
      '#GameMonetize.com',
      'google.com, pub-5519830896693885, DIRECT, f08c47fec0942fa0',
      'google.com, pub-4764333688337558, DIRECT, f08c47fec0942fa0',
    ],
    verificationMeta: '',
  },
  // --- Optional display ad slots -------------------------------------------
  // Nothing loads unless `enabled` is true and ids are filled. Keep clean
  // slots ready for AdSense or another approved network after approval.
  ads: {
    enabled: false,
    client: '', // e.g. ca-pub-1234567890123456
    slots: {
      homeAfterTrending: '',
      gameAfterPlayer: '',
      categoryAfterIntro: '',
    },
  },
  // --- Optional measurement -------------------------------------------------
  // Cloudflare Web Analytics token (privacy-first, no cookies). Leave empty to
  // ship no analytics script.
  analytics: {
    cloudflareToken: '',
  },
  // Google Search Console HTML verification code, if Cameron uses the HTML
  // tag method for the domain. Leave empty to ship no extra meta tag.
  searchConsoleVerification: '',
};
