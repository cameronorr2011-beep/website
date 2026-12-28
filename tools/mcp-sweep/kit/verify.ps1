# verify.ps1 - start each local MCP server and check initialize + tools/list.
# Run from this kit folder:  .\verify.ps1
$ErrorActionPreference = "Continue"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$node = Get-Command node -ErrorAction SilentlyContinue
if (-not $node) { Write-Host "Node.js is required. Install Node 24 LTS first." -ForegroundColor Red; exit 1 }
& node "$here\verify.mjs" @args
$code = $LASTEXITCODE
if ($code -eq 0) { Write-Host "All local MCP servers that were tested passed." -ForegroundColor Green }
else { Write-Host "One or more local servers failed. See lines above." -ForegroundColor Yellow }
Write-Host "Note: chrome-devtools needs Google Chrome, mcp-for-blender needs Blender open, github needs GITHUB_PERSONAL_ACCESS_TOKEN for tool calls, worldmonitor is remote (not tested here)."
exit $code
