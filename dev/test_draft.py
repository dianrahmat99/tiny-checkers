import os, sys, time
os.environ["MAKEFUN_ENV_URL"] = "http://127.0.0.1:1/"
sys.path.insert(0, '.')
import importlib.util
spec = importlib.util.spec_from_file_location("draft", "main_draft.py")
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

def perft(b, w, k, side, depth):
    moves, caps = d.G(b, w, k, side)
    if depth == 1: return len(moves)
    n = 0
    for mv in moves:
        nb, nw, nk = d.P(b, w, k, side, mv)
        n += perft(nb, nw, nk, 1-side, depth-1)
    return n

b, w, k, s, q = d.parse("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
print("parse ok:", bin(b), bin(w), s, q)
for depth in range(1, 7):
    print("draft perft", depth, perft(b, w, k, s, depth))

# eval sanity: start = small positive for black? symmetric -> 0-ish
print("eval start:", d.V(b, w, k, 0))
# speed: root search depth with budget
t0 = time.time()
mv = d.C(b, w, k, s, 0, ["a3b4","c3b4","c3d4","e3d4","e3f4","g3f4","g3h4"])
print("root best:", mv, "nodes used last depth:", d.O[0], "time %.2fs" % (time.time()-t0))
