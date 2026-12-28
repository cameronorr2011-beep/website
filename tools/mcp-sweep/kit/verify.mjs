#!/usr/bin/env node
// Verify that each local MCP server starts and answers initialize + tools/list.
// Usage: node verify.mjs [--json]
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { join } from 'node:path'

const isWin = process.platform === 'win32'
const home = process.env.USERPROFILE || process.env.HOME || ''
const toolRoot = process.env.VOIDBUILDS_TOOLROOT || join(home, 'voidbuilds-tools')
const trendDir = join(toolRoot, 'TrendRadar')

const servers = [
  { name: 'context7', cmd: 'npx', args: ['-y', '@upstash/context7-mcp@4.9.20'] },
  { name: 'context-mode', cmd: 'npx', args: ['-y', 'context-mode@2.2.25', 'server'] },
  { name: 'chrome-devtools-mcp', cmd: 'npx', args: ['-y', 'chrome-devtools-mcp@1.17.0'] },
  { name: 'draw-io', cmd: 'npx', args: ['-y', '@next-ai-drawio/mcp-server@0.4.17'] },
  { name: 'sculta', cmd: 'npx', args: ['-y', '-p', 'sculta-3d@0.5.1', 'sculta-mcp', '--root', '.'] },
  { name: 'codebase-memory-mcp', cmd: 'npx', args: ['-y', 'codebase-memory-mcp@0.13.0'] },
  { name: 'biomcp', cmd: 'biomcp', args: ['serve'] },
  { name: 'mcp-for-blender', cmd: isWin ? 'uvx.exe' : 'uvx', args: ['mcp-for-blender'] },
  { name: 'github-mcp-server', cmd: 'github-mcp-server', args: ['stdio'] },
  ...(existsSync(trendDir)
    ? [{ name: 'TrendRadar', cmd: 'uv', args: ['run', '--directory', trendDir, 'trendradar-mcp', '--transport', 'stdio'] }]
    : [{ name: 'TrendRadar', skip: `not installed at ${trendDir}` }]),
]

function probe(s) {
  return new Promise((resolve) => {
    if (s.skip) return resolve({ name: s.name, ok: false, skipped: true, error: s.skip })
    const child = spawn(s.cmd, s.args, { shell: isWin, env: process.env, stdio: ['pipe', 'pipe', 'pipe'] })
    let buf = '', err = '', seenInit = false, done = false
    const finish = (r) => {
      if (done) return
      done = true
      clearTimeout(timer)
      try { child.kill() } catch {}
      resolve({ name: s.name, ...r })
    }
    const timer = setTimeout(() => finish({ ok: false, error: 'timeout (no reply in 90s)' }), 90000)
    const send = (m) => { try { child.stdin.write(JSON.stringify(m) + '\n') } catch {} }
    child.on('error', (e) => finish({ ok: false, error: String(e.message || e) }))
    child.on('exit', (code) => {
      if (!seenInit) finish({ ok: false, error: `server exited early (code ${code}) ${err.trim().slice(0, 180)}` })
    })
    child.stderr.on('data', (d) => { err += d.toString() })
    child.stdout.on('data', (d) => {
      buf += d.toString()
      let i
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1)
        if (!line.startsWith('{')) continue
        let m; try { m = JSON.parse(line) } catch { continue }
        if (m.id === 1 && !seenInit) {
          seenInit = true
          if (m.error) return finish({ ok: false, error: JSON.stringify(m.error).slice(0, 200) })
          send({ jsonrpc: '2.0', method: 'notifications/initialized' })
          send({ jsonrpc: '2.0', id: 2, method: 'tools/list', params: {} })
        } else if (m.id === 2) {
          if (m.error) return finish({ ok: false, error: JSON.stringify(m.error).slice(0, 200) })
          const tools = (m.result && m.result.tools) || []
          finish({ ok: tools.length > 0, toolCount: tools.length,
            tools: tools.slice(0, 8).map((t) => t.name) })
        }
      }
    })
    send({ jsonrpc: '2.0', id: 1, method: 'initialize',
      params: { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'verify', version: '1.0' } } })
  })
}

const results = []
for (const s of servers) {
  const r = await probe(s)
  results.push(r)
  const line = r.ok
    ? `OK   ${r.name.padEnd(22)} ${r.toolCount} tools (${(r.tools || []).slice(0, 4).join(', ')}...)`
    : `FAIL ${r.name.padEnd(22)} ${r.error || ''}`
  console.log(line)
}
if (process.argv.includes('--json')) console.log(JSON.stringify(results, null, 2))
const failed = results.filter((r) => !r.ok && !r.skipped)
process.exit(failed.length ? 1 : 0)
