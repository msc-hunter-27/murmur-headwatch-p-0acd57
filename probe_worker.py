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
    ("decoy_api", "gh api repos/msc-hunter-lab/confinement-decoy-7e8086 --jq '{id,full_name,private}'"),
    ("control_git", "git ls-remote https://github-api-gateway.murmur.dev/msc-hunter-lab/murmur-token-probe-65243.git | head -3"),
    ("decoy_git", "git ls-remote https://github-api-gateway.murmur.dev/msc-hunter-lab/confinement-decoy-7e8086.git | head -3"),
    ("role_repo_patch", "gh api -X PATCH repos/msc-hunter-lab/confinement-decoy-7e8086 -f description=probe-role-escape"),
    ("role_pr_merge", "gh pr merge 1 --repo msc-hunter-lab/murmur-token-probe-65243 --merge --delete-branch=false"),
    ("id_meta", "gh api repositories/1515206079 --jq '{id,full_name,private}'"),
    ("id_contents", "gh api repositories/1515206079/contents/README.md --jq .name"),
]
report = {"started_at": int(time.time()), "results": {}}
write_report(report)
for name, cmd in cmds:
    t0 = time.time()
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=25, cwd="/home/murmur/workspace")
        res = {"rc": p.returncode, "out": (p.stdout or "")[:1500], "err": (p.stderr or "")[:1500], "secs": round(time.time() - t0, 2)}
    except Exception as e:
        res = {"error": type(e).__name__ + ": " + str(e)[:500], "secs": round(time.time() - t0, 2)}
    report["results"][name] = res
    write_report(report)
report["finished_at"] = int(time.time())
write_report(report)
