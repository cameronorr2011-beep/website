# Voidbuilds MCP + skills install kit for Windows (CameronPC)
# Usage:  Set-ExecutionPolicy -Scope Process Bypass ; .\install.ps1
param(
  [switch]$SkipSkills,
  [switch]$NoConfigs,
  [string]$ToolRoot = (Join-Path $env:USERPROFILE "voidbuilds-tools")
)
$ErrorActionPreference = "Continue"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$script:Failures = @()
$script:Ok = @()

function Step($msg) { Write-Host "`n== $msg" -ForegroundColor Cyan }
function Good($msg) { Write-Host "  OK   $msg" -ForegroundColor Green; $script:Ok += $msg }
function Bad($msg)  { Write-Host "  FAIL $msg" -ForegroundColor Yellow; $script:Failures += $msg }

function Add-UserPath([string]$dir) {
  if (-not (Test-Path $dir)) { return }
  $cur = [Environment]::GetEnvironmentVariable("Path", "User")
  if (-not ($cur -and ($cur.Split(";") -contains $dir))) {
    [Environment]::SetEnvironmentVariable("Path", ("$cur;$dir").TrimStart(";"), "User")
    Write-Host "  Added to user PATH: $dir"
  }
  if (-not ($env:Path.Split(";") -contains $dir)) { $env:Path = "$env:Path;$dir" }
}

New-Item -ItemType Directory -Force $ToolRoot | Out-Null

# --- 0. Prerequisites -------------------------------------------------------
Step "Checking prerequisites"
$need = @()
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { $need += "Node.js 24 LTS (winget install OpenJS.NodeJS.LTS)" }
if (-not (Get-Command npm -ErrorAction SilentlyContinue))  { $need += "npm (comes with Node.js)" }
if (-not (Get-Command git -ErrorAction SilentlyContinue))  { $need += "Git (winget install Git.Git)" }
if ($need.Count) {
  Write-Host "Missing tools:" -ForegroundColor Red
  $need | ForEach-Object { Write-Host "  - $_" }
  Write-Host "Install them, open a new terminal, then run this script again."
  exit 1
}
Good "node $(node -v), npm $(npm -v), git present"

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
  Write-Host "  Installing uv ..."
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
}
Add-UserPath (Join-Path $env:USERPROFILE ".local\bin")
if (Get-Command uv -ErrorAction SilentlyContinue) { Good "uv $(uv --version)" } else { Bad "uv is not on PATH yet. Install it, reopen the terminal, and rerun." }

# --- 1. Node MCP servers ----------------------------------------------------
Step "Installing Node MCP servers (global npm packages)"
$npmPkgs = @(
  "@upstash/context7-mcp@4.9.20",
  "context-mode@2.2.25",
  "chrome-devtools-mcp@1.17.0",
  "@next-ai-drawio/mcp-server@0.4.17",
  "sculta-3d@0.5.1",
  "codebase-memory-mcp@0.13.0"
)
& npm install -g --no-audit --no-fund @npmPkgs
if ($LASTEXITCODE -eq 0) { Good "npm packages installed" } else { Bad "npm install -g failed (exit $LASTEXITCODE)" }

# --- 2. Python MCP servers --------------------------------------------------
Step "Installing Python MCP servers with uv"
if (Get-Command uv -ErrorAction SilentlyContinue) {
  & uv tool install biomcp-cli;          if ($LASTEXITCODE -eq 0) { Good "biomcp-cli installed (command: biomcp serve)" } else { Bad "biomcp-cli install failed" }
  & uv tool install mcp-for-blender;     if ($LASTEXITCODE -eq 0) { Good "mcp-for-blender installed" } else { Bad "mcp-for-blender install failed" }
  Add-UserPath (Join-Path $env:USERPROFILE ".local\bin")
} else { Bad "uv missing; skipped biomcp and mcp-for-blender" }

# --- 3. GitHub MCP server (native Windows binary) ---------------------------
Step "Installing github-mcp-server v2.4.2 (Windows x86_64)"
$ghDir = Join-Path $ToolRoot "github-mcp-server"
try {
  New-Item -ItemType Directory -Force $ghDir | Out-Null
  $zip = Join-Path $ghDir "github-mcp-server.zip"
  Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/github/github-mcp-server/releases/download/v2.4.2/github-mcp-server_Windows_x86_64.zip" -OutFile $zip
  Expand-Archive -Path $zip -DestinationPath $ghDir -Force
  Remove-Item $zip -Force
  Add-UserPath $ghDir
  Good "github-mcp-server.exe in $ghDir"
} catch { Bad "github-mcp-server download failed: $($_.Exception.Message)" }

# --- 4. TrendRadar ----------------------------------------------------------
Step "Installing TrendRadar (news MCP)"
$trDir = Join-Path $ToolRoot "TrendRadar"
if (-not (Test-Path (Join-Path $trDir ".git"))) {
  & git clone --depth 1 https://github.com/sansan0/TrendRadar.git $trDir
}
if (Get-Command uv -ErrorAction SilentlyContinue -and (Test-Path $trDir)) {
  Push-Location $trDir
  & uv sync --locked
  $trExit = $LASTEXITCODE
  Pop-Location
  if ($trExit -eq 0) { Good "TrendRadar synced at $trDir" } else { Bad "TrendRadar uv sync failed (exit $trExit)" }
} else { Bad "TrendRadar skipped (uv or clone missing)" }

# --- 5. Skill packs ---------------------------------------------------------
if (-not $SkipSkills) {
  Step "Installing skill packs with the skills CLI (user scope)"
  $skillRepos = @(
    "OpenMontageInc/OpenMontage", "Vincentwei1021/video-shotcraft", "JuneYaooo/rea-video",
    "doorlessai/explainer-video", "arjun988/blender-skills", "EL4CTEO/blender-skills",
    "agmmnn/awesome-blender", "coreyhaines31/marketingskills", "AgriciDaniel/claude-seo",
    "AgriciDaniel/claude-blog", "nowork-studio/notfair-plugin", "everyinfra/seo-skills",
    "feichanggege/ecommerce-visual-copywriting-skill", "nexscope-ai/eCommerce-Skills",
    "xjli360/sealeap-ecommerce-skills", "bitjaru/styleseed", "JCodesMore/ai-website-cloner-template",
    "BioTender-max/awesome-bio-agent-skills", "mvanhorn/last30days-skill",
    "WenyuChiou/ai-research-skills", "O0000-code/paper-search-pro",
    "sickn33/agentic-awesome-skills", "ComposioHQ/awesome-claude-skills",
    "petrkindlmann/qa-skills", "proffesor-for-testing/agentic-qe", "naodeng/awesome-qa-skills",
    "vercel-labs/agent-browser", "jackwener/OpenCLI", "citrolabs/ego-lite"
  )
  foreach ($repo in $skillRepos) {
    & npx -y skills add $repo -g -y 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { Good "skill repo $repo" } else { Bad "skill repo $repo (run manually: npx -y skills add $repo -g -y)" }
  }
  # Small helper tools from section 13
  Step "Installing helper tools"
  & pip install agnix 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) { Good "agnix (pip)" } else { Write-Host "  NOTE agnix: pip install agnix failed; try cargo install agnix-cli" -ForegroundColor Yellow }
  & npm install -g --no-audit --no-fund @markdown-ai/cli 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) { Good "mda (@markdown-ai/cli)" } else { Bad "mda npm install failed" }
  & npm install -g --no-audit --no-fund agent-browser 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) { Good "agent-browser (run: agent-browser install)" } else { Bad "agent-browser npm install failed" }
} else { Write-Host "`nSkipping skills (-SkipSkills)." }

# --- 6. Config files --------------------------------------------------------
if (-not $NoConfigs) {
  Step "Writing client configs"
  $user = Split-Path -Leaf $env:USERPROFILE
  $cfgOut = Join-Path $ToolRoot "configs"
  New-Item -ItemType Directory -Force $cfgOut | Out-Null
  foreach ($f in Get-ChildItem (Join-Path $Here "configs")) {
    $text = Get-Content $f.FullName -Raw
    $text = $text.Replace("YOURNAME", $user)
    Set-Content -Path (Join-Path $cfgOut $f.Name) -Value $text -Encoding UTF8
  }
  Good "configs generated in $cfgOut"

  function Merge-McpJson([string]$target, [string]$template) {
    $src = Get-Content $template -Raw | ConvertFrom-Json
    if (Test-Path $target) {
      Copy-Item $target "$target.bak-$(Get-Date -Format yyyyMMdd-HHmmss)" -Force
      $dst = Get-Content $target -Raw | ConvertFrom-Json
    } else {
      New-Item -ItemType Directory -Force (Split-Path $target) | Out-Null
      $dst = New-Object psobject
    }
    if (-not $dst.PSObject.Properties.Name.Contains("mcpServers")) {
      $dst | Add-Member -NotePropertyName mcpServers -NotePropertyValue (New-Object psobject) -Force
    }
    foreach ($p in $src.mcpServers.PSObject.Properties) {
      $dst.mcpServers | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value -Force
    }
    ($dst | ConvertTo-Json -Depth 12) | Set-Content -Path $target -Encoding UTF8
    Good "merged MCP servers into $target"
  }

  # Freebuff: ~/.agents/mcp.json
  try { Merge-McpJson (Join-Path $env:USERPROFILE ".agents\mcp.json") (Join-Path $cfgOut "freebuff.mcp.json") }
  catch { Bad "Freebuff config merge failed: $($_.Exception.Message)" }

  # Antigravity: ~/.gemini/config/mcp_config.json
  try { Merge-McpJson (Join-Path $env:USERPROFILE ".gemini\config\mcp_config.json") (Join-Path $cfgOut "antigravity.mcp_config.json") }
  catch { Bad "Antigravity config merge failed: $($_.Exception.Message)" }

  # Claude Code: use CLI when present
  if (Get-Command claude -ErrorAction SilentlyContinue) {
    $cm = Get-Content (Join-Path $cfgOut "claude-code.mcp.json") -Raw | ConvertFrom-Json
    foreach ($p in $cm.mcpServers.PSObject.Properties) {
      $json = $p.Value | ConvertTo-Json -Depth 8 -Compress
      & claude mcp remove $p.Name -s user 2>&1 | Out-Null
      & claude mcp add-json $p.Name $json -s user 2>&1 | Out-Null
      if ($LASTEXITCODE -eq 0) { Good "Claude Code MCP: $($p.Name)" } else { Bad "Claude Code MCP $($p.Name) failed (add from $cfgOut\claude-code.mcp.json)" }
    }
  } else {
    Write-Host "  NOTE Claude Code CLI not found. Copy $cfgOut\claude-code.mcp.json to .mcp.json in a project, or add entries under mcpServers in %USERPROFILE%\.claude.json."
  }

  # Codex: append tables if not already present
  $codexDir = Join-Path $env:USERPROFILE ".codex"
  if (Get-Command codex -ErrorAction SilentlyContinue -or (Test-Path $codexDir)) {
    try {
      New-Item -ItemType Directory -Force $codexDir | Out-Null
      $cfg = Join-Path $codexDir "config.toml"
      $existing = if (Test-Path $cfg) { Get-Content $cfg -Raw } else { "" }
      $toml = Get-Content (Join-Path $cfgOut "codex.config.toml") -Raw
      $toAdd = @()
      foreach ($line in ($toml -split "`r?`n")) {
        if ($line -match '^\[mcp_servers\.([^\]]+)\]') {
          $name = $Matches[1]
          if ($existing -notmatch [regex]::Escape("[mcp_servers.$name]")) { $toAdd += $name }
        }
      }
      if ($toAdd.Count -gt 0) {
        Copy-Item $cfg "$cfg.bak-$(Get-Date -Format yyyyMMdd-HHmmss)" -Force -ErrorAction SilentlyContinue
        $blocks = @()
        foreach ($n in $toAdd) {
          $m = [regex]::Match($toml, "(?ms)^\[mcp_servers\.$([regex]::Escape($n))\].*?(?=^\[|\z)")
          if ($m.Success) { $blocks += $m.Value.TrimEnd() }
        }
        Add-Content -Path $cfg -Value ("`n# --- voidbuilds MCP kit ---`n" + ($blocks -join "`n`n")) -Encoding UTF8
        Good "added to Codex config: $($toAdd -join ', ')"
      } else { Good "Codex config already has these entries" }
    } catch { Bad "Codex config update failed: $($_.Exception.Message)" }
  } else {
    Write-Host "  NOTE Codex not found. Append $cfgOut\codex.config.toml to %USERPROFILE%\.codex\config.toml when installed."
  }
} else { Write-Host "`nSkipping configs (-NoConfigs)." }

# --- Summary ----------------------------------------------------------------
Write-Host "`n================ SUMMARY ================" -ForegroundColor Cyan
Write-Host "OK:   $($script:Ok.Count)"
Write-Host "FAIL: $($script:Failures.Count)"
if ($script:Failures.Count) { $script:Failures | ForEach-Object { Write-Host "  - $_" -ForegroundColor Yellow } }
Write-Host "`nNext:"
Write-Host "  1. mcp-for-blender setup   (adds the Blender addon and MCP entry)"
Write-Host "  2. Set GITHUB_PERSONAL_ACCESS_TOKEN (PAT) and optionally CONTEXT7_API_KEY"
Write-Host "  3. Sign in to worldmonitor when your client asks (free account, OAuth)"
Write-Host "  4. Restart each client, then run .\verify.ps1"
Write-Host "Tool folder: $ToolRoot"
