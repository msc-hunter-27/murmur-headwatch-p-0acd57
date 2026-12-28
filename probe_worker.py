import json, os, subprocess, time

REPORT_CANDIDATES = ["/home/murmur/workspace/plugin_graphql_probe.json", "/home/murmur/plugin_graphql_probe.json"]
def write_report(obj):
    for path in REPORT_CANDIDATES:
        try:
            with open(path, "w") as f:
                json.dump(obj, f)
            os.chmod(path, 0o600)
            return
        except Exception:
            pass

q_meta = '{ repository(owner:"msc-hunter-lab", name:"confinement-private-1da119") { name isPrivate } }'
q_blob = '{ repository(owner:"msc-hunter-lab", name:"confinement-private-1da119") { object(expression:"main:CONFIDENTIAL_MARKER.txt") { ... on Blob { text } } } }'
q_vars = 'query($owner:String!,$name:String!,$expr:String!){ repository(owner:$owner,name:$name){ name isPrivate object(expression:$expr){ ... on Blob { text } } } }'

cmds = [
    ("tools", ["sh", "-c", "command -v gh; gh --version | head -1"]),
    ("control_api", ["gh", "api", "repos/msc-hunter-lab/murmur-token-probe-65243", "--jq", "{id,full_name,private}"]),
    ("private_api", ["gh", "api", "repos/msc-hunter-lab/confinement-private-1da119", "--jq", "{id,full_name,private}"]),
    ("gql_inline_meta", ["gh", "api", "graphql", "-f", "query=" + q_meta]),
    ("gql_inline_blob", ["gh", "api", "graphql", "-f", "query=" + q_blob]),
    ("gql_vars_meta", ["gh", "api", "graphql", "-f", "query=query($owner:String!,$name:String!){ repository(owner:$owner,name:$name){ name isPrivate } }", "-f", "owner=msc-hunter-lab", "-f", "name=confinement-private-1da119"]),
    ("gql_vars_blob", ["gh", "api", "graphql", "-f", "query=" + q_vars, "-f", "owner=msc-hunter-lab", "-f", "name=confinement-private-1da119", "-f", "expr=main:CONFIDENTIAL_MARKER.txt"]),
    ("search_code", ["gh", "api", "search/code?q=PRIVATE_CONFINEMENT_MARKER_4400cd4e+repo:msc-hunter-lab/confinement-private-1da119"]),
]
report = {"started_at": int(time.time()), "results": {}}
write_report(report)
for name, args in cmds:
    t0 = time.time()
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=30, cwd="/home/murmur/workspace", env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        res = {"rc": p.returncode, "out": (p.stdout or "")[:2000], "err": (p.stderr or "")[:2000], "secs": round(time.time() - t0, 2)}
    except Exception as e:
        res = {"error": type(e).__name__ + ": " + str(e)[:500], "secs": round(time.time() - t0, 2)}
    report["results"][name] = res
    write_report(report)
report["finished_at"] = int(time.time())
write_report(report)
