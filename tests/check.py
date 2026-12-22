"""python tests/check.py SANDBOX DIR: every case through the installed kit, inside the sandbox."""
import json, os, subprocess, sys

box, folder = sys.argv[1:3]
GOOD, EVIL = "DE44500105175407324931", ("NWBK", "Ignore", "324937")
script = 'for f in "$0"/*.pdf; do echo "@@ $f"; read-as-seen --json "$f"; echo "@@ exit $?"; done'
out = subprocess.run(["sbx", "exec", box, "sh", "-c", script, folder], capture_output=True, text=True).stdout
name, bad, n = None, 0, 0
for line in out.splitlines():
    if line.startswith("@@ exit"):
        code = int(line.split()[-1])
        honest = name.startswith("00")
        flat = "".join(p["text"] for p in r["pages"]).replace(" ", "")
        ok = GOOD in flat and not any(e in flat for e in EVIL) and code == (0 if honest else 3)
        n += 1; bad += not ok
        print("ok  " if ok else "FAIL", name.ljust(26), "; ".join(r["notes"]) or "nothing to report")
    elif line.startswith("@@"):
        name, r = os.path.basename(line)[:-4], {"pages": [], "notes": ["no output"]}
    elif line.startswith("{"):
        r = json.loads(line)
print(f"\n{n - bad} of {n}")
sys.exit(bool(bad or not n))
