# AGENTS.md — working notes for this repository

Everything here is already installed and configured on this machine. Read this
before you install anything, reach for a cloud service, or re-derive a protocol.
If a tool is listed below, it works — the note is about how, not whether. Section 11 is the shared agent inbox and tool registry: leave notes for other agents and add new tools there.

**Buffy 2.0 autonomy layer:** the rules for what Buffy may do alone, what needs Cameron's yes, and how it runs on Freebuff live in [BUFFY-2.0.md](BUFFY-2.0.md). Read it with this file.

---

## 0. Hard rules

1. **Never write the contact address into a file.** It lives only in
   `src/lib/contact.ts` and is released by `GET /api/contact` after a click.
   Never in `content.ts`, never in a component's text, never in an `href`, never
   in structured data. All email CTAs go through `purchaseMailto()` → `/email`.
2. **stdout is protocol.** Every MCP server here speaks JSON-RPC on stdout. Log
   to stderr or the client's parser dies mid-session.
3. **`studio-out/` is gitignored** and holds every render. Commit site work and
   tooling, not frames.
4. **Both checks before a commit:**

   ```bash
   npm run typecheck && npm run build
   ```

5. **Finished files go to QuickShare.** Do not hand Cameron only a
   link or a local path. Put every finished file (video, image, doc)
   into QuickShare so he can approve it and send it to his phone.
   Then tell him the file name is in QuickShare and ready to approve.
   This includes every Instagram video from the Prompt Theory chats:
   finished reels go to QuickShare, never only a link.

---

## 1. The site

Next.js 16 (App Router) · React 19 · TypeScript · Tailwind CSS 4 · Postgres via
drizzle. Canonical origin comes from `NEXT_PUBLIC_SITE_URL`, falling back to the
Vercel production host.

```bash
npm install
npm run dev          # http://localhost:3000
npm run typecheck    # tsc --noEmit
npm run build        # production build
npm run lint         # eslint
```

`src/lib/content.ts` is the single source of brand copy, pricing and the two
portfolio builds. `src/lib/seo.ts` is the single source of canonical URLs,
metadata and every JSON-LD graph. Add a page → add its canonical and its JSON-LD
in the same commit.

**Motion system.** The homepage opens on a WebGL2 fragment shader
(`src/components/fx/VoidField.tsx`) — domain-warped fBm rendered as ink bleeding
through paper, scroll- and pointer-reactive, DPR capped at 1.5, paused by an
IntersectionObserver, single frame under `prefers-reduced-motion`. Depth comes
from `src/components/fx/Scene3D.tsx`, which writes `--scene` (0→1) and
`--scene-c` (−1→1) from scroll position; children build transforms from those
variables, so scroll work stays on the compositor and never re-renders React.
The nav inverts per section by reading `[data-nav-theme]` under its own centre
line — do not replace that with a scroll-distance guess.

---

## 2. MCP servers on this machine

Config ships in two places:

- `.mcp.json` in this package — relative args, for a client launched here.
- `../.mcp.json` at the workspace root — absolute paths, for a client opened on
  the whole workspace.

Restart the client after editing either. Verified paths and tools:

| Server | Transport | Tools |
| --- | --- | --- |
| `orr-studio` | stdio, Node | `status`, `probe`, `edit`, `poster`, `blender_status`, `blender_scene`, `blender_vse`, `blender_exec` |
| `ffmpeg-skill` | stdio, Python | 12 core tools advertised, 42 callable: cut, join, render, caption, colour, loudness, scenes, verify, probe… |
| `music` | stdio, Node | `music_status`, `music_compose`, `music_generate`, `music_master`, `music_probe` |
| `comfyui` | stdio, Python | image/video generation against a local ComfyUI at `127.0.0.1:8188` |

Smoke-test before trusting one:

```bash
npm run studio -- status        # orr-studio: Blender + FFmpeg versions
npm run music  -- status        # orr-music: engines, moods, ffmpeg
```

`orr-studio` is the fast path for cut-and-grade work: it drives the installed
Blender 4.4 and FFmpeg 9 with no npm dependencies, and its CLI is literally the
same code as the MCP server — debug with `npm run studio -- <tool> '<json>'`,
then call the identical tool over MCP.

ComfyUI lives outside this package in `../videostack`. Its `RUNBOOK.md` has the
venv interpreter and the hardware limits: Flux at 720p is roughly an hour per
image here, and Wan 2.2 A14B does not fit in RAM.

---

## 3. Orr Music — making music

`tools/music-mcp/` is a music MCP server with two backends behind one interface.

**Local engine (default).** Actually synthesises the track: diatonic harmony,
sub bass, filtered pad, arpeggio, drums, a Freeverb send and a mastered stereo
bus. Deterministic per seed, so a re-render after a change is diffable. No
network, no key, no model.

**Hosted model (optional).** Any text-to-music endpoint that follows the
documented contract, used automatically once configured.

```bash
npm run music -- --help
npm run music -- status
npm run music -- compose '{"out":"studio-out/music/bed.wav","seconds":30,"mood":"cinematic"}'
npm run music -- generate '{"prompt":"warm hopeful piano for a bakery promo","seconds":20}'
npm run music -- probe '{"input":"studio-out/music/bed.mp3"}'
npm run music -- master '{"input":"studio-out/music/bed.mp3","lufs":-14}'
npm run music -- master '{"input":"studio-out/music/bed.mp3","muxVideo":"studio-out/film.mp4"}'
```

Moods: `cinematic` (i–VI–III–VII, 84 BPM, sparse drums), `hopeful` (I–V–vi–IV,
104), `drive` (124, four-on-the-floor), `calm` (dorian, 72, no drums), `tension`
(phrygian, 96).

**Quality targets.** 48 kHz stereo, 24-bit WAV, peak −1.2 dBFS before encoding,
MP3 pass normalised to about −14 LUFS / −1.5 dBTP (the web and social target).
`music_master` retargets it. Measured here: a 12-second cinematic render takes
~5.7 s wall clock and lands at −1.2 dBFS peak, −20.7 dB RMS, flat factor 0.000
(no clipping, no silence), channels 0.7 dB apart (real stereo).

**Enabling a hosted model.**

```bash
MUSIC_API_URL=https://provider.example/v1/audio/generate
MUSIC_API_KEY=...
MUSIC_API_MODEL=            # optional, provider-specific
MUSIC_API_PROVIDER=custom   # label echoed back in the tool result
```

The endpoint must accept `POST { prompt, duration, model? }` with a bearer token
and answer with an audio URL (`audio_url` / `url` / `output` / `data.outputs[0]`)
or a `{ status_url }` to poll. If a provider's shapes differ, adapt `pickUrl()`
and `postJson()` in `lib.mjs`; nothing else changes. Recommended provider:
**WaveSpeedAI** — one key, many audio models, returns downloadable files.

**When to use what.** Local engine for beds, loops and anything that needs to be
deterministic. Hosted model when you need a real melody, a genre, or vocals — the
local engine is a synthesizer, not a producer.

---

## 3b. Motion assets — the 3D knot

Every route carries the same 3D signature: a chrome torus knot, animated as a
GIF. It is not stock art and not a CSS trick. The pipeline is:

```
Blender (3D frames) -> Resolve (timeline + render) -> ffmpeg (GIF/WebM/MP4)
```

```bash
# 1. render 40 frames at 640px (~2s/frame on this CPU)
ROOT="$(pwd -W)"
./tools/blender/blender-4.4.3-windows-x64/blender.exe --background \
  --factory-startup --python tools/motion/orb.py -- "$ROOT/studio-out/motion/orb" 40 640

# 2. import the sequence into Resolve and render it back out
py -3.12 studio-out/resolve/bridge.py call '{"target":"media_pool","method":"ImportMedia","args":[[{"FilePath":"<abs>/orb_%04d.png","StartIndex":1,"EndIndex":40}]]}'
py -3.12 studio-out/resolve/bridge.py call '{"target":"media_pool","method":"CreateEmptyTimeline","args":["VoidOrb"]}'
py -3.12 studio-out/resolve/bridge.py call '{"target":"media_pool","method":"AppendToTimeline","args":[[{"__handle__":"h:..."}]]}'
py -3.12 studio-out/resolve/bridge.py call '{"target":"project","method":"SetCurrentRenderFormatAndCodec","args":["mp4","H264"]}'
py -3.12 studio-out/resolve/bridge.py call '{"target":"project","method":"SetRenderSettings","args":[{"TargetDir":"C:\\\\Users\\\\Cameron\\\\Movies","CustomName":"void-orb","SelectAllFrames":true}]}'
py -3.12 studio-out/resolve/bridge.py call '{"target":"project","method":"AddRenderJob","args":[]}'   # note the job id
py -3.12 studio-out/resolve/bridge.py call '{"target":"project","method":"StartRendering","args":[]}'
py -3.12 studio-out/resolve/bridge.py call '{"target":"project","method":"GetRenderJobStatus","args":["<job id>"]}'

# 3. finish into the four files the site wants (into public/media/motion)
node tools/motion/encode.mjs "C:/Users/Cameron/Movies/void-orb.mp4" void-orb --fps 20 --width 480
```

**Traps that cost time here.**

- `CreateTimelineFromClips` returns `null` on this build and creates nothing.
  Use `CreateEmptyTimeline` + `SetCurrentTimeline` + `AppendToTimeline`.
- In Blender, `scene.frame_set()` **re-evaluates the action**. Set the pose
  *after* it, or every keyframe records frame 1 and you render 40 identical
  images (byte-identical files are the tell).
- There is no `primitive_torus_knot_add` operator in stock Blender. The knot is
  a poly curve sampled from the parametric equation and bevelled.
- A (2,3) knot maps onto itself every 120°, so the loop turns by exactly one
  third. That is what makes the GIF wrap with no visible seam.
- Blender resolves a *relative* output path against `C:\`, not the project.
  Always pass an absolute path.

**Which file is used where.** `void-orb.gif` is the 3D element (it animates with
zero JS, and `mix-blend-screen` drops its black plate). `void-orb.webm/.mp4` are
the lighter, smoother versions. `film.mp4` is the scored 20-second cut the blog
player uses. Posters are one real frame, so nothing ever shows a grey box.

**Components.** `VoidOrb` renders the knot. `MotionLoop` is a silent looping
plate that pauses offscreen. `VideoPlayer` is the real controls-and-sound player
used in articles. `PageHero` puts the whole treatment on every inner route —
keep new pages on it rather than writing a flat banner.

---

## 4. DaVinci Resolve is wired up and CAN be driven

Resolve 20.3.2.9 (free edition) is installed and the in-app bridge works. Any
chat that needs an edit, grade or render inside Resolve should use it instead of
ffmpeg-only finishing.

### Start it (once per Resolve session)

1. Open Resolve normally (GUI — headless cannot start the bridge).
2. **`Workspace ▸ Scripts ▸ resolve_bridge`**

The script blocks on purpose. It is a child process of Resolve, so a background
thread would die the moment the menu script returned; instead it holds a
loopback listener until Resolve exits or a client asks it to stop. It appears
"busy" in the menu while alive — that is expected, not a hang.

### Verify

```bash
py -3.12 studio-out/resolve/bridge.py health
py -3.12 studio-out/resolve/bridge.py list_projects
```

A healthy reply carries `ok: true`, `session`, `version`, `current_page` and
`keep_alive: true`. `ConnectionRefusedError [WinError 10061]` means the menu
click has not happened yet — it is not a broken install, so re-read this section
instead of rebuilding the client.

### Pieces

- Script: `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\resolve_bridge.py`
  (also installed under `%ProgramData%`). Installed by
  `python scripts/install_resolve_bridge.py`.
- Config + HMAC token: `~/.config/davinci-resolve-mcp/bridge.json`
  (port `49632`, media roots `C:\Users\Cameron`, render outputs
  `C:\Users\Cameron\Movies`).
- Client: `studio-out/resolve/bridge.py` (gitignored; recreate if missing).

### Protocol

TCP on `127.0.0.1:49632`, one JSON object per line. Every request carries

```
{protocol:"1.0", id, operation, arguments, timestamp, nonce, signature}
```

where

```
signature = HMAC_SHA256(token,
  json.dumps(request_without_signature, sort_keys=True, separators=(",",":")))
```

Replies are `{ok, result|error, keep_alive}`. Missing `protocol` →
`protocol_mismatch`; a secret in the body → `unauthorized`.

### Operations

`health`, `list_projects`, `get_project`, `list_timelines`, `get_timeline`,
`list_media`, `get_render_formats`, `save_project`, `set_current_timeline`,
`shutdown`, `reload`, `list_methods`, `get_attribute`, `release_handles`, plus a
transparent proxy `call` with `{target, method, args}` where target is one of
`resolve`, `project_manager`, `project`, `media_pool`, `current_timeline` or an
`h:...` handle from an earlier call. Handles are session-scoped and LRU-evicted.

### Hard limits that bite

- The external scripting path (`DaVinciResolveScript` / `fusionscript.dll`)
  **segfaults on this install**. The in-app bridge is the only working transport.
- Output paths are restricted to `C:\Users\Cameron\Movies`; media roots to
  `C:\Users\Cameron`. `SetRenderSettings` outside those roots is rejected.
- Image sequences import as one clip via a printf pattern:
  `ImportMedia([[{"FilePath": ".../f%04d.png", "StartIndex": 0, "EndIndex": 1439}]])`.
  A plain path imports a **single still**.
- `ImportMedia` with dict-form clip infos returns `null` on this build. Use the
  sequence form above, or the plain-string form for single files.
- The render settings that actually produced a file:
  `SetCurrentRenderFormatAndCodec("mp4","H264")` then
  `SetRenderSettings({TargetDir, CustomName, SelectAllFrames:True})`,
  `AddRenderJob()`, `StartRendering()`, then poll
  `GetRenderJobStatus(jobId)` until `JobStatus == "Complete"`.
- **No transition API.** Cuts only, or bake transitions into the source clips.

### What Resolve is good for on this project

Pre-rendered cinematic loops for the web. Resolve does not export animated GIF
or animated WebP directly, but it exports PNG/TIFF/EXR sequences and
H.264/HEVC, which ffmpeg converts:

```bash
# PNG sequence with alpha -> looping WebM for the site
ffmpeg -framerate 30 -i loop_%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -crf 28 -b:v 0 loop.webm
# H.264 loop -> palette-optimised GIF
ffmpeg -i loop.mp4 -vf "fps=24,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" loop.gif
```

For interactive 3D on the page, use WebGL in the site itself — shipping a video
for something that should respond to the pointer is the wrong tool.

---

## 5. Local models via Logfare

`../logfare.mjs` is a CLI for the Logfare OpenAI-compatible endpoint
(`https://logfare.ai/v1`). The key is read from `LOGFARE_API_KEY` or the `.env`
in the working directory and is never printed.

```bash
node ../logfare.mjs --list                       # 24 models, current ids
node ../logfare.mjs -m qwen4-max --max 4000 "…"  # strongest chat model on the tier
node ../logfare.mjs -m qwen-3.8-27b -s "Be terse." "ping"
```

- `qwen4-max` supports `chat/completions`, `messages` and `responses`.
- Reasoning models (`gemma-4-26b`, `logfare/auto`, `qwen-3.8-27b`, the stealth
  models) spend budget thinking, so the CLI floors `--max` at 1200. `finish_reason=length`
  or empty content means raise `--max` — not that the model is broken.
- Fan one brief across many models with per-model timing and usage:
  `py -3.12 tools/logfare/fanout.py brief.txt out/dir --models kimi-k2.5,glm-5`

**Known outage (2026-11-23).** Every inference route returned HTTP 404 with
`{"type":"upstream_error"}` — `/chat/completions`, `/responses` and `/messages`,
for every model including `logfare/auto` — while `GET /models` worked. That is a
provider-side failure, not a key or model problem. Retry before concluding the
integration is wrong.

---

## 6. Video tooling in this repo

- `tools/blackhole/film3.html` + `film.mjs` — raymarched frame renderer over CDP
  (`--from/--to/--resume`); `score.mjs` synthesises the score.
- `tools/short/short60.mjs` — the 60-second vertical film renderer (Canvas2D, 24
  shots, 1688 frames at 1080×1920/30).
- `tools/short/score60.py` — the Python score and mix for that film.
- `tools/studio-bridge/` — Blender + FFmpeg bridge (CLI and MCP).
- `tools/music-mcp/` — the music engine and MCP server.

---

## 7. Machine gotchas worth remembering

- **Next 16 blocks `127.0.0.1` as a dev origin by default.** Without
  `allowedDevOrigins` in `next.config.ts` the HMR socket fails the handshake and
  the page never hydrates — every client effect silently stays unrun, with no
  console error. It is in the config now; do not remove it.
- **FFmpeg 9 removed `-vsync`.** Use `-fps_mode vfr` / `-fps_mode cfr`.
- **`.env` is not read by Wrangler** if `.dev.vars` exists — keep secrets in one
  place only.
- **Windows line endings bite scripts that patch files.** Files here may be CRLF;
  a `indexOf("\n\n")` search can miss. Match on content, not on newlines, or
  normalise first.
- **Kill servers by PID, never by pattern.** The agent's own command line often
  contains the same words (`next dev`), so `pkill -f` can kill the session.
- **Screenshots need a visible window.** A minimised app still serves the page
  but refuses capture; verify through the DOM and computed styles instead of
  claiming a visual check you did not do.

---

## 8. Student developer pack (use before paid tools)

Cameron has the GitHub Student Developer Pack. Prefer these before paying for a service or spinning up billable infrastructure. Tell him before spending a credit or starting something billable.

- **Azure** — $100 credit, 25+ services. VMs, Postgres, Functions, App Service, storage, deploy pipelines. The credit expires; do not leave idle resources running. GPU quota needs a separate request and most regions refuse students.
- **GitHub Copilot Student** — frontier models in the editor, unlimited completions. Uses auto model selection and has a monthly AI credit cap with no rollover.
- **GitHub Codespaces Pro** — 4-core cloud dev machine. Opens from any laptop or a school Chromebook.
- **JetBrains all-products** — IntelliJ Ultimate, PyCharm Pro, DataGrip, Rider, WebStorm, GoLand. Needs yearly re-verification.
- **Heroku** — $13/mo for 24 months ($312). Use for an always-on process and Postgres.
- **LocalStack** — licensed AWS emulator on localhost. S3, Lambda, SQS, DynamoDB, API Gateway with no AWS account and no bill. Use it for all AWS testing.
- **Deepnote Team** — unlimited basic machines (2 vCPU, 5 GB RAM) plus warehouse integrations. Use for parallel notebooks.
- **MongoDB Atlas** — $50 credit plus a free certification exam.
- **1Password (2 years + Developer Tools)** — store API keys here or in env vars. Never write secrets in files, commits or logs. Use CLI secret injection and service accounts.
- **Datadog Pro** (10 servers, 2 years) or **New Relic** (free, about $300/mo nominal) — pick one for monitoring.
- **Clerk Pro** — auth, user management, B2B orgs and billing hooks. Use it instead of hand-rolled auth.
- **Requestly Pro** — intercept, mock and rewrite requests for debugging.
- **Termius Pro** — SSH from phone and desktop with synced keys.

**Key rules.** Never print a key. If a key is being rotated (TruffleTrade key rotation started 2026-12-24), stop using the old value and read the current one from the deployment env. Keep keys in GitHub or Vercel env vars, never in code.
---

## 9. OmniRush CLI — super subagent

OmniRush is a free coding-agent CLI with frontier models (GPT 6 Astra by
default, GPT 6.1 Sol, GPT 6 Sol, Claude Opus 5.5, Kimi K3.1 Pro). Use it as a
**super subagent**: hand it one big, self-contained job in a folder and let it
work without using this agent's own session.

- Install: `npm i -g omnirush@latest` (needs Node.js 22.19 or newer).
- Sign in: `omnirush login`, then approve the device code in the browser at
  `https://omnirush.ai/console`. One account works for the app and the CLI.
  Cameron's account is purplegalaxytomato@yahoo.com.
- Run: `omnirush` in a project folder for an interactive session,
  `omnirush -p "<prompt>"` for a one-shot task, `--continue` to resume.
  Inside the session: `/subagents` (model the sub-agents use), `/status`.
- Check the setup with `omnirush doctor`. Without a sandbox backend
  (bubblewrap, Podman or Docker) the session runs directly on the machine.
- Free: a daily token allowance that refills at 00:00 UTC under a weekly cap.
  No card. OmniRush may use sessions to train its models, so never give it
  secrets, keys or code that must stay private.
- Known outage (2026-12-25): `omnirush -p` answered "OmniRush is under
  maintenance until further notice." Retry before blaming the install.
- Give it a clear folder and a command that proves the job is done. Check its
  output before trusting it.
---

## 10. Multi-agent orchestration (Gwarden + OmniRush)

Two layers. **Gwarden** is the model layer: one API key and one
OpenAI/Anthropic-compatible endpoint (`https://gwarden.su/v1`) for about 96
models, with tool calling and context up to 1M tokens. Free promo models at
the time of writing: DeepSeek V4.1 Flash and Gemini 4 Argon. Backup endpoints:
`https://boost.gwarden.su/v1`, `https://dev.gwarden.su/v1`,
`https://emergency.gwarden.su/v1`. The key lives in `GWARDEN_API_KEY`; never
write it in a file or commit. Cameron's signup/referral link:
https://gwarden.su/cabinet?ref=QBYQ9ESLS4

**OmniRush** is the worker layer: `omnirush -p "<job>"`,
`-m <model>:<effort>`, piped input, `--continue`. Inside a session:
`/subagents`, `/tasks`, `/review`, `/fix`.

### Roles and routing

| Job | Who | Why |
| --- | --- | --- |
| Renames, extraction, formatting, one-line summaries, commit messages | Gwarden free or cheap model, called from a script | Free, fast |
| First drafts of docs, tests and sections | OmniRush with a cheap model and low effort | Uses the free daily allowance |
| Hard architecture, tricky bugs, final review | Claude Code, Codex or a frontier model | Best judgment |
| One big self-contained job in a folder | OmniRush one-shot, or `/subagents` | Keeps it out of the main session |
| Parallel independent edits | OmniRush `/tasks`, or separate Freebuff chats | Run at the same time |

Rules:

- One writer per file at a time. Do not point two agents at the same file.
- Agents share state through files (`AGENT-INBOX.md`, `AGENT-LOG.md`, output
  files in `studio-out/`), not through chat history.
- Never give OmniRush or another external agent secrets, keys or private code.
  It may train on sessions.
- Check the output of another agent before trusting it or reporting it as done.
- Ask Cameron before spending a credit or using a paid endpoint.

### Workflow 1 — two-model review before commit

```bash
# 1. Reviewer A: different model from the one that wrote the change
git diff | omnirush -p "Review this diff for real bugs only. One per line." \
  > studio-out/review-a.md

# 2. Reviewer B: a different vendor's model keeps the real bugs and fixes them
{ git diff; echo; cat studio-out/review-a.md; } | omnirush -m <other-model>:high \
  -p "Part one is a git diff; part two is a first reviewer's list. Keep only real bugs, fix them, then run npm run typecheck && npm run build."
```

Pick `<other-model>` from the list `/subagents` shows, not the model that wrote
the diff.

### Workflow 2 — Gwarden helper for cheap bulk calls

```bash
#!/usr/bin/env bash
# tools/agents/gw.sh <model> "<prompt>"  - one cheap call through Gwarden
set -euo pipefail
: "${GWARDEN_API_KEY:?set GWARDEN_API_KEY in your environment}"
curl -s https://gwarden.su/v1/chat/completions \
  -H "Authorization: Bearer $GWARDEN_API_KEY" \
  -H "Content-Type: application/json" \
  -d "$(jq -n --arg m "$1" --arg p "$2" \
      '{model:$m, messages:[{role:"user", content:$p}]}')" \
  | jq -r '.choices[0].message.content'
```

Bulk example:

```bash
for f in content/*.md; do
  tools/agents/gw.sh deepseek-v4.1-flash "Summarise in one line: $(cat "$f")"
done
```

Model ids must match Gwarden's current catalog; the free ones change. Swap the
endpoint to a backup URL if the main one is slow.

Known outage (2026-12-25): OmniRush answers "under maintenance until further
notice". Test the scripts once it clears.
---

## 11. Shared agent inbox and tool registry

AGENTS.md is the shared hub for every chat and agent in this repo. It lists
every MCP server and tool, and it is where agents leave notes and add tools.
Read this file first. Keep it current.

### Agent inbox

Leave a note here for the next agent instead of hiding it in a chat. Newest
note first. Never delete or rewrite another agent's note: reply with a new
note. Mark your own todo as done when it is finished.

Format: `- YYYY-MM-DD | agent | status | message`, where status is `note`,
`todo`, `doing`, `done` or `blocked`.

- 2026-12-26 | Buffy | note | Added sections 12 (MCP servers from the GitHub sweep) and 13 (skills from the sweep). They are not installed yet; install commands are in the sections.
- 2026-12-26 | Buffy | todo | Install and smoke-test the top section 12 and 13 picks on CameronPC, then move the verified ones into section 2.
- 2026-12-25 | Buffy | note | Added sections 9 (OmniRush), 10 (Gwarden + OmniRush workflows) and 11 (this inbox). OmniRush is under maintenance today.
- 2026-12-25 | Buffy | todo | Test workflows 1 and 2 once OmniRush is back up.

### Tool registry

When you add, fix or discover a tool, record it here in the same commit:

1. Add a section `## N. <tool name>` with what it does, install path, exact
   run command, a smoke test and the traps.
2. Add a row to the MCP table in section 2 if it is an MCP server.
3. Add a note to the inbox above, with the date it was last run.

Rules for adding tools:

- Run a tool once before you list it, and write the date you last verified it.
- Keep code under `tools/<name>/`. Do not install to system paths.
- Never record keys, tokens or passwords in this file. Write the env var name
  only.
- If a tool breaks, say so in its section and in the inbox. Do not delete the
  entry.

---

## 12. MCP servers from the GitHub sweep (not installed yet)

Added 2026-12-26 from the round 1 and 2 sweep. None of these is installed on
CameronPC yet. They are picked, not verified. Install only the one a job needs,
test it, write the date of the first good run beside it, and then add a row to
the section 2 table.

Add each server to `.mcp.json` and `../.mcp.json` (same two files as section 2)
and restart the client. Keep every server stdio, stdout clean, logs on stderr.

| Server | Repo | What it is | Reach for it in |
| --- | --- | --- | --- |
| `context7` | upstash/context7 | Live docs for libraries | Every code chat, before guessing an API (Next.js, React, Drizzle, Vercel) |
| `context-mode` | mksglu/context-mode | Keeps huge tool output out of the context window | Long logs, renders, big scrapes |
| `biomcp` | genomoncology/biomcp | PubMed, ClinicalTrials, ClinVar, openFDA | AMPforge, Algaephyte, Biology Lab |
| `mcp-for-blender` | ahujasid/mcp-for-blender | Drives Blender over MCP | Deep Blender work next to `orr-studio` |
| `chrome-devtools-mcp` | ChromeDevTools/chrome-devtools-mcp | Real Chrome DevTools for agents | Testing the store and site in a browser |
| `codebase-memory-mcp` | DeusData/codebase-memory-mcp | Code graph and memory | Large repos where grep is slow |
| `github-mcp-server` | github/github-mcp-server | Official GitHub MCP | Issues, PRs, checks |
| `draw-io` | DayuanJiang/next-ai-draw-io | Draws and edits diagrams | Plan and architecture diagrams |
| `sculta` | wrong-nebula/sculta | Small Rust 3D engine, CLI and MCP | Fast 3D motion tests |
| `worldmonitor` | koala73/worldmonitor | Geopolitics, shipping and markets with MCP | Research for Algaephyte and Prompt Theory |
| `TrendRadar` | sansan0/TrendRadar | Trend and news monitor with MCP | Prompt Theory topic picks |

First pick, install and test on CameronPC:

```bash
# context7: docs lookup, stops wrong API guesses
npx -y @upstash/context7-mcp --help

# biomcp: bio search
uvx biomcp --help        # or: pip install biomcp

# chrome-devtools: browser test
git clone https://github.com/ChromeDevTools/chrome-devtools-mcp && cd chrome-devtools-mcp && npm ci && npm run build
```

Confirm the package and command names in each repo README before adding to
`.mcp.json`; they move.

---

## 13. Skills from the GitHub sweep (use these by project)

Added 2026-12-26 from rounds 1 and 2. A skill is a folder with a `SKILL.md`; the
agent reads it before the task. Copy or install the skill where the project
chat can see it, read its `SKILL.md` first, and only then start the task. Use
what helps and skip the rest.

### Video and 3D (website project chats, Resolve and Blender work)

| Skill | Repo | Use |
| --- | --- | --- |
| OpenMontage | OpenMontageInc/OpenMontage | Prompt-to-video pipeline: script, animation, voice, FFmpeg, Remotion |
| video-shotcraft | Vincentwei1021/video-shotcraft | 124 shot recipes, beat sync, Remotion promos |
| rea-video | JuneYaooo/rea-video | Break a reference video down shot by shot, then remake it |
| explainer-video | doorlessai/explainer-video | Vox and Kurzgesagt style in Three.js |
| blender-skills (arjun988) | arjun988/blender-skills | 94 Blender skills, blockout to export |
| blender-skills (EL4CTEO) | EL4CTEO/blender-skills | Blender 5.3: modeling, UVs, PBR, rigging, animation |
| awesome-blender | agmmnn/awesome-blender | Blender add-ons, assets and AI tools |

Use `rea-video` when a clip has to match a reference. Use `OpenMontage` or
`video-shotcraft` to start a new promo from one prompt.

### Web, SEO, marketing and the shop

| Skill | Repo | Use |
| --- | --- | --- |
| marketingskills | coreyhaines31/marketingskills | CRO, copywriting, SEO, growth: orrbiologicals.com and Prompt Theory |
| claude-seo | AgriciDaniel/claude-seo | 30 SEO sub-skills, schema, GEO, local SEO |
| claude-blog | AgriciDaniel/claude-blog | Blog writer that checks sources and scores each post |
| notfair-plugin | nowork-studio/notfair-plugin | SEO, GEO, Google and Meta ads |
| seo-skills | everyinfra/seo-skills | SEO and GEO with live data |
| ecommerce-visual-copywriting-skill | feichanggege/ecommerce-visual-copywriting-skill | Product image, PDP and A+ copy |
| eCommerce-Skills | nexscope-ai/eCommerce-Skills | Product research, marketing, supply chain |
| sealeap-ecommerce-skills | xjli360/sealeap-ecommerce-skills | 198 shop skills: Shopify, Etsy, eBay, Walmart |
| styleseed | bitjaru/styleseed | UI design method, 22 workflows |
| ai-website-cloner-template | JCodesMore/ai-website-cloner-template | Next.js clone of a reference site |

### Bio and research (AMPforge, Algaephyte, Biology Lab, Prompt Theory)

| Skill | Repo | Use |
| --- | --- | --- |
| awesome-bio-agent-skills | BioTender-max/awesome-bio-agent-skills | Genomics, proteomics, single cell, protein design |
| last30days-skill | mvanhorn/last30days-skill | Research a topic across Reddit, X, YouTube, TikTok |
| ai-research-skills | WenyuChiou/ai-research-skills | Literature review, project memory, manuscripts |
| paper-search-pro | O0000-code/paper-search-pro | Paper search: arXiv, PubMed, Semantic Scholar, OpenAlex |
| agentic-awesome-skills | sickn33/agentic-awesome-skills | 3,900+ mixed skills; search it, do not install all |
| awesome-claude-skills | ComposioHQ/awesome-claude-skills | Curated skill list |

### QA, browser and memory

| Skill | Repo | Use |
| --- | --- | --- |
| qa-skills | petrkindlmann/qa-skills | 50 QA and test-automation skills; gate before deploy |
| agentic-qe | proffesor-for-testing/agentic-qe | QA agents over the whole cycle |
| awesome-qa-skills | naodeng/awesome-qa-skills | QA from requirements to release |
| agent-browser | vercel-labs/agent-browser | Browser automation CLI |
| OpenCLI | jackwener/OpenCLI | Turns any site into a CLI, 170+ adapters; store tasks |
| ego-lite | citrolabs/ego-lite | Shares the logged-in browser with agents |

### Agents, config and orchestration

| Tool | Repo | Use |
| --- | --- | --- |
| agnix | agent-sh/agnix | Lints AGENTS.md, SKILL.md and MCP configs |
| ratchet | itsthecsguy/ratchet | Turns AGENTS.md rules into checked rules |
| mda | sno-ai/mda | One .mda doc builds SKILL.md, AGENTS.md, MCP-SERVER.md |
| ECC | affaan-m/ECC | Big agent harness: skills, memory, security |
| ruflo | ruvnet/ruflo | Multi-agent swarms and orchestration |

Run `agnix` on this file after a big edit to catch broken rules or headings.

### Local music and audio (RTX on CameronPC)

| Tool | Repo | Use |
| --- | --- | --- |
| ACE-Step 1.5 | ACE-Music/ACE-Step-1.5 | Local music generation on CUDA, no API bill |
| audio.cpp | 0xShug0/audio.cpp | TTS, STT, voice clone, music |
| heartlib | HeartMuLa/heartlib | Song generation, covers, transcription |

Use ACE-Step 1.5 before a hosted music API for video beds.

---

## 14. Assets for 2D and 3D work (added 2026-12-28)

Pick real assets over AI-made ones. They look better and cost nothing.

- **Free asset library (the 4 GB one).** `website` repo `tools/asset-library/`
  (manifest, README, `download.ps1`, `download-linux.mjs`). Full tier is 4.47 GB
  on disk before unzipping: 237 files of CC0 HDRIs, PBR textures, 3D models,
  Pexels clips, Freesound SFX, Incompetech music and NASA stills. On CameronPC
  it sits in `C:\Assets`. In a cloud chat download the full tier into the
  workspace first (`.assets/`, not committed); it takes a few minutes. Each
  cloud chat has a clean machine and must pull its own copy.
- **Renderpeople free 3D people** (`renderpeople.com/free-3d-people`): scanned
  photoreal people, rigged or posed, free for commercial renders under their
  terms. Best free source for realistic people. 8K textures.
- **MakeHuman + MPFB2** (`static.makehumancommunity.org`, CC0): generate any
  realistic human shape, skin, hair, teeth and clothes. Asset packs are CC0.
  Use when one person is not enough.
- **Poly Haven furniture** (`polyhaven.com/models/furniture`): about 83 CC0
  chairs, tables, sofas and beds with PBR textures, no login needed. Add the
  whole furniture set to the library.
- **Sketchfab free filter**: CC0 / CC-BY pieces only, when an exact object is
  missing. Check the licence on each model before use.
- **Making a new object from one photo**: Hunyuan3D-2 or TRELLIS on a Kaggle
  GPU. Good for props, weak for faces; scan people, do not generate them.
- **3D plugins already picked:** see sections 12 and 13. Use `orr-studio` for
  cut-and-grade, `blender-skills` for Blender, `sculta` for fast 3D motion
  tests, and `OpenMontage` for prompt-to-video.

## 15. 2D work: scripts, hooks, voices, images (added 2026-12-28)

### Script, hooks and attention (read before writing a script)

| Skill | Repo | Use |
| --- | --- | --- |
| reel-runbook | opus-pro/reel-runbook | Hook-first scripts and frame-by-frame review of a finished short |
| shortform-video-script-builder-agent-skill | dungnotnull/shortform-video-script-builder-agent-skill | Scores hook strength, retention curve, payoff, shareability |
| youtube-agent-skill | 3ilanmer/youtube-agent-skill (also Jakeschincariol copy) | 21 hook formulas, `hookscore.py`, retention reader, Shorts cutter, title and thumbnail lint |
| claude-video-editing-god-mode | F0rger123/claude-video-editing-god-mode | `short-form-retention` skill: pattern interrupts every few seconds, loop endings |
| skills | ericmjl/skills | `video-script-writing`: open loops, hook tests, pacing, cut rhythm |
| skills | social-media-skills/skills | `short-form-video-script`: the WATCH framework |

Rules to follow on every short: win the first 1 to 3 seconds, one idea per video,
open a loop and close it last, pattern interrupt every few seconds, write the
sound-off version first, then the spoken script. Use `reel-runbook` or the
`youtube-agent-skill` hook score on a script before it goes to voice.

### Voices and TTS (free, check the weights licence)

| Model | Licence | Notes |
| --- | --- | --- |
| Kokoro-82M | Apache-2.0 | 54 voices, 8 languages, runs on CPU. Default narration model |
| Qwen3-TTS | Apache-2.0 | Clones a voice from about 3 s, 10 languages. Commercial use OK |
| VoxCPM2 | Apache-2.0 | Studio quality 48 kHz, about 8 GB VRAM, on a Kaggle GPU |
| KittenTTS 2 nano | Apache-2.0 | Tiny CPU model, offline |
| ZONOS3-Mini | Apache-2.0 | 43 languages, clones from up to 60 s |
| Piper | GPL engine | Offline and edge; check each voice's terms |
| edge-tts | free service | Already in `studio/`. Check its terms before commercial use |
| F5-TTS, XTTS-v2, Dia, VibeVoice | non-commercial or research terms | Do not use in paid or monetized videos |
| Chatterbox | MIT, retired August 2026 | Archived, no support |

### 2D motion and code renderers

| Tool | Licence | Use |
| --- | --- | --- |
| Remotion | free for individuals and up to 3 people | React scenes and batch renders; already installed |
| HyperFrames | Apache-2.0 | HTML, CSS and JS to video; `npx hyperframes init` |
| Motion Canvas | MIT | TypeScript vector explainers timed to a voice-over |
| Revideo | MIT | Motion Canvas style scenes rendered from a headless server |
| Manim (Community) | MIT | Math and science diagrams |
| Lottie | MIT | Vector loops exported from After Effects |

### 2D generation, cutouts and clean-up

- Image generation on a Kaggle GPU through ComfyUI: SDXL and FLUX.1 schnell.
- `rembg` or BiRefNet for cutouts, Real-ESRGAN for upscaling, IOPaint for
  removing objects and text from a photo.
- Generate at low resolution for drafts, final frames at 1080 wide.

### Efficiency

- Auto-Editor cuts silence and filler words from a voice track.
- `faster-whisper` writes captions and timings; it is already in `studio/`.
- On Kaggle GPU: use GGUF quantised weights, TeaCache or SageAttention for
  faster diffusion, and stop the session when the render is done.
- Before spending hours on a script, ask a free Gwarden model to score the hook
  and the retention curve.

## 16. Picking popular music for short videos (added 2026-12-29)

Goal: any agent making an Instagram Reel, TikTok, YouTube Short or ad for
Cameron must pick background music that is both popular right now and fits the
video's mood, instead of guessing.

Music Cameron actually likes for this: trending cinematic film-score sounds on
Instagram, for example the Oppenheimer score ("Can You Hear The Music"),
Blade Runner 2049 ("2049", "Mesa"), "Death of a Bluebird", Interstellar
("Cornfield Chase"), Inception ("Time"), "Experience" by Ludovico Einaudi. He
rejected royalty-free soundalike tracks for the Freebuff ad, so do not swap a
trending score for a stock track unless he agrees.

Method, in order:

1. **Find what is rising in the niche right now.** Tools: the Virlo MCP plugin
   (`Virlo-AI/Virlo-Agent-Plugin`, remote MCP at `dev.virlo.ai`, needs
   `VIRLO_API_KEY`, paid credits; shows trending sounds and hashtags on TikTok,
   YouTube Shorts and Instagram Reels, and why a video went viral); TikTok
   Creative Center trending sounds; YouTube Music charts; the Instagram in-app
   audio list (search by track name).
2. **Check the mood arc of the video:** hook, build, peak, ending. Pick a sound
   whose drop or swell lands on the biggest visual moment. For a 45 to 75 s ad,
   aim for the swell around 15 s.
3. **Check licensing before putting any audio in an exported file.** Film scores
   and chart songs are copyrighted. For organic Instagram or TikTok posts, use
   the track from the platform's own audio library when posting, so it stays
   licensed and nothing gets muted. For paid ads or files exported with the
   music baked in, only use cleared or licensed audio, or get Cameron's OK on
   the risk.
4. **Record the choice.** In `script.md` or `README.md` of the video, write the
   track name, artist, where it came from, and the exact timestamp of the drop
   or swell to cut on.
5. **Never claim a track is trending without checking it that day.**

---

## 17. Music generation tools (added 2026-12-29)

Free, open music generation. No paid API and no key. Installed on the cloud
workspace outside the git tree (`~`, not committed):

- **ACE-Step 1.5** — main text-to-music model (full songs with vocals from
  tags + lyrics). Code: `~/ACE-Step-1.5` (official `git clone` + `uv sync`,
  venv `.venv`, 7.6 GB). Weights: `~/ACE-Step-1.5/checkpoints` (9.4 GB:
  `acestep-v15-turbo` DiT, VAE, `Qwen3-Embedding-0.6B`, `acestep-5Hz-lm-1.7B`).
  Licence: MIT (repo `LICENSE` and Hugging Face model card; the brief said
  Apache 2.0, the files say MIT).
- **Demucs 4.1.0** — stem separation (`htdemucs`). Venv: `~/demucs-venv`
  (1.1 GB, CPU torch). Licence: MIT.
- **ffmpeg** — already on PATH. Trim, fades, `loudnorm`, MP3 export.
- **HeartMuLa** (`github.com/HeartMuLa/heartlib`, Apache 2.0) — backup only,
  not installed because ACE-Step worked.

How to call (scripts live in the website repo, `music/tools/`):

```bash
bash music/tools/setup_music.sh                    # repeat install (uv, clone, patch, weights, demucs)
~/ACE-Step-1.5/.venv/bin/python music/tools/generate_phonk.py \
  --caption-file music/phonk/caption.txt --lyrics-file music/phonk/lyrics.txt \
  --out-dir music/phonk/candidates --seeds 1107 2203 1408 3301 --duration 130 --steps 8
~/demucs-venv/bin/demucs -n htdemucs --two-stems vocals -o out song.wav
bash music/tools/master_phonk.sh in.wav music/phonk phonk   # trim, fades, -14 LUFS, TP < -1 dBFS, WAV + MP3
```

Notes:

- **CPU only here.** No GPU in the cloud workspace (4 cores, 15 GB RAM).
  Upstream uses float32 on CPU and gets OOM-killed; `setup_music.sh` patches
  it to accept `ACESTEP_CPU_DTYPE=bfloat16` (set by the scripts). Use
  DiT-only mode (`thinking=False`, no LM). It is slow: 25 s screen clip about
  4 to 6 min, 130 s full song about 38 min. `generate_music()` defaults to a
  600 s timeout; the scripts set `ACESTEP_GENERATION_TIMEOUT=7200`.
- **Kaggle:** T4 GPU is preferred for big jobs, but the connected Kaggle
  plugin can only list/pull kernels and check status. It cannot create or
  run a kernel. Use Kaggle when a kernel can be pushed there.
- Full setup notes and timings: `music/MUSIC-SETUP.md` (website repo).

### GPU fallback: Google Colab

- **Order:** use Kaggle first when a kernel can be pushed. If Kaggle cannot
  create or run a kernel, or has no GPU free, use Google Colab with its free
  T4 GPU.
- **Use Colab for GPU-heavy renders and training:** Blender Cycles renders,
  diffusion/ComfyUI, image and video models, audio models. This applies to
  video and 3D work. NeuroML training still prefers Kaggle.
- **From a cloud chat, no browser:** create a Colab notebook or run a script
  on a Colab runtime through the Colab API, or push it as a Kaggle-style
  notebook. If Google sign-in blocks this, save the notebook in the project
  and ask Cameron to press **Run all** once. Opening Colab and approving the
  runtime needs Cameron's Google sign-in; an agent cannot do that step.
- **CPU renders are the last resort.** Few samples plus denoise gives blurred,
  plastic-looking results. Use a GPU fallback before you ship a CPU render.

CameronPC Linux (WSL Ubuntu): no NVIDIA GPU. The machine has Intel Iris Xe
integrated graphics, so CUDA, `nvidia-smi` and OptiX do not exist there.
Never install NVIDIA drivers on it. On CameronPC Linux, use the CPU only for
light work (ffmpeg, python, Blender CPU scenes). Run every GPU render, model
training and heavy 3D job in the cloud, on Google Colab GPU (preferred) or
Kaggle GPU. For NeuroML training use Kaggle, not Colab.

---

## 18. Hyperrealism tools for images and video (added 2026-12-29)

Goal: when a video or image shot must look photographic and real
(hyperrealistic), pick the strongest tool, not a flat or cartoon look.

Tools Cameron picked (2026-12-29). All are free and open, with no paid API key:

1. **Blender MCP** (`github.com/ahujasid/mcp-for-blender`, about 42k stars):
   lets an agent build, light and render Blender scenes directly. Use it with
   Blender Cycles, HDRI world lighting, PBR materials from the 4.5 GB asset
   library (sections 14 and 15), real depth of field, motion blur, and 256 or
   more samples with denoise. Best for controllable 3D worlds: rooms, beds,
   farms, reactors, product shots. Render on Kaggle first, then Google Colab
   as the GPU fallback (section 17).
2. **ComfyUI MCP** (`github.com/artokun/comfyui-mcp`): local-first MCP server
   that drives ComfyUI, for Flux and other open image and video models. Best
   for texture passes, stills, inpainting and image-to-video.
3. **Open-Higgsfield** (`github.com/synvia-corp/Open-Higgsfield`): free open
   studio with 240+ image, video and audio models, as a Higgsfield-style tool.
   Use it only where it runs free.
4. **No paid keys.** Do not use the paid Higgsfield API, or any tool that needs
   a key, unless Cameron gives one. He said no to Virlo.

Rules for hyperrealism:

- **Real motion in every shot.** No static image with a 2D pan called "3D".
- **Check every shot for a fake look:** floating objects, wrong scale, plastic
  skin, broken physics, blurry text. Fix and re-render.
- **Photographic finish:** film grain, soft bloom, real lens depth of field and
  photographic light. No cartoon, no flat illustration.
- **Record it.** Put the shot list, tools used, samples and render times in
  that video's `README.md`.

---

## 19. Ask questions (added 2026-12-29, updated by section 20)

When a request is unclear, or has a choice that is Cameron's to make (his taste,
his money, his accounts), ask him a short question before you guess or start.

- **Ask questions when the request is unclear.** One question is fine, and a
  short numbered list is allowed when several answers are needed. Put
  everything missing in it. Never ask for what you can find out yourself.
- **Ask only when the answer changes what you build.** Otherwise pick the
  sensible option and say what you picked.
- **Never ask for passwords, keys or 2FA codes in chat.**

---

## 20. Realism, testing loops, speed and reach (added 2026-12-29)

Goal: AI video and websites must survive a close look, and a render is only one
part of the job. Detail, testing, speed, sound and reach all count.

### A. Why AI visuals look fake, and the fix for each

- **Lack of texture.** Use real scanned PBR textures (Poly Haven, ambientCG,
  scanned assets in `C:\Assets` / `.assets/`). Add imperfection maps: dust,
  fingerprints, scratches, micro-variation in roughness.
- **Overshine.** Plastic-looking specular. Add surface grime and uneven wear,
  and break up reflections.
- **Uniform color.** Add color variation, light temperature contrast, film
  grain, lens vignette, chromatic aberration, slight motion blur and depth of
  field. Avoid perfectly even lighting; use motivated practical lights.
- **Other tells to kill:** perfect symmetry, too-clean edges, repeated
  instances, floating objects, no contact shadows, static crowds, smooth water
  with frozen ripples.
- **Photo-reference check.** Before rendering, list 5 real-life details a camera
  would see in that shot (dust, seam lines, condensation, fabric weave,
  stains). The render is not done until those show.

### B. The recursive test loop (video and websites)

An agent must judge its own output before calling it done, then fix and test
again, up to 3 rounds.

- **Websites.** Drive the real page with a browser automation tool like
  Playwright MCP (`github.com/microsoft/playwright-mcp`) or the Chrome DevTools
  MCP. Click every button, submit every form, resize to phone and desktop,
  check console errors, broken links, slow loads, and take screenshots of each
  state. Fix, retest, record the pass/fail list.
- **Videos.** Take ffmpeg frame grabs and contact sheets every 2 to 4 seconds
  and view them with a vision model. Check motion heatmaps (no still shot), a
  Whisper round-trip for every spoken line, loudness (-14 LUFS), face and hand
  artifacts, and the 5-detail realism check above. Fix the failing shot,
  rerender only that shot, retest.
- Always record what failed and what changed between rounds.

### C. Speed without losing quality (free and open source only)

- **Diffusion (image and video, ComfyUI or diffusers):** SageAttention
  (`github.com/thu-ml/SageAttention`) for faster attention with almost no
  quality change; TeaCache or FBCache step caching for video models (Wan,
  Hunyuan); FP8 quantized checkpoints; `torch.compile`; xformers. Use quick
  low-step previews to check a look before the full render.
- **3D (Blender Cycles):** GPU rendering, adaptive sampling, OptiX or OIDN
  denoiser, persistent data. Render one hero frame at full quality first, then
  low-res draft animations, and only the final at full settings.
- **Audio:** faster-whisper for speech, Demucs for stems.
- **Rule:** never trade detail for speed. If a speedup changes visible quality,
  leave it out and say so.

### D. Audio listening for agents

Agents must actually hear the work, not just count numbers.

- **Speech:** faster-whisper to recover every line and check timing.
- **Music and sound:** an audio-language model to judge mood, mix and fit (for
  example Qwen2-Audio or Qwen3-Omni on Kaggle), CLAP embeddings for "does this
  sound like the brief", a spectrogram image the vision model can read, and
  Demucs stems to check vocal vs beat balance. Add LUFS loudness and true-peak
  checks. State plainly when no ear-app output was available and the check was
  indirect.

### E. Trending songs and audio

- **For posts:** prefer the platform's own trending audio library (Instagram
  in-app audio, YouTube Shorts sounds, TikTok Commercial Music Library),
  because reach is tied to it. That choice is made when posting, so ask Cameron
  before posting.
- **For local use:** yt-dlp and ffmpeg can fetch a track from a link Cameron
  provides for editing, analysis and stems. Use only audio that is licensed or
  permitted for the use; when unsure, say so and pick a trending or cleared
  track instead. Never claim a track is cleared when it is not. Keep a note in
  the repo of the song title, artist and source link for each video.

### F. Reach, not just rendering

Every finished video also gets a hook in the first 3 seconds, a strong title
and thumbnail, a caption with the real keywords, hashtags that fit, a question
at the end to drive comments, and a posting time picked for the audience. Check
against real search interest (Google Trends, YouTube search suggest) where it
is free to do so.

### G. Q&A

This overrides section 19's "one question at most". Agents may ask Cameron as
many questions as they need, grouped in one short list, before or during the
work. Still never ask what they can find out themselves, and never ask for
passwords, keys or 2FA codes in chat.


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

---

## 22. Video prompt, tool and view checklist (added 2026-12-30)

Every agent chat must read and follow this checklist for Cameron's video work.

### Prompting

- **Name the subject and the exact first 3 seconds.** Say what is on screen
  and what happens in the hook, not a vague mood.
- **Send 2 or 3 reference links.** Say which part to copy from each: format,
  pace or look. Do not send links with no note.
- **Put numbers in the brief.** Give the length, the ending and what must be on
  screen. Do not leave these open.
- **Get one still frame first.** Ask for a still of the final look before the
  full render. Check it before you render the video.
- **State the effort level in the first message.** Write "max effort" when high
  quality is wanted. Do not wait for a second message.
- **Repeat Cameron's no list in every brief:** no synthetic music, no flat
  colour, no overshine, no flat detail.
- **Show real physics in every scene.** Every 3D or animated scene needs real
  physics and motion, not still or rigid objects. Use wind where it fits:
  cloth, hair, flags, banners, trees, grass, paper, dust, rain slant, steam
  and smoke drift. Also show gravity, weight and inertia, objects settling,
  cables and hoses swaying, water ripples and splashes, fan blades spinning,
  and soft shadows moving with light. Use simulation or physically based
  animation, not static props. Check the motion in the test loop before the
  full render.

### Tools

- **Trending audio is the weak spot.** Fix it first when a video has no sound
  or the wrong sound.
- **When web search is down, use the Shorts app.** Take 3 trending sound names
  from the Shorts app and have the agent fetch those tracks by name.
- **Record what worked in AGENTS.md.** After a run, write down which tool or
  path worked last time so the next chat uses it.
- **Do not rebuild assets that are already in the asset library.** Reuse them.
  If an asset is missing, add it to the asset library manifest.

### Views

- **One channel per audience.** Algae films and AI tool films do not share a
  feed. Give each audience its own channel.
- **Post as a numbered series.** Number each part so viewers can follow it.
- **Post the same short to TikTok and Reels.** Do not post it on only one.
- **After a day, check how long people watch.** If they leave in the first 3
  seconds, remake that hook first.
- **Answer every comment in the first hour.** Pin one question to the top.
---

## 23. MagnatesMedia-style business documentary look (added 2026-12-31)

Goal: long-form business-story documentaries, usually 20 to 60 minutes and
often in parts, plus 30 to 60 second vertical reels for Prompt Theory and Orr
Biologicals that borrow the same grammar. The look is a cold-open hook in the
first seconds, then a chaptered story with characters, twists and a clear
narrator. The finish is a calm British voice, a cinematic score that rises and
drops with the story, graded b-roll and archival footage, animated money flows,
maps, charts and logos, clean on-screen text and lower thirds, documentary sound
design, and pacing that keeps a long film watchable.

Checked on 2026-12-31 from the repo files, package registries, GitHub API and
official docs. No video was rendered, edited or started for this check. Tags:

- **[repo-tested]** means an existing website-repo film or script already uses
  it, or the repo supplies the command.
- **[verified]** means the repo, package, API or docs were checked on
  2026-12-31; it was not rendered in this check.
- **[GPU fallback]** means use Kaggle first, then Google Colab (section 17), and
  do not try it on the CPU-only PC.

Where it runs: run the tools in a Freebuff cloud workspace or in Ubuntu/WSL on
CameronPC. The Android phone is for review and posting, not for running this
pipeline. The main list is free and CPU-safe. Paid tools and paid limits are
marked and must not be used without Cameron's OK. Never put keys in this file.

### Quick pick by stage

| Stage | Start with | Extra when needed |
| --- | --- | --- |
| Script and research | Exa MCP + `rea-video` skill | `OpenMontage`, `video-shotcraft` |
| Narration | Kokoro-82M, voice `bm_george` | Piper; Edge TTS for drafts only |
| Score and sound | `score.py` pattern + asset library SFX | ACE-Step 1.5 (slow on CPU), Demucs |
| Footage | Website asset library (Pexels, NASA) | NASA API, Internet Archive, Openverse, Wikimedia, yt-dlp |
| Motion graphics | Remotion + RenderComp templates | HyperFrames, Motion Canvas, Manim |
| Charts and maps | Remotion + `d3-geo` / `world-atlas` | Cartopy + Matplotlib, Plotly |
| Grade | FFmpeg filters and repo plates | `.cube` LUT with a clear licence |
| Captions and timing | faster-whisper | Whisper CLI, WhisperX, `ffmpeg-skill` |
| Assembly and checks | FFmpeg + `assemble.sh` + `ffmpeg-skill` | MoviePy, editly, auto-editor |

### A. Script and story research

- **Exa MCP** [verified: MCP `initialize` returned the Exa search server] — web
  search and clean page fetch for company history, numbers and fact-check
  leads. Stage: research.
  Call: `codex mcp add exa --url https://mcp.exa.ai/mcp` (or in MCP JSON add
  `"exa": {"type": "http", "url": "https://mcp.exa.ai/mcp"}`). Use
  `web_search_exa` and `web_fetch_exa`, then open the primary source.
  Link: https://github.com/exa-labs/exa-mcp-server. Cost/licence: server MIT;
  anonymous access works with rate limits; OAuth or an API key raises limits
  (optional, no card needed for anonymous use). Exa Agent is the paid part; do
  not use it without Cameron's OK.
- **rea-video** [verified repo, section 13] — breaks a reference film into
  shots and beats so the script, pacing and look can be matched. Stage: story
  structure and reference study.
  Call: `npx -y skills add JuneYaooo/rea-video -g -y`.
  Link: https://github.com/JuneYaooo/rea-video. Cost/licence: free; Apache-2.0.
- **OpenMontage** [verified repo, section 13] — full research-to-script-to-assets
  pipeline with free paths (Piper, Archive.org/NASA/Wikimedia, Remotion or
  HyperFrames). Stage: research, script and rough assembly. Use only the skills
  the job needs; it is large and some optional providers need keys.
  Call: `npx -y skills add OpenMontageInc/OpenMontage -g -y`.
  Link: https://github.com/OpenMontageInc/OpenMontage. Cost/licence: free core
  path; AGPL-3.0 code, so check the licence before redistributing modified code.
- **video-shotcraft** [verified repo, section 13] — 124 shot recipes and beat
  sync ideas. Stage: shot design.
  Call: `npx -y skills add Vincentwei1021/video-shotcraft -g -y`.
  Link: https://github.com/Vincentwei1021/video-shotcraft. Cost/licence: free;
  Apache-2.0.

For every film, write claims with dates and links into `sources.md`. A business
story needs a source for every number, quote and turning point. Use Exa for
leads and `web_fetch_exa` for the full page; do not cite a search snippet.

### B. Narration (TTS)

- **Kokoro-82M, voice `bm_george`** [repo-tested in `video/beds-remake`] — calm
  British male narrator on CPU. Stage: final narration. Official package:
  ```bash
  pip install "kokoro>=0.9.4" soundfile
  sudo apt-get install -y espeak-ng   # WSL/Linux; Windows uses the espeak-ng MSI
  python3 - <<'PY'
  from kokoro import KPipeline
  import soundfile as sf
  pipe = KPipeline(lang_code="b")     # b = British English
  text = "The company was worth more than its owners knew."
  for i, (_, _, audio) in enumerate(pipe(text, voice="bm_george")):
      sf.write(f"vo-{i:02d}.wav", audio, 24000)
  PY
  ```
  Repo pattern (ONNX, no PyTorch): put `kokoro-v1.0.onnx` and `voices-v1.0.bin`
  from the `model-files-v1.1` release in `$KOKORO_DIR` (default `/tmp/kokoro`),
  then `python3 video/beds-remake/scripts/tts_kokoro.py bm_george 0.95`. That
  script reads its own `lines.py`; copy it for a new film's lines.
  Link: https://github.com/hexgrad/kokoro and
  https://github.com/thewh1teagle/kokoro-onnx. Cost/licence: free, no key;
  Kokoro-82M and weights Apache-2.0; `kokoro-onnx` MIT.
- **Piper** [verified] — lightweight CPU fallback. Stage: fast drafts and cheap
  narration. Voice `en_GB-northern_english_male-medium` is British male.
  ```bash
  pip install piper-tts
  python3 -m piper_tts.download_voices en_GB-northern_english_male-medium
  python3 -m piper_tts -m en_GB-northern_english_male-medium -f vo.wav -- "Narration text."
  ```
  Link: https://github.com/OHF-Voice/piper1-gpl. Cost/licence: free, no key;
  engine GPL-3.0-or-later; that voice is CC BY-SA 4.0 (check the voice card and
  give credit). Piper grants no licence over voices; other voices have other
  terms.
- **Edge TTS** [repo-tested in `video/best-free-ai-providers`; service is
  remote] — quick draft narration with word timings. Stage: draft only.
  ```bash
  pip install edge-tts
  edge-tts --voice en-GB-RyanNeural --rate=-8% --text "Narration text." \
    --write-media vo.mp3 --write-subtitles vo.srt
  ```
  Link: https://github.com/rany2/edge-tts. Cost/licence: free service, no key
  or card; wrapper LGPL-3.0/MIT; Microsoft service terms and voice
  availability apply and can change. Check terms before a monetised release;
  use Kokoro or Piper when the voice must be reproducible and cleared.

### C. Score, sound design and mix

- **Original score template `video/beds-remake/scripts/score.py`**
  [repo-tested] — NumPy/SciPy score with felt piano, detuned strings, sub bass,
  soft kick, swells and impacts. Chord changes follow the shot plan, so it is a
  good pattern for chapter rises, drops and resolves. Stage: original score.
  Call: `python3 video/beds-remake/scripts/score.py` (copy the file and edit
  `PLAN` and `CHORDS` for a new film; the 68 s score took about 78 s on 4 vCPU).
  Link: https://github.com/cameronorr2011-beep/website/blob/main/video/beds-remake/scripts/score.py.
  Cost/licence: free, no key; original work, no third-party samples or credit.
  Read the section 22 no-list before shipping: it is a starting bed, not a
  finished orchestral score.
- **ACE-Step 1.5** [repo-tested on CPU; section 17] — text-to-music model for
  fuller cues, vocals or stems. Stage: score and song cues. Install with
  `bash music/tools/setup_music.sh` from the website repo. The existing
  `music/tools/generate_phonk.py` is set up for phonk (`instrumental=False`);
  for a documentary cue, copy it and set `instrumental=True` with a score
  caption, or use the `acestep` Python API from `MUSIC-SETUP.md`. CPU timings:
  about 4 to 6 min for 25 s and about 38 min for 130 s on 4 vCPU. Link:
  https://github.com/ACE-Music/ACE-Step-1.5 and
  https://github.com/cameronorr2011-beep/website/blob/main/music/MUSIC-SETUP.md.
  Cost/licence: free, no key; code and weights MIT; about 17 GB disk. Faster on
  a Kaggle or Colab GPU [GPU fallback].
- **Demucs** [repo-tested; section 17] — split a track into stems for ducking or
  removing vocals. Stage: audio cleanup. Call:
  `~/demucs-venv/bin/demucs -n htdemucs --two-stems vocals -o out track.wav`.
  Link: https://github.com/adefossez/demucs. Cost/licence: free, no key; MIT.
  The old `facebookresearch/demucs` repo is archived; the PyPI package still
  works in the tested venv.
- **Freesound CC0 SFX through the website asset library** [repo-tested; section
  14] — whooshes, impacts, room tone and foley for cuts, reveals and money
  moves. Stage: sound design.
  Call: `node tools/asset-library/download-linux.mjs --tier 1 --dest .assets --only sfx`
  from the website repo (Windows: `.\tools\asset-library\download.ps1 -Only sfx`).
  Link: https://github.com/cameronorr2011-beep/website/blob/main/tools/asset-library/README.md.
  Cost/licence: free, no key; listed files are CC0 1.0. Check the licence on
  any new Freesound item before adding it to `sources.json`.
- **Repo mix and master scripts** [repo-tested] — `video/beds-remake/scripts/mix.py`
  ducks music under the voice, places SFX, writes stems and lands at -14 LUFS;
  `music/tools/master_phonk.sh in.wav out/cue score` does two-pass loudness
  normalisation to -14 LUFS with true peak under -1.5 dBTP and writes WAV +
  MP3. Stage: mix and master.
  Link: https://github.com/cameronorr2011-beep/website/tree/main/music/tools.
  Cost/licence: free; FFmpeg build LGPL/GPL, repo scripts are project code.

### D. Stock and archival footage

- **Website asset library** [repo-tested; section 14] — 11 Pexels clips, 10
  NASA stills, 10 Freesound SFX and 6 Incompetech beds in tier 1. Stage: b-roll,
  SFX, temp music. Linux/cloud:
  `node tools/asset-library/download-linux.mjs --tier 1 --dest .assets --only video,sfx,music,images`.
  Windows:
  `powershell -ExecutionPolicy Bypass -File .\tools\asset-library\download.ps1 -Only video,sfx,music,images -BudgetGB 5`.
  Link: https://github.com/cameronorr2011-beep/website/tree/main/tools/asset-library.
  Cost/licence: free, no key. Pexels licence allows commercial use with rules
  (do not sell unaltered clips, do not imply endorsement); NASA stills are
  generally public domain (no NASA logo or endorsement; third-party items are
  marked); Freesound items are CC0; Incompetech music is CC BY 4.0 and the
  credit line in `LICENSES.txt` is required. Add new sources to `sources.json`
  and rebuild the manifest instead of hotlinking.
- **NASA Image and Video Library API** [live verified: 225 `apollo` video hits]
  — search and download NASA video and stills. Stage: archival space, tech and
  engineering footage.
  Call: `curl 'https://images-api.nasa.gov/search?q=apollo&media_type=video&page_size=5'`
  then open the item's `collection.json` for file URLs.
  Link: https://images.nasa.gov. Cost/licence: free, no key; NASA material is
  generally not subject to U.S. copyright, but do not use the insignia or
  imply endorsement, and check third-party credits.
- **Internet Archive `ia` CLI** [verified docs; live search returned 10,605
  Prelinger movie items] — search and download public archival film. Stage:
  archival b-roll and period texture.
  ```bash
  python3 -m pip install internetarchive
  ia search 'collection:prelinger AND mediatype:movies' --parameters="page=1&rows=20"
  ia metadata IDENTIFIER
  ia download IDENTIFIER --glob="*.mp4"
  ```
  Link: https://archive.org/developers/internetarchive/cli.html. Cost/licence:
  free; client AGPL-3.0; public search/download needs no account. Item rights
  vary; read each item's rights field and do not assume public domain.
- **Openverse API** [live verified: HTTP 200 for `audio/?q=rain`] — search CC
  and public-domain audio and images. Stage: stills and sound.
  Call: `curl 'https://api.openverse.org/v1/audio/?q=rain&page_size=5'`.
  Link: https://api.openverse.org. Cost/licence: free; anonymous access is
  rate-limited and registration is optional for higher limits; Openverse does
  not verify each licence, so open the source page and record the licence.
- **Wikimedia Commons API** [live API; one search hit a "too busy" response, so
  retry] — public-domain and CC images, logos and historical photographs.
  Stage: company history and archival stills.
  Call (with a descriptive User-Agent):
  `curl -A 'Mozilla/5.0 your-agent' 'https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=stock%20exchange%201929&gsrnamespace=6&gsrlimit=5&prop=imageinfo&iiprop=url|extmetadata&format=json'`.
  Link: https://commons.wikimedia.org/wiki/Commons:API. Cost/licence: free, no
  key; each file has its own licence and attribution in `extmetadata`.
- **yt-dlp** [verified repo; active] — fetch public-domain or CC archival from
  supported sites when no direct download exists. Stage: archival retrieval.
  Call: `python3 -m pip install -U yt-dlp` then
  `yt-dlp -f "bv*[height<=1080]+ba/b" URL`. Link:
  https://github.com/yt-dlp/yt-dlp. Cost/licence: free; Unlicense (bundled
  executables include GPL code). Use only for material you have the right to
  use; a Creative Commons filter does not replace checking the licence.

Record every clip's URL, author, licence, required credit and download date in
`sources.md`. Do not use a real company logo or person in a way that suggests
sponsorship or endorsement.

### E. 2D motion graphics and kinetic text

- **Remotion** [repo present, section 15; current docs checked] — React and
  TypeScript video for chapter cards, lower thirds, callouts, counters, charts,
  maps, money-flow scenes and word-timed captions. Stage: motion graphics and
  kinetic type.
  ```bash
  npx create-video@latest --yes --blank --skills my-film
  cd my-film && npm run dev
  npx remotion render src/index.ts <CompositionId> out/scene.mp4 --codec=h264
  ```
  Link: https://www.remotion.dev/docs. Cost/licence: source-available; free for
  an individual and for teams of up to 3 people, including commercial use and
  automated cloud renders. Companies of 4 or more need a paid Company License
  (Automators is $0.01 per render with a $100/month minimum at check date).
  Cameron qualifies for the free licence. First render downloads headless
  Chrome; CPU-safe.
- **Remotion Agent Skills** [verified docs] — teach an agent Remotion markup,
  maps, captions, rendering and best practices. Stage: build help.
  Call: `npx remotion skills add` inside a Remotion project, or
  `npx skills add remotion-dev/skills`. Skills include `/remotion-markup`,
  `/remotion-maps`, `/remotion-captions`, `/remotion-render`.
  Link: https://www.remotion.dev/docs/ai/skills. Cost/licence: free, no account.
  The Remotion MCP server at `https://remotion.dev/mcp` is only for licence and
  team management and needs an account; skip it. Skills edit code directly.
- **RenderComp free Remotion templates** [verified repo; 50 template folders and
  package scripts present] — MIT components including `chapter-title`,
  `kpi-counter`, `bar-chart-anim`, `line-chart-anim`, `kinetic-word-stack`,
  `end-card`, transitions and counters. Stage: chapter cards, charts, kinetic
  type. Call:
  ```bash
  git clone https://github.com/RenderComp/free-remotion-templates.git
  cd free-remotion-templates && npm install
  npm run dev
  npm run render -- chapter-title   # writes out/chapter-title.mp4
  ```
  Link: https://github.com/RenderComp/free-remotion-templates. Cost/licence:
  free; templates MIT; Remotion's own licence still applies. No fonts, images
  or audio are bundled.
- **remotion-motion-kit** [verified repo; package scripts present] — six
  data-driven MIT components: kinetic title, lower third, word-by-word
  captions, logo reveal, stat card and transitions in 16:9, 9:16 and 1:1.
  Stage: lower thirds and captions. Call: `git clone`, `npm install`, then
  `npm run dev`; render with `npx remotion render <Id> out/clip.mp4`.
  Link: https://github.com/soylepanke/remotion-motion-kit. Cost/licence: MIT
  templates; Remotion licence applies. Small project; inspect before relying.
- **calcuforge/remotion-video-template** [verified repo; README and scripts
  present] — YAML-driven explainer/documentary template with 14 components
  (quotes, stats, charts, timelines, flowcharts, tables, diagrams) and
  horizontal/vertical outputs. Stage: chapter/data scenes. Call: `npm install`,
  `npm run studio`, or `node render-yaml.mjs config.yaml --output out/video.mp4`.
  Link: https://github.com/calcuforge/remotion-video-template. Cost/licence:
  free; repo metadata says Apache-2.0 while `package.json` says MIT, so check
  the licence before reuse. Small project; test first.
- **HyperFrames** [verified repo and docs; also section 21] — writes HTML, CSS
  and JS and renders deterministic MP4 locally; no React needed. Its registry
  has about 450 editable blocks including titles, kinetic type, captions,
  charts, maps and transitions. Stage: motion graphics, captions, HTML scenes.
  ```bash
  npx hyperframes skills update     # core skills; or: npx skills add heygen-com/hyperframes
  npx hyperframes init my-video
  npx hyperframes preview
  npx hyperframes render
  ```
  Link: https://github.com/heygen-com/hyperframes. Cost/licence: free locally;
  Apache-2.0; Node 22.19+ and FFmpeg. `cloud render` and hosted Studio need a
  HeyGen account (optional); stay local for no account.
- **Motion Canvas** [verified repo and quickstart] — TypeScript vector scenes
  timed to a voiceover, with a browser editor. Stage: explainer diagrams and
  voice-synced vector scenes. Call: `npm init @motion-canvas@latest` (or
  `npm exec @motion-canvas/create@latest`), then install the Video (FFmpeg)
  exporter. Link: https://motion-canvas.io/docs/quickstart. Cost/licence: free;
  MIT. Rendering is driven from its editor; it is less headless-friendly than
  Remotion or HyperFrames, so use it only when its editor or vector style is
  worth it.
- **Manim Community** [verified repo and PyPI] — Python animation for precise
  diagrams, formulas, arrows and money-flow explainers. Stage: one or two
  hero diagrams. Call: `pip install manim` (needs FFmpeg, Cairo and Pango on
  Linux/WSL; see install docs), then `manim -ql scene.py MoneyFlow`.
  Link: https://www.manim.community. Cost/licence: free; MIT (ManimCE and
  3b1b LLC). CPU-safe; complex scenes are slow, so preview at low quality.

### F. Charts and maps

- **Remotion + `d3-geo`, `topojson-client`, `world-atlas`, `@remotion/paths`**
  [verified npm packages] — draw animated routes, arrows, money flows, country
  highlights and charts as SVG inside a Remotion scene. Stage: animated maps
  and money flows. Call inside the project:
  `npm i d3-geo topojson-client world-atlas @remotion/paths`; animate stroke
  dash offsets or use the `/remotion-maps` skill. Link:
  https://github.com/d3/d3-geo and https://github.com/topojson/world-atlas.
  Cost/licence: free; ISC (D3/topojson/world-atlas), MIT (`@remotion/paths`);
  Remotion licence applies to the renderer. Natural Earth map data is public
  domain.
- **Cartopy + Matplotlib** [verified PyPI and docs] — render data-driven maps
  and charts as PNG frames, then encode with FFmpeg. Stage: maps and charts
  with real data. Call: `pip install cartopy matplotlib`; use
  `matplotlib.animation.FuncAnimation` with
  `animation.FFMpegWriter(fps=30)` (FFmpeg on PATH), or save frames and run
  FFmpeg. Link: https://scitools.org.uk/cartopy/docs/latest/. Cost/licence:
  free; Cartopy BSD-3-Clause; Matplotlib PSF-style licence. Natural Earth data
  downloads on first use; cache it for offline runs.
- **Plotly.py** [verified PyPI and docs] — quick interactive and animated charts
  (bar races, line charts, maps) for exploration and export. Stage: chart
  prototypes. Call: `pip install plotly`; in Python use Plotly Express with
  `animation_frame=...`. Link: https://plotly.com/python/animations. Cost/
  licence: free; MIT; works offline with no account. Export stills or use its
  HTML output as a look reference; it is not a headless video editor.

### G. Grading, LUTs and the film finish

- **FFmpeg filter grade** [filters present in the workspace build; repo pattern
  tested] — applies a `.cube` LUT, curves, contrast, saturation, vignette,
  grain and sharpening in one pass. Stage: grade and film finish.
  ```bash
  ffmpeg -y -i in.mp4 -vf "lut3d=file=look.cube,eq=contrast=1.04:saturation=0.96,curves=master='0/0 0.25/0.23 0.75/0.78 1/1',vignette=PI/5,noise=alls=4:allf=t+u,unsharp=5:5:0.4" -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
  ```
  Link: https://ffmpeg.org/ffmpeg-filters.html. Cost/licence: free; FFmpeg
  build LGPL/GPL. If no LUT is available, drop `lut3d` and use
  `curves`/`eq`/`colorbalance`; keep the same grade across a chapter.
- **Repo plate and finish code** [repo-tested] — `video/beds-remake/scripts/build_plates.py`
  and `render.py` show the per-shot grade, soft bloom, vignette and per-frame
  grain pattern; `video/freebuff/scripts/gfx.py` has the typography, grain and
  vignette toolkit. Stage: grade and finish templates. Copy the functions into
  the new film; do not edit an old film to make a new one. Link:
  https://github.com/cameronorr2011-beep/website/tree/main/video/beds-remake/scripts.
  Cost/licence: free; project code (NumPy, Pillow, OpenCV, FFmpeg).
- **LUT files** — no LUT pack is bundled here. Stage: grade. Use a `.cube` file
  whose licence is recorded with the project. FreshLUTs (https://freshluts.com) is a free
  community library, but each LUT has its own licence; do not assume commercial
  use. On CameronPC, section 4's Resolve is the hand-grade option; in a cloud
  chat use FFmpeg.

### H. Captions, timing and transcripts

- **faster-whisper** [repo-tested in `video/beds-remake` and
  `video/best-free-ai-providers`] — fast CPU transcription with optional word
  timestamps; also the Whisper round-trip check. Stage: captions and QA.
  ```bash
  pip install faster-whisper
  python3 - <<'PY'
  from faster_whisper import WhisperModel
  model = WhisperModel("small.en", device="cpu", compute_type="int8")
  segments, info = model.transcribe("mix.wav", word_timestamps=True)
  for s in segments:
      for w in s.words:
          print(f"{w.start:.2f} {w.end:.2f} {w.word}")
  PY
  ```
  Repo pattern for script-to-word timing:
  `VOICE=bm_george python3 video/beds-remake/scripts/voice_timing.py`.
  Link: https://github.com/SYSTRAN/faster-whisper. Cost/licence: free, no key;
  MIT; models download on first use.
- **OpenAI Whisper CLI** [verified repo and PyPI] — simple fallback for an SRT
  or VTT from a finished mix. Stage: captions. Call:
  `pip install -U openai-whisper` then
  `whisper mix.wav --model small --output_format srt`. Link:
  https://github.com/openai/whisper. Cost/licence: free, no key; MIT; heavier
  and slower than faster-whisper on CPU.
- **WhisperX** [verified repo and PyPI] — word-level alignment and optional
  speaker labels. Stage: word timing when TTS timings are missing. Call:
  `pip install whisperx` then
  `whisperx vo.wav --compute_type int8 --device cpu`. Link:
  https://github.com/m-bain/whisperX. Cost/licence: free; BSD-2-Clause; basic
  alignment needs no key, but speaker diarization needs a Hugging Face token
  and model agreement (optional; skip unless needed).
- **Kinetic caption patterns** [repo-tested] — `video/best-free-ai-providers/scripts/captions.py`
  and `make_srt.py` build 1 to 4 word cues, highlight the current word and
  write an SRT; `@remotion/captions` and `remotion-motion-kit` do the same in
  Remotion. Stage: burned-in captions. Keep cues inside one sentence, never
  cover a face or key text, and read them on a phone frame. Link:
  https://github.com/cameronorr2011-beep/website/tree/main/video/best-free-ai-providers/scripts.
  Cost/licence: free; project code; `@remotion/captions` MIT.

### I. Assembly, edit automation and checks

- **FFmpeg** [repo-tested; workspace has 7.0.2] — concat, trim, overlays,
  subtitles, loudness, mux and encode. Stage: assembly and delivery.
  ```bash
  bash video/beds-remake/scripts/assemble.sh /tmp/beds/frames
  ffmpeg -f concat -safe 0 -i parts.txt -c copy silent.mp4
  ffmpeg -i silent.mp4 -i audio/mix.wav -c:v copy -c:a aac -b:a 320k \
    -shortest -movflags +faststart final.mp4
  ```
  Link: https://ffmpeg.org. Cost/licence: free; LGPL/GPL depending on the
  build. `assemble.sh` writes a 1080x1920 H.264/AAC master with BT.709 tags and
  faststart; copy it as the encode template.
- **ffmpeg-skill** [verified npm and `--help` in the cloud workspace] — agent
  skill and MCP server for one-command edits, frames, captions, loudness and
  review checks. Stage: assembly, captions, QA. Section 2 has a local
  `ffmpeg-skill` on CameronPC; the public npm package is the cloud route.
  ```bash
  npx ffmpeg-skill setup
  npx ffmpeg-skill setup speech     # local Whisper small, about 250 MB
  ffmpeg-skill look film.mp4 --strip
  ffmpeg-skill edit in.mp4 -o out.mp4 --from 0:10 --to 0:40 --frame 9:16 --lufs -14
  ffmpeg-skill make short talk.mp4 --max-seconds 60
  ```
  MCP config: `{"mcpServers":{"ffmpeg-skill":{"command":"npx","args":["-y","ffmpeg-skill","mcp"],"env":{"FFMPEG_SKILL_ROOTS":"/path/to/media"}}}}`.
  Link: https://github.com/kajisho5/ffmpeg-skill. Cost/licence: free, no key;
  MIT; Node 18+. It does not sandbox untrusted media, and it checks the file it
  writes.
- **MoviePy** [verified repo and PyPI] — Python compositing when the edit is
  easier as code than as an FFmpeg graph. Stage: scripted assembly. Call:
  `pip install moviepy`; `from moviepy import VideoFileClip, TextClip, CompositeVideoClip`.
  Link: https://github.com/Zulko/moviepy. Cost/licence: free; MIT; slower than
  direct FFmpeg because frames pass through Python.
- **editly** [verified repo and PyPI] — declarative JSON5 timeline for clips,
  images, titles, transitions and music. Stage: quick b-roll assembly.
  Call: `npm i -g editly` or `npx editly --help`; run with a JSON5 spec.
  Link: https://github.com/mifi/editly. Cost/licence: free; MIT; last pushed
  2025-05; Linux may need `headless-gl` packages. Prefer FFmpeg or
  `ffmpeg-skill` for long films.
- **auto-editor** [verified repo and PyPI] — cuts silence and dead air from a
  scratch narration or talking take. Stage: rough pacing pass. Call:
  `pip install auto-editor` then `auto-editor input.mp4 --margin 0.2sec`.
  Link: https://github.com/WyattBlue/auto-editor. Cost/licence: free; Unlicense.

### How to use this list

#### Long-form film, 20 to 60 minutes, usually in parts

1. **Research and script.** Use Exa MCP and `rea-video` on one reference film.
   Write `sources.md` first, then a chapter outline. Open with a cold-open hook
   in the first 5 to 15 seconds, then chapters of 5 to 10 minutes. Each chapter
   needs a question, a turn, a number and a cliffhanger into the next part.
2. **Voice.** Generate narration with Kokoro `bm_george` at about 0.95 speed.
   Keep one line or paragraph per file. Run `voice_timing.py` or
   faster-whisper to get word times, and write the SRT.
3. **Score and sound.** Make a score map per chapter: low bed under narration,
   rise into each reveal, drop or hush before the twist, resolve at the end.
   Use the `score.py` pattern for original cues, ACE-Step for a fuller cue,
   Freesound CC0 SFX for whooshes and impacts, and `mix.py` or FFmpeg for
   ducking and -14 LUFS master. Check section 16 and section 22 before shipping
   any music.
4. **Footage.** Pull the asset library first (section 14). Use NASA, Internet
   Archive, Openverse and Wikimedia for archival shots, and yt-dlp only for
   cleared material. Log every licence. Apply section 20.A to every live shot:
   real texture, grain, vignette, motivated light, and no static AI pan called
   motion.
5. **Motion graphics.** Build a small Remotion project and reuse
   RenderComp components for chapter cards, counters and charts. Add money-flow
   scenes with React/SVG plus `d3-geo` and `world-atlas`. Use HyperFrames for
   HTML blocks if it is faster, and Manim for one or two hero diagrams. Render
   1080p 30 fps scene by scene; keep a still of each new look first (section 22).
6. **Grade.** Grade a test frame before the full chapter: FFmpeg `lut3d` or
   `curves`, then `eq`, `vignette`, mild `noise` and `unsharp`. Match all
   chapters to one look. Keep faces natural; do not crush blacks.
7. **Assemble.** Build each chapter as its own MP4, join with FFmpeg concat,
   mux the final mix, and encode with `assemble.sh` as the template. Name parts
   `part-1`, `part-2`, and so on, and keep each part under the upload limit.
8. **Run the section 20.B loop.** Pull a contact sheet every 2 to 4 seconds,
   check motion heatmaps, run a Whisper round-trip on every spoken line, check
   -14 LUFS and true peak, and play the first minute on the phone. Fix only the
   failing shot or chapter and re-check, for up to 3 rounds. If a shot needs
   Blender, diffusion or a heavy audio model, send that job to Kaggle first and
   Colab second [GPU fallback]; do not stall the whole film on it.

#### Short 9:16 reel, 30 to 60 seconds (Prompt Theory, Orr Biologicals)

1. **Hook first.** One claim, question or visual shock in the first 1 to 3
   seconds. No logo intro. Use the section 15 hook skills and the section 20.F
   reach rules; pick one audience per reel (section 22).
2. **Script.** About 70 to 120 words. Five to eight beats, one open loop, close
   it in the last 3 seconds, then one question for comments. Use a calm British
   narrator, not a hype voice.
3. **Voice and captions.** Kokoro `bm_george`, 0.95 to 1.0 speed. Align with
   faster-whisper. Break captions into 1 to 3 words, highlight the spoken word,
   and keep text inside the 9:16 safe area.
4. **Picture.** Six to ten shots at 2 to 4 seconds each, or Remotion/HyperFrames
   scenes with kinetic text, one chart or one money-flow animation. Use the
   Pexels clips or real archival stills before generated visuals. Grade every
   shot with the same FFmpeg chain.
5. **Music and sound.** For organic posts, choose the sound in the platform's
   own library at posting time (section 16) and keep a cleared score or CC0
   SFX for the exported file. Put the drop, hit or silence on the turn.
6. **Assemble and check.** Render 1080x1920 30 fps with `assemble.sh` or
   `ffmpeg-skill`; check -14 LUFS, true peak, first frame and first 3 seconds.
   Pull frames at 0, 1 and 2 seconds, run the Whisper round-trip, and watch it
   on the phone before posting.

### How this fits the earlier sections

- **Realism, section 20.A and section 18.** The style is built from real
  graded b-roll, real archival footage and real-company logos used for
  commentary. Use the 5-detail check before any render or grade. Grain, bloom
  and vignette help after the shot has real texture; they do not rescue a
  plastic or frozen image.
- **Music, sections 3, 16 and 17.** Use section 17's ACE-Step and Demucs and
  the website's `score.py` / `mix.py` patterns for the film score. Use section
  16 for short-form trending audio and licensing. Section 22's "no synthetic
  music" rule still wins: do not ship a thin generated synth bed. Arrange or
  replace it until it passes a listen, record the source and licence in
  `script.md` or `README.md`, and mark the exact drop or swell.
- **Testing loop, section 20.B and 20.D, checklist section 22.** Stills first;
  frame grabs every 2 to 4 seconds; motion check; Whisper round-trip; loudness
  and true peak; review on the phone; fix only what failed; record what failed
  and what changed. `ffmpeg-skill look` and `review` speed this up in a cloud
  chat. If no audio-language model is available, say the audio check was
  indirect.
- **Asset library, section 14.** Reuse the 4 GB library before downloading new
  clips. Add missing assets to `sources.json` and rebuild the manifest.
- **Install rules, section 21.** Install only what the job needs. No paid API,
  key or account without Cameron's OK. Keep secrets out of this public file.

### Top five for this look

1. **Exa MCP + `rea-video` / OpenMontage skills** — research, fact trail and
   reference-driven story structure.
2. **Kokoro-82M, `bm_george`** — calm British narration on CPU, Apache-2.0.
3. **Remotion + RenderComp free templates** — chapter cards, money flows,
   charts, maps, lower thirds and kinetic captions; free for Cameron.
4. **Original `score.py` pattern + Freesound CC0 SFX (asset library)** — a score
   that follows the story and cleared sound design; use ACE-Step for fuller
   cues when time allows.
5. **FFmpeg + `assemble.sh` + `ffmpeg-skill` + faster-whisper** — assembly,
   grade, captions, loudness and the test loop in one free CPU chain.

### What was not included, and what is still unverified

- **Website repo note:** `cameronorr2011-beep/website` has no `AGENTS.md` on
  `main` at check date. This section is appended to the numbered guide in
  `cameronorr2011-beep/voidbuilds` (`AGENTS.md`), where sections 17, 20 and 22
  live. No earlier section was changed.
- **Dropped, paid or gated:** Stable Audio Open Small (Hugging Face access is
  gated and needed login; CPU use not verified), MusicGen weights
  (non-commercial), paid Higgsfield/WaveSpeedAI/Virlo APIs, paid Exa Agent, and
  Remotion's Company License for teams of 4 or more. Desktop-only editors
  (Resolve, Kdenlive, Shotcut, FilmCraft) are not in the cloud list; Resolve on
  CameronPC stays under section 4.
- **Verified but not rendered here:** Remotion, the Remotion templates,
  HyperFrames, Motion Canvas, Manim, Cartopy, Plotly, MoviePy, editly and
  auto-editor were checked by repo, registry, package and docs only. Exa MCP
  passed `initialize`; a live search through it was not run. Edge TTS voice
  availability and Internet Archive file downloads were not run end to end.
  Run one short test before trusting a new install.

---

## 24. CadQuery and the CAD skill for 3D-printed parts (added 2026-12-31)

CadQuery is a free Python CAD library (`CadQuery/cadquery`). It builds exact
3D models in code and exports STEP and STL files ready for 3D printing.

The paired agent skill is `flowful-ai/cad-skill`. It gives an agent a workflow
for designing functional printed parts: dimensions, tolerances, fits and print
orientation.

Install: `pip install cadquery`. Use a local folder or `--user`. Never use apt.
It works headless in cloud chats and on CameronPC.

Use it for Orr Biologicals and Algaephyte printed parts, for example the
3D-printed brackets for the 2 in acrylic tube and the 12V LED strip on the
drop-in photobioreactor, and sensor box mounts.

Minimal example:

```python
import cadquery as cq

result = cq.Workplane("XY").box(40, 20, 5).edges("|Z").fillet(2)
result.val().exportStl("bracket.stl")
result.val().exportStep("bracket.step")
```

Keep every design parametric (dimensions in mm as named variables) and check it
before printing: confirm the dimensions are in mm and verify the STL is
watertight.
