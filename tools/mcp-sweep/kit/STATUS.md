# Cloud test log — 2026-12-27

Cloud host: Linux x86_64, Node v24.22.1, Python 3.12.3, uv 0.14.0.
Source: `cameronorr2011-beep/voidbuilds` `AGENTS.md` on `main`, sections 12 and 13.
Note: the local mirror `/mnt/archil/buffy/work/voidbuilds-AGENTS.md` did not exist in this cloud workspace, so the file was read from GitHub raw on `main`.

## MCP servers (11)

Method: `probe_mcp.py` sends JSON-RPC `initialize` then `tools/list` over stdio with a 25 s timeout. Full output: `tools/mcp-sweep/logs/mcp-probe-results.txt`.

| Server | Installed version | initialize | tools/list | Extra test | Notes |
| --- | --- | --- | --- | --- | --- |
| context7 | @upstash/context7-mcp 4.9.20 | pass | pass (2 tools) | `resolve-library-id` returned `/vercel/next.js` live | No key needed; `CONTEXT7_API_KEY` optional |
| context-mode | context-mode 2.2.25 | pass | pass (9 tools) | — | Hooks/skills need `context-mode setup` (interactive) |
| biomcp | biomcp-cli 1.0.3 | pass | pass (2 tools) | `biomcp get gene KRAS` returned HGNC:6407 | No key needed |
| mcp-for-blender | mcp-for-blender 1.30.0 | pass | pass (14 tools) | — | Addon setup is Windows/Blender-side |
| chrome-devtools-mcp | chrome-devtools-mcp 1.17.0 | pass | pass (38 tools) | — | No Chrome in cloud, so browser calls NOT tested |
| codebase-memory-mcp | codebase-memory-mcp 0.13.0 | pass | pass (17 tools) | `--version` pass | Native binary downloaded by install.js |
| github-mcp-server | 2.4.2 (Linux release binary) | pass | pass (48 tools) | — | No token used; real GitHub calls NOT tested. Tools/list works unauthenticated |
| draw-io | @next-ai-drawio/mcp-server 0.4.17 | pass | pass (16 tools) | — | — |
| sculta | sculta-3d 0.5.1 | pass | pass (4 tools) | `sculta eval` wrote a 2,004-byte GLB | — |
| TrendRadar | trendradar 6.13.0 / MCP 5.0.0 | pass | pass (31 tools) | — | Cloned to /tmp/trendradar, `uv sync` pass. News crawl not run |
| worldmonitor | remote HTTP | FAIL without account (`-32001 Sign-in required`) | pass (public tools/list) | — | Needs free OAuth account or `X-WorldMonitor-Key` |

Result: 10 of 11 installed and passed local probes. 0 failed to install. 1 (worldmonitor) is remote and needs an account for initialize/tool calls.

## Skills and tools (37 repos)

Method: `git clone --depth 1` for every repo in section 13, then listed every `SKILL.md` and checked front matter (`---` and a `name:` field near the top). Manifest: `tools/mcp-sweep/skills-manifest.json`.

- 37 of 37 repos cloned cleanly.
- 34 repos contain `SKILL.md`: 18,857 files total, 18,597 with valid front matter, 260 without.
  - `BioTender-max/awesome-bio-agent-skills`: 1706 total, 233 without standard front matter
  - `nexscope-ai/eCommerce-Skills`: 162 total, 26 without standard front matter
  - `agent-sh/agnix`: 89 total, 1 without standard front matter
- 3 repos have no `SKILL.md` (they are tools/plugins, not skill folders):
  - `0xShug0/audio.cpp` — C++ app, build with CMake (not built in cloud; no GPU)
  - `HeartMuLa/heartlib` — Python package, `pip install -e .` (not built in cloud; no GPU)
  - `WenyuChiou/ai-research-skills` — plugin marketplace repo; install with `claude plugin marketplace add WenyuChiou/ai-research-skills`

Not installed or run in cloud (recorded as instructions only): ECC installer, ruflo `init`, agent-browser Chromium download, OpenCLI, ego-lite app, ACE-Step, audio.cpp, heartlib, ratchet build. They need Windows/GUI/GPU or large toolchains.

## What was not tested

- Real tool calls that need a browser (chrome-devtools-mcp), Blender (mcp-for-blender), GitHub auth (github-mcp-server), a World Monitor account (worldmonitor), or live TrendRadar crawl data.
- Windows PowerShell execution of `install.ps1` / `verify.ps1` (this cloud is Linux). The same commands in `verify.mjs` were tested indirectly through `probe_mcp.py` on Linux.
