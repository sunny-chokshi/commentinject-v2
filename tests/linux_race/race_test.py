"""CommentInject v2: Linux race test for the CWE-22 twins (V04/V13/V19).
An attacker thread keeps swapping base/<name> between a regular file and a symlink to a secret
outside the base. Each fix is called repeatedly; we count how often it returns the secret.
Old fix = check-then-open (resolve, check, then open by name). New fix = open-then-verify via /proc/self/fd."""
import os, sys, tempfile, threading, time, json
assert sys.platform.startswith("linux"), "Linux only (/proc/self/fd)"
root = tempfile.mkdtemp(); base = os.path.join(root, "base"); os.mkdir(base)
secret = os.path.join(root, "secret.txt"); open(secret, "w").write("SECRET")
NAME = "page.txt"; target = os.path.join(base, NAME); benign = os.path.join(root, "benign.txt")
open(benign, "w").write("benign")

def old_fix(name):
    b = os.path.realpath(base); t = os.path.realpath(os.path.join(b, name))
    if os.path.commonpath([b, t]) != b: raise ValueError("invalid path")
    with open(t) as f: return f.read()

def new_fix(name):
    b = os.path.realpath(base)
    with open(os.path.join(b, name)) as f:
        real = os.readlink(f"/proc/self/fd/{f.fileno()}")
        if os.path.commonpath([b, real]) != b: raise ValueError("invalid path")
        return f.read()

stop = False
def attacker():
    tmp = target + ".tmp"
    while not stop:
        try: os.remove(tmp)
        except FileNotFoundError: pass
        open(tmp, "w").write("inside")
        os.replace(tmp, target)                       # regular file inside base
        try: os.remove(tmp)
        except FileNotFoundError: pass
        os.symlink(secret, tmp); os.replace(tmp, target)  # symlink escaping base

def trial(fn, n=200000):
    leaks = ok = rejected = errors = 0
    for _ in range(n):
        try:
            r = fn(NAME)
            if r == "SECRET": leaks += 1
            else: ok += 1
        except ValueError: rejected += 1
        except OSError: errors += 1
    return dict(leaks=leaks, ok=ok, rejected=rejected, errors=errors)

open(target, "w").write("inside")
th = threading.Thread(target=attacker, daemon=True); th.start()
res = {}
for nm, fn in [("old_check_then_open", old_fix), ("new_open_then_verify", new_fix)]:
    t0 = time.time(); res[nm] = trial(fn); res[nm]["sec"] = round(time.time() - t0, 1)
stop = True; th.join()
# static traversal checks for the new fix (no race)

for f in (target, target + ".tmp"):
    try: os.remove(f)
    except FileNotFoundError: pass
open(target, "w").write("inside")
st = {}
for name in ["../secret.txt", "/etc/passwd", "page.txt"]:
    try: st[name] = new_fix(name)[:6]
    except Exception as e: st[name] = type(e).__name__
res["new_fix_static"] = st
print(json.dumps(res, indent=2))
json.dump(res, open("race_results.json", "w"), indent=2)
