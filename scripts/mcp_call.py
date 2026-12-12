#!/usr/bin/env python3
"""Call a tool on one mcpfabric bridge over HTTP, independent of ~/.mcpfabric/bridge.json.

Usage:
  python3 scripts/mcp_call.py <tool> ['{"json": "args"}']
The bridge (url and token) comes from $MCPFABRIC_URL / $MCPFABRIC_TOKEN, or from
$MCPFABRIC_INSTANCE_FILE (a file in ~/.mcpfabric/bridges/).
"""
import json
import os
import sys
import urllib.request

URL = os.environ.get("MCPFABRIC_URL", "http://127.0.0.1:25641")
TOKEN = os.environ.get("MCPFABRIC_TOKEN", "")
if not TOKEN:
    path = os.path.expanduser(os.environ.get("MCPFABRIC_INSTANCE_FILE", ""))
    if path:
        info = json.load(open(path))
        URL, TOKEN = info["url"], info["token"]

session = None


def post(payload):
    global session
    data = json.dumps(payload).encode()
    req = urllib.request.Request(URL + "/rpc", data=data, method="POST")
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if session:
        req.add_header("Mcp-Session-Id", session)
    with urllib.request.urlopen(req, timeout=60) as resp:
        sid = resp.headers.get("Mcp-Session-Id")
        if sid:
            session = sid
        body = resp.read().decode()
    if body.startswith("event:"):
        body = "".join(
            line[len("data:") :].strip()
            for line in body.splitlines()
            if line.startswith("data:")
        )
    return json.loads(body)


method = sys.argv[1]
args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
result = post({"method": method, "params": args})
print(json.dumps(result.get("result", result))[:5000000])
