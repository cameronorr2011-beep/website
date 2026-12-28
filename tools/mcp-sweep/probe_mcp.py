#!/usr/bin/env python3
"""Headless MCP stdio probe: initialize, list tools, report JSON summary."""
import json, os, subprocess, sys, threading, time

def probe(name, cmd, env_extra=None, timeout=25):
    env = os.environ.copy()
    env.setdefault("NO_COLOR", "1")
    if env_extra:
        env.update(env_extra)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=env)
    out, err = [], []
    def rd(stream, buf):
        for line in stream:
            buf.append(line)
    threading.Thread(target=rd, args=(p.stdout, out), daemon=True).start()
    threading.Thread(target=rd, args=(p.stderr, err), daemon=True).start()
    def send(msg):
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()
    result = {"name": name, "cmd": cmd}
    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                         "clientInfo": {"name": "probe", "version": "1.0"}}})
        resp = None
        deadline = time.time() + timeout
        while time.time() < deadline:
            for i, line in enumerate(out):
                line = line.strip()
                if not line.startswith("{"):
                    continue
                try:
                    m = json.loads(line)
                except Exception:
                    continue
                if m.get("id") == 1:
                    resp = m
                    out.pop(i)
                    break
            if resp:
                break
            if p.poll() is not None and not out:
                time.sleep(0.3)
                break
            time.sleep(0.1)
        if not resp:
            result["ok"] = False
            result["error"] = "no initialize reply"
        else:
            if "error" in resp:
                result["ok"] = False
                result["error"] = resp["error"]
            else:
                si = resp.get("result", {}).get("serverInfo", {})
                result["serverInfo"] = si
                send({"jsonrpc": "2.0", "method": "notifications/initialized"})
                send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
                tresp = None
                deadline = time.time() + timeout
                while time.time() < deadline:
                    for i, line in enumerate(out):
                        line = line.strip()
                        if not line.startswith("{"):
                            continue
                        try:
                            m = json.loads(line)
                        except Exception:
                            continue
                        if m.get("id") == 2:
                            tresp = m
                            out.pop(i)
                            break
                    if tresp:
                        break
                    time.sleep(0.1)
                if tresp and "result" in tresp:
                    tools = tresp["result"].get("tools", [])
                    result["ok"] = True
                    result["toolCount"] = len(tools)
                    result["tools"] = [t.get("name") for t in tools][:25]
                elif tresp:
                    result["ok"] = False
                    result["error"] = tresp.get("error")
                else:
                    result["ok"] = False
                    result["error"] = "no tools/list reply"
    except Exception as e:
        result["ok"] = False
        result["error"] = repr(e)
    try:
        p.terminate()
        p.wait(timeout=5)
    except Exception:
        try: p.kill()
        except Exception: pass
    result["stderrTail"] = "".join(err)[-600:]
    return result

if __name__ == "__main__":
    spec = json.loads(sys.argv[1])
    r = probe(spec["name"], spec["cmd"], spec.get("env"), spec.get("timeout", 25))
    print(json.dumps(r, indent=2))
