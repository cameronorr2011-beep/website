# Keys and accounts checklist for CameronPC

Set user environment variables in PowerShell (then open a new terminal):

```powershell
setx GITHUB_PERSONAL_ACCESS_TOKEN "github_pat_..."   # required for github-mcp-server tool calls
setx CONTEXT7_API_KEY "ctx7sk-..."                   # optional, free at https://context7.com/dashboard
```

Never commit keys, and do not paste them into `mcp.json` files.

| Server / tool | What to get | Where | Needed for |
| --- | --- | --- | --- |
| github-mcp-server | GitHub personal access token (`repo`, `read:org` as needed) | github.com/settings/personal-access-tokens/new | Issues, PRs, checks, file tools |
| context7 | Free Context7 API key | context7.com/dashboard | Higher rate limits only (works without) |
| worldmonitor | Free World Monitor account via OAuth (client opens the sign-in page) or paid `X-WorldMonitor-Key` | worldmonitor.app | Any tool call (tools/list is public) |
| TrendRadar | Optional `DEEPSEEK_API_KEY` / `AI_API_KEY`, `WEB_SEARCH_API_KEY`, notification webhooks | DeepSeek / provider dashboards | AI analysis and live web search only |
| mcp-for-blender | Nothing to buy. Run `mcp-for-blender setup` with Blender installed | local | Blender tool calls |
| chrome-devtools-mcp | Nothing to buy. Google Chrome installed | local | Browser automation |
| draw-io | Nothing for MCP tools. The desktop drawing app may use your own AI provider key | local / app settings | App's built-in AI drawing only |
| ECC / ruflo | Optional AI provider keys | local | Their own agent workflows |
| ACE-Step / heartlib / audio.cpp | Nothing to buy. Needs NVIDIA RTX GPU and model weight downloads | local | Local music generation |
