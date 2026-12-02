import os, sys, time, importlib.util
os.environ["MAKEFUN_ENV_URL"] = "http://127.0.0.1:1/"
sys.path.insert(0, '.')

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

for path in ("../main.py", "main_draft.py"):
    m = load("v"+str(abs(hash(path))%999), path)
    b, w, k, s, q = m.parse("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
    lg = ["a3b4","c3b4","c3d4","e3d4","e3f4","g3f4","g3h4"]
    t0 = time.time()
    tot = 0
    for _ in range(3):
        m.T.clear(); m.D.clear(); m.Y.clear()
        mv = m.C(b, w, k, s, 0, lg)
    dt = time.time() - t0
    print(f"{path}: 3x root from start = {dt:.2f}s ({dt/3:.2f}s each), best {mv}")
