---

## 21. Plugin and skill stack, install instructions for cloud agents (added 2026-12-30)

For an agent that installs these tools itself inside a Freebuff cloud chat. No
local computer is needed. Run the commands in the cloud terminal. Read the
repo's own README again before a fresh install. Never invent a command. Ask
Cameron before adding any paid API or account, and never paste keys into
AGENTS.md because this repo is public.

**Recommended first installs:** ECC, gstack, K-Dense scientific-agent-skills,
hyperframes.

### Efficiency

- **affaan-m/ECC** — MIT. Agent harness optimization: skills, agents, memory
  and research-first habits. Needs Node 18+, Git and Claude Code 2.1+.
  ```bash
  npx ecc-universal@2.2.3 setup
  ```
  Native Claude Code plugin path instead (pick one, do not stack):
  ```text
  /plugin marketplace add https://github.com/affaan-m/ECC
  /plugin install ecc@ecc
  ```
  Optional paid: ECC Pro GitHub App for private repos. Cloud note: the
  `npx` setup is the safer choice when no person can answer prompts.

### Workflows

- **garrytan/gstack** — MIT. Review, QA, destructive-command guard and PRs
  with evidence. Needs Git and Bun 1.4.2+.
  ```bash
  git clone --branch stable --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack && cd ~/.claude/skills/gstack && GSTACK_UPDATE_CHANNEL=stable ./setup --yes
  ```
  Codex CLI: clone to `~/gstack` and run `./setup --host codex` (same flags).
  The `--yes` flag lets setup install Bun when nobody can answer questions.

- **heygen-com/hyperframes** — Apache-2.0. Open source AI video editor driven
  by Claude Code or Codex: writes HTML, renders MP4. Needs Node 22.19+ and
  FFmpeg.
  ```bash
  npx skills add heygen-com/hyperframes     # pick "Core Skills"; without the picker it installs all 10
  npx hyperframes skills update             # core set only
  npx hyperframes init my-video
  npx hyperframes preview
  npx hyperframes render
  ```
  Claude Code plugin alternative:
  `claude plugin marketplace add heygen-com/hyperframes` then
  `claude plugin install hyperframes@hyperframes`.
  Optional paid or account: `npx hyperframes cloud render` (cloud) and the
  hosted Studio need a HeyGen account. Local render is free.

- **Leonxlnx/unlazy** — MIT. Anti-laziness depth-tree skill with runnable
  completion gates. Needs Node 16+ for the checker and optional hook.
  ```bash
  npx skills add Leonxlnx/unlazy
  ```
  Add `-g` for a user-level install. Optional Claude hook, ask Cameron first:
  `node <path-to-skill>/scripts/install-hooks.mjs`.

### Delegation and subagents

- **stablyai/orca** — MIT. Fleet of agents on your own subscriptions.
  Desktop GUI app only (macOS/Windows/Linux), from orca.dev or
  `brew install --cask stablyai/orca/orca`. Not usable in Freebuff cloud
  chats; there is no headless or cloud install in the README.

- **ruvnet/ruflo** — MIT. Multi-agent swarms, MCP server and hooks.
  ```bash
  npx ruflo@latest init
  claude mcp add claude-flow -- npx ruflo@latest mcp start
  ```
  Or `npx ruflo@latest init wizard`. Optional hosted ruOS account exists; the
  local install needs no key. Cloud note: `curl ... | bash` needs a POSIX
  shell; use `npx` instead.

### Research

- **K-Dense-AI/scientific-agent-skills** — MIT. 177 science skills and 100+
  scientific databases.
  ```bash
  npx skills add K-Dense-AI/scientific-agent-skills
  ```
  Or `gh skill install K-Dense-AI/scientific-agent-skills` (GitHub CLI
  2.90.0+). Install `uv` for Python dependencies:
  `curl -LsSf https://astral.sh/uv/install.sh | sh`. Some skills need
  optional paid API keys or database access. Install only the skills a job
  needs.

- **Imbad0202/academic-research-skills** — CC BY-NC 4.0. Non-commercial use
  only; not MIT. Research to finalize pipeline.
  ```text
  /plugin marketplace add Imbad0202/academic-research-skills
  /plugin install academic-research-skills
  ```
  Then `/ars-plan`. Needs Claude Code signed in. Optional: Pandoc, LaTeX
  (tectonic), Python. Cloud note: `/plugin` needs interactive Claude Code;
  use the Codex edition (`Imbad0202/academic-research-skills-codex`) or the
  `claude plugin ...` CLI where available. Claude.ai/Desktop route needs a
  paid plan.

- **jordan-gibbs/hyperresearch** — MIT. Deep research with a persistent
  searchable wiki or vault. Needs Python 3.11–3.14.
  ```bash
  pip install hyperresearch
  hyperresearch install                    # Claude Code: /hyperresearch <question>
  hyperresearch install . --target codex   # Codex: $hyperresearch <question>
  ```
  Optional account: hosted Hyperresearch Deep at hyperresearch.ai (REST API,
  remote MCP). Local install needs no key. Some optional search providers
  need keys; `KEENABLE_API_KEY` raises limits.

- **blazickjp/arxiv-mcp-server** — Apache-2.0. arXiv paper MCP server with
  LaTeX section reads, BibTeX and topic watches. Needs `uv`.
  ```bash
  uvx arxiv-mcp-server
  claude mcp add --transport stdio --scope user arxiv -- uvx arxiv-mcp-server
  ```
  MCP JSON:
  ```json
  {
    "mcpServers": {
      "arxiv": {
        "type": "stdio",
        "command": "uvx",
        "args": ["arxiv-mcp-server"]
      }
    }
  }
  ```
  No key needed. Do not install with npm or `npx arxiv-mcp-server`; it is a
  different package.

### Supporting

- **thedotmack/claude-mem** — Apache-2.0. Persistent memory across sessions.
  ```bash
  npx claude-mem install
  ```
  Local MCP server: `"command": "npx", "args": ["-y", "claude-mem", "mcp"]`.
  Cloud note: the installer is interactive and opens a browser. In a cloud
  chat set `CLAUDE_MEM_ONLINE_OPTIN=false` or pass `--provider`, or use the
  stdio MCP config. Local memory needs no key. Optional paid: Cloud Sync
  ($12/month after a 30-day trial) and telemetry are opt-in; turn telemetry
  off with `npx claude-mem telemetry disable`. Do not use
  `npm install -g claude-mem`; that installs only the SDK.

- **Nutlope/hallmark** — MIT. Anti-AI-slop design skill. Needs Node 18+.
  ```bash
  npx skills add nutlope/hallmark -g
  ```
  One harness: add `--agent claude-code` (or `codex`, `opencode`, `cursor`,
  `github-copilot`). Browser checks also need `npm i -g puppeteer-core` and
  Chrome; static checks still run without them.

- **coreyhaines31/marketingskills** — MIT. SEO and marketing skills.
  ```bash
  npx skills add coreyhaines31/marketingskills --all
  ```
  Inside an agent session add `-a claude-code`; without `--all` the command
  asks which skills to install. Partner tools in the README are optional and
  some are paid. Claude Code plugin needs interactive `/plugin`; use `npx`
  in a cloud chat.

### Second batch (added 2026-12-30)

- **headroomlabs-ai/headroom** — Apache-2.0. Token compression for tool
  output, logs, files and RAG, as a proxy or MCP server. No API key.
  ```bash
  uv tool install --python 3.13 "headroom-ai[all]"
  headroom proxy --port 8787
  headroom mcp install
  ```
  Or `pip install "headroom-ai[all]"`. MCP config for a client that cannot
  find the command:
  ```toml
  [mcp_servers.headroom]
  command = "headroom"
  args = ["mcp", "serve"]
  ```
  Set `HEADROOM_OFFLINE=1` to keep it offline.

- **cheaper-inference/OmniRoute** — MIT. One endpoint to hundreds of models
  with free-tier routing, caching and token compression. Needs Node 22.22.2+
  (or Docker).
  ```bash
  npm install -g --ignore-scripts --include=optional omniroute
  omniroute
  ```
  Then open `http://localhost:20128`, set a password, connect a provider and
  create a key in Dashboard -> API Keys. Endpoint is
  `http://localhost:20128/v1`. Some free tiers need provider accounts; paid
  keys are optional. **Warning: it stores provider API keys on the local disk**
  (encrypted with AES-256-GCM when `STORAGE_ENCRYPTION_KEY` is set, plaintext
  without it). Ask Cameron for approval before using it or adding any key.

- **earendil-works/pi** — MIT. Agent toolkit with a coding CLI and TUI.
  Needs Node 22.19+.
  ```bash
  curl -fsSL https://pi.dev/install.sh | sh   # or: npm install -g --ignore-scripts @earendil-works/pi-coding-agent
  pi update
  ```
  Cloud note: the TUI needs an interactive terminal; use one-shot flags in a
  non-interactive cloud shell. It uses your own model provider login or key.

- **herdrdev/herdr** — Apache-2.0. Terminal runtime for running many coding
  agents side by side.
  ```bash
  curl -fsSL https://herdr.dev/install.sh | sh   # or: brew install herdr / mise use -g herdr
  herdr
  ```
  Cloud note: a TUI and background terminal server; it needs a real terminal,
  not a headless job.

- **OthersideAI/self-operating-computer** — MIT. Computer-use agent driven by
  screenshots, clicks and keys.
  ```bash
  pip install self-operating-computer
  operate
  ```
  Needs a model API key: OpenAI by default, or Gemini, Claude, Qwen or a local
  Ollama model. Cloud note: needs a desktop display plus screen recording and
  accessibility permissions; not usable in a headless cloud chat without a
  virtual desktop.

- **sickn33/agentic-awesome-skills** — MIT code, CC BY 4.0 original writing;
  imported skills keep their own terms. 4,000+ reusable agent skills.
  Install one skill with GitHub CLI:
  ```bash
  gh skill preview sickn33/agentic-awesome-skills skills/brainstorming/SKILL.md@v23.8.0
  gh skill install sickn33/agentic-awesome-skills skills/brainstorming/SKILL.md --agent codex --scope user --pin v23.8.0
  ```
  Use `--agent claude-code` for Claude Code. Do not install all skills; read
  each `SKILL.md` and check its licence first.

- **apify/apify-mcp-server** — MIT. MCP server for scraping sites, maps and
  shops through Apify Actors. Hosted endpoint `https://mcp.apify.com`.
  ```bash
  claude mcp add apify "https://mcp.apify.com" -t http
  ```
  Local stdio instead (Node 22+): `npx -y @apify/actors-mcp-server` with env
  `APIFY_TOKEN`. Free tier: connecting is free, the free plan includes $5 of
  monthly platform usage; Actor runs above that bill to the Apify account.
  Ask Cameron before running paid Actors.

- **mudler/LocalAI** — MIT. Run language, voice, image and video models on
  your own hardware. No API key.
  ```bash
  curl -sSL https://localai.io/install.sh | sh
  # or Docker Compose:
  curl -fsSL https://localai.io/install/docker-compose.yaml -o docker-compose.yaml
  docker compose up -d
  ```
  Then open `http://localhost:8080` and load a model. Cloud note: works on a
  CPU-only cloud VM, but large models need RAM or a GPU; local hardware is
  faster.
