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
  Install is a desktop GUI app (macOS/Windows/Linux) from orca.dev or
  `brew install --cask stablyai/orca/orca`. Cloud note: it does not work in
  a cloud chat; there is no headless or cloud install in the README.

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

- **Imbad0202/academic-research-skills** — CC BY-NC 4.0 (non-commercial; not
  MIT). Research to finalize pipeline.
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
