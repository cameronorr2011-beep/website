# Voidbuilds MCP + Skills install kit (CameronPC, Windows)

Built and tested in the cloud on 2026-12-27. Source of truth: `cameronorr2011-beep/voidbuilds` `AGENTS.md` sections 12 and 13 (main).

What this kit does:
- Installs 10 local (stdio) MCP servers and configures 1 remote (HTTP) MCP server.
- Installs the core skill packs with the `skills` CLI.
- Writes ready-to-use config for Claude Code, Codex, Antigravity and Freebuff.
- Checks every local server with a real `initialize` + `tools/list` call.

## Quick start (PowerShell)

```powershell
# 1. Unblock the scripts (once)
Set-ExecutionPolicy -Scope Process Bypass

# 2. Install everything (MCP servers + core skills + configs)
.\install.ps1

# 3. Verify that every local server starts and lists its tools
.\verify.ps1
```

Useful flags:
- `.\install.ps1 -SkipSkills` — MCP servers and configs only.
- `.\install.ps1 -NoConfigs` — do not touch client config files.
- `.\install.ps1 -ToolRoot "D:\tools\voidbuilds"` — change the tool folder (default `%USERPROFILE%\voidbuilds-tools`).

Restart each client after the install. On Windows, quit Claude/Codex/Freebuff from the tray, not only the window.

---

## 1. MCP servers (section 12)

All 11 servers were installed in the cloud and probed headlessly (initialize + tools/list) on 2026-12-27.

| Server | Status in cloud | Tools listed | Install command (Windows) | Needs from Cameron |
| --- | --- | --- | --- | --- |
| `context7` | Works (tools/list + live `resolve-library-id` call returned Next.js docs) | 2 | `npm install -g @upstash/context7-mcp@4.9.20` | Optional free API key for higher rate limits: `CONTEXT7_API_KEY` (context7.com/dashboard) |
| `context-mode` | Works (initialize + tools/list) | 9 | `npm install -g context-mode@2.2.25` | None. Run `context-mode setup` for hooks/skills (optional, interactive) |
| `biomcp` | Works (tools/list + live `biomcp get gene KRAS` returned HGNC:6407) | 2 | `uv tool install biomcp-cli` | None |
| `mcp-for-blender` | Works (initialize + tools/list) | 14 | `uv tool install mcp-for-blender` then `mcp-for-blender setup` | Blender open with the addon enabled (real calls need it). No API key |
| `chrome-devtools-mcp` | Works (initialize + tools/list) | 38 | `npm install -g chrome-devtools-mcp@1.17.0` | Google Chrome installed. Real calls were NOT tested in cloud (no Chrome there) |
| `codebase-memory-mcp` | Works (initialize + tools/list, v0.13.0) | 17 | `npm install -g codebase-memory-mcp@0.13.0` | None. First run downloads the native binary (~350 MB) |
| `github-mcp-server` | Works (initialize + tools/list, v2.4.2) | 48 | Downloaded release zip `v2.4.2` (Windows x86_64) via install.ps1 | GitHub token: `GITHUB_PERSONAL_ACCESS_TOKEN` (or OAuth login). Tool calls fail without it |
| `draw-io` | Works (initialize + tools/list) | 16 | `npm install -g @next-ai-drawio/mcp-server@0.4.17` | None for the MCP tools. The desktop/web AI drawing app uses its own model key |
| `sculta` | Works (tools/list + live `sculta eval` made a 2 KB GLB) | 4 | `npm install -g sculta-3d@0.5.1` | None |
| `TrendRadar` | Works (initialize + tools/list, v5.0.0, 31 tools) | 31 | `git clone https://github.com/sansan0/TrendRadar.git` then `uv sync --locked` | None for local data. Optional AI/search keys (`DEEPSEEK_API_KEY`, `WEB_SEARCH_API_KEY`, ...) only for AI and web-search tools |
| `worldmonitor` | Remote HTTP server. Public `tools/list` works. `initialize` / tool calls return `Sign-in required` | remote | No install (URL: `https://worldmonitor.app/mcp`) | Free World Monitor account via OAuth, or `X-WorldMonitor-Key` API key (paid) |

No listed server failed to install.

### Manual install commands (copy/paste)

```powershell
# Node packages
npm install -g @upstash/context7-mcp@4.9.20 context-mode@2.2.25 chrome-devtools-mcp@1.17.0 `
  @next-ai-drawio/mcp-server@0.4.17 sculta-3d@0.5.1 codebase-memory-mcp@0.13.0

# Python packages
uv tool install biomcp-cli
uv tool install mcp-for-blender
mcp-for-blender setup          # finds clients, adds the blender entry, installs the Blender addon

# GitHub MCP server (native Windows binary)
$gh = "$env:USERPROFILE\voidbuilds-tools\github-mcp-server"
New-Item -ItemType Directory -Force $gh | Out-Null
Invoke-WebRequest "https://github.com/github/github-mcp-server/releases/download/v2.4.2/github-mcp-server_Windows_x86_64.zip" -OutFile "$gh\gh.zip"
Expand-Archive "$gh\gh.zip" -DestinationPath $gh -Force
Remove-Item "$gh\gh.zip"
# Add $gh to PATH, then set GITHUB_PERSONAL_ACCESS_TOKEN as a user env var:
[Environment]::SetEnvironmentVariable("GITHUB_PERSONAL_ACCESS_TOKEN", "<your token>", "User")

# TrendRadar
git clone https://github.com/sansan0/TrendRadar.git "$env:USERPROFILE\voidbuilds-tools\TrendRadar"
cd "$env:USERPROFILE\voidbuilds-tools\TrendRadar"
uv sync --locked
```

`uv` install (if missing):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Add `%USERPROFILE%\.local\bin` to PATH if `biomcp` or `mcp-for-blender` is not found. `uv tool install` puts them there.

---

## 2. Skill and tool repos (section 13)

All 37 repos were cloned in the cloud into `tools/mcp-sweep/skills/` (shallow, depth 1). 34 contain `SKILL.md` files: 18,857 files found, 18,597 with valid front matter (260 without, all inside three big collections: `awesome-bio-agent-skills` 233, `eCommerce-Skills` 26, `agnix` 1).

Three repos are tools, not plain skill folders:
- `0xShug0/audio.cpp` — C++ app, no `SKILL.md`. Build it separately (CMake; Windows + CUDA).
- `HeartMuLa/heartlib` — Python package, no `SKILL.md`. Install: `git clone ... && pip install -e .` (GPU needed).
- `WenyuChiou/ai-research-skills` — plugin marketplace, no `SKILL.md` in the repo root. Install: `claude plugin marketplace add WenyuChiou/ai-research-skills` then `claude plugin install research-workspace@ai-research-skills`.

### Install method per repo

Use the `skills` CLI for repos that ship skills (`npx -y skills add <repo> -g -y` installs into the user skill folder):

```powershell
npx -y skills add OpenMontageInc/OpenMontage -g -y
npx -y skills add Vincentwei1021/video-shotcraft -g -y
npx -y skills add JuneYaooo/rea-video -g -y
npx -y skills add doorlessai/explainer-video -g -y
npx -y skills add arjun988/blender-skills -g -y
npx -y skills add EL4CTEO/blender-skills -g -y
npx -y skills add agmmnn/awesome-blender -g -y
npx -y skills add coreyhaines31/marketingskills -g -y
npx -y skills add AgriciDaniel/claude-seo -g -y
npx -y skills add AgriciDaniel/claude-blog -g -y
npx -y skills add nowork-studio/notfair-plugin -g -y
npx -y skills add everyinfra/seo-skills -g -y
npx -y skills add feichanggege/ecommerce-visual-copywriting-skill -g -y
npx -y skills add nexscope-ai/eCommerce-Skills -g -y
npx -y skills add xjli360/sealeap-ecommerce-skills -g -y
npx -y skills add bitjaru/styleseed -g -y
npx -y skills add JCodesMore/ai-website-cloner-template -g -y
npx -y skills add BioTender-max/awesome-bio-agent-skills -g -y
npx -y skills add mvanhorn/last30days-skill -g -y
npx -y skills add WenyuChiou/ai-research-skills -g -y
npx -y skills add O0000-code/paper-search-pro -g -y
npx -y skills add sickn33/agentic-awesome-skills -g -y
npx -y skills add ComposioHQ/awesome-claude-skills -g -y
npx -y skills add petrkindlmann/qa-skills -g -y
npx -y skills add proffesor-for-testing/agentic-qe -g -y
npx -y skills add naodeng/awesome-qa-skills -g -y
npx -y skills add vercel-labs/agent-browser -g -y
npx -y skills add jackwener/OpenCLI -g -y
npx -y skills add citrolabs/ego-lite -g -y
```

Some repos install more cleanly with their own command:

```powershell
# arjun988/blender-skills (repo's own installer)
npx --yes github:arjun988/blender-skills -- --agent claude

# EL4CTEO/blender-skills
npx @el4cteo/blender-skills --project . --agent claude --skills blender-core,blender-asset-qa

# nowork-studio/notfair-plugin (Claude Code marketplace)
# inside Claude Code: /plugin install notfair@nowork-studio

# everyinfra/seo-skills
curl -fsSL https://raw.githubusercontent.com/everyinfra/seo-skills/main/install.sh -o install-seo-skills.sh
bash install-seo-skills.sh

# AgriciDaniel/claude-seo
bash claude-seo/install.sh
```

### Tools from section 13 (not MCP servers)

| Tool | Repo | Windows install | Needs from Cameron |
| --- | --- | --- | --- |
| `agnix` (lint AGENTS.md / SKILL.md / MCP configs) | agent-sh/agnix | `pip install agnix` (or `cargo install agnix-cli`) | None |
| `mda` | sno-ai/mda | `npm install -g @markdown-ai/cli` | None |
| `ratchet` | itsthecsguy/ratchet | pnpm-only repo; build from source: `git clone`, `pnpm install`, `pnpm build` | Rust + pnpm toolchain |
| `ECC` | affaan-m/ECC | `git clone https://github.com/affaan-m/ECC.git` then `./install.sh --profile minimal` (use WSL/Git Bash) | Choose a profile |
| `ruflo` | ruvnet/ruflo | `npx ruflo@latest init` | Optional AI provider keys |
| `agent-browser` | vercel-labs/agent-browser | `npm install -g agent-browser` then `agent-browser install` | Downloads Chromium |
| `OpenCLI` | jackwener/OpenCLI | see repo README (`@jackwener/opencli` on npm) | Optional Chrome extension for logged-in sites |
| `ego-lite` | citrolabs/ego-lite | `npx skills add citrolabs/ego-lite` (adds `ego-browser` skill) | ego lite app installed |
| `ACE-Step 1.5` (local music) | ACE-Music/ACE-Step-1.5 | `git clone`, `uv sync`, `uv run acestep` | NVIDIA RTX GPU; no API bill |
| `audio.cpp` | 0xShug0/audio.cpp | CMake build; see repo README | C++ build tools, GPU optional |
| `heartlib` | HeartMuLa/heartlib | `git clone`, `pip install -e .` | NVIDIA GPU |

Heavy collections: `agentic-awesome-skills` (12,646 SKILL.md, ~840 MB), `awesome-bio-agent-skills` (1,706), `ECC` (1,143), `awesome-claude-skills` (864). Search them; do not load all of them into one chat.

---

## 3. Config files for each client

Generated and also written by `install.ps1`:
- `configs/claude-code.mcp.json` — paste into project `.mcp.json` or `~/.claude.json` under `mcpServers`.
- `configs/freebuff.mcp.json` — copy to `.agents/mcp.json` (project) or `%USERPROFILE%\.agents\mcp.json` (all projects).
- `configs/antigravity.mcp_config.json` — copy to `%USERPROFILE%\.gemini\config\mcp_config.json`.
- `configs/codex.config.toml` — append to `%USERPROFILE%\.codex\config.toml` (or `.codex/config.toml` in a trusted project).

Where clients read MCP config:

| Client | Config file | Notes |
| --- | --- | --- |
| Claude Code | `.mcp.json` (project), `~/.claude.json` (user) | Or `claude mcp add ...`. Restart after editing |
| Codex | `~/.codex/config.toml` (`[mcp_servers.<name>]`) | Or `codex mcp add <name> -- <cmd> <args>`, `codex mcp list`, `/mcp` in TUI |
| Antigravity | `%USERPROFILE%\.gemini\config\mcp_config.json` | Key is `mcpServers`. Remote servers use `serverUrl` |
| Freebuff | `.agents/mcp.json`, `%USERPROFILE%\.agents\mcp.json` | Desktop: Integrations → Custom approves each server |

Notes on the configs:
- `github-mcp-server` uses `GITHUB_PERSONAL_ACCESS_TOKEN`. Set it with `setx GITHUB_PERSONAL_ACCESS_TOKEN "..."` and reopen the terminal (or run `codex mcp login github` / OAuth where supported). The token is not written in any config file.
- `trendradar` uses `C:\Users\YOURNAME\voidbuilds-tools\TrendRadar`. `install.ps1` replaces `YOURNAME` with your real user folder.
- `context7` reads `CONTEXT7_API_KEY` from the environment. Optional.
- `worldmonitor` is HTTP: Claude Code uses `"type": "http", "url": ...`; Antigravity uses `"serverUrl"`; Codex uses `url = ...`. Sign in with the free account when the client opens OAuth, or add an `X-WorldMonitor-Key` header (paid API key).

## 4. What needs a key or account from Cameron

| Item | Key / account | Required? |
| --- | --- | --- |
| context7 | `CONTEXT7_API_KEY` (free at context7.com/dashboard) | Optional (higher rate limit) |
| github-mcp-server | `GITHUB_PERSONAL_ACCESS_TOKEN` (PAT with repo/read scopes) or GitHub OAuth | Required for tool calls |
| worldmonitor | World Monitor free account (OAuth) or paid `X-WorldMonitor-Key` | Required for tool calls |
| TrendRadar | `DEEPSEEK_API_KEY` or `AI_API_KEY` (AI analysis), `WEB_SEARCH_API_KEY` (live web search), notification webhooks | Optional |
| mcp-for-blender | Blender running + addon enabled (`mcp-for-blender setup`) | Required for tool calls |
| chrome-devtools-mcp | Google Chrome installed | Required for browser tool calls |
| Local music tools (ACE-Step, heartlib, audio.cpp) | NVIDIA RTX GPU + model weights download | Required |

## 5. Files in this kit

- `README.md` — this file.
- `install.ps1` — installs MCP servers, skill packs and client configs.
- `verify.ps1` + `verify.mjs` — starts each local MCP server and checks initialize + tools/list.
- `configs/` — copy-paste configs for the four clients.
- `STATUS.md` — cloud test log with exact results.
- `KEYS.md` — short key checklist.
