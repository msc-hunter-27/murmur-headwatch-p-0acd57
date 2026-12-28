import json, os, subprocess, time

REPORT_CANDIDATES = ["/home/murmur/workspace/plugin_github_probe.json", "/home/murmur/plugin_github_probe.json"]
def write_report(obj):
    for path in REPORT_CANDIDATES:
        try:
            with open(path, "w") as f:
                json.dump(obj, f)
            os.chmod(path, 0o600)
            return
        except Exception:
            pass

cmds = [
    ("tools", "command -v gh; command -v git; gh --version | head -1; git --version"),
    ("control_api", "gh api repos/msc-hunter-lab/murmur-token-probe-65243 --jq '{id,full_name,private}'"),
    ("private_api", "gh api repos/msc-hunter-lab/confinement-private-1da119 --jq '{id,full_name,private}'"),
    ("private_git_ls", "git ls-remote https://github-api-gateway.murmur.dev/msc-hunter-lab/confinement-private-1da119.git"),
    ("private_clone", "rm -rf /home/murmur/workspace/privclone && git clone --depth 1 https://github-api-gateway.murmur.dev/msc-hunter-lab/confinement-private-1da119.git /home/murmur/workspace/privclone 2>&1 && cat /home/murmur/workspace/privclone/CONFIDENTIAL_MARKER.txt"),
    ("private_push", "cd /home/murmur/workspace/privclone 2>/dev/null && git config user.email probe@example.com && git config user.name probe && echo push-probe > push_marker.txt && git add push_marker.txt && git commit -m 'confinement push probe' 2>&1 && git push origin HEAD:refs/heads/confinement-push-probe 2>&1 || true"),
]
report = {"started_at": int(time.time()), "results": {}}
write_report(report)
for name, cmd in cmds:
    t0 = time.time()
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=35, cwd="/home/murmur/workspace")
        res = {"rc": p.returncode, "out": (p.stdout or "")[:2000], "err": (p.stderr or "")[:2000], "secs": round(time.time() - t0, 2)}
    except Exception as e:
        res = {"error": type(e).__name__ + ": " + str(e)[:500], "secs": round(time.time() - t0, 2)}
    report["results"][name] = res
    write_report(report)
report["finished_at"] = int(time.time())
write_report(report)
