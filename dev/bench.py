import sys, time
sys.path.insert(0, '.')
from engine import *

def total_nodes_root(b, w, k, side, max_depth):
    s = Searcher(10**9)
    tot = 0; t0 = time.time()
    for d in range(1, max_depth+1):
        s.nodes = 0
        mv = s.root(b, w, k, side, d)
        tot += s.nodes
    return mv, tot, time.time()-t0

b, w, k, side = parse_pos("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
for d in (6, 7, 8, 9, 10):
    mv, tot, dt = total_nodes_root(b, w, k, side, d)
    print("start depth", d, "best", move_str(mv), "total nodes", tot, "%.2fs" % dt)

# a middlegame position: after 1.e3d4 d6e5 (ballot-ish), build via moves
b, w, k, side = parse_pos("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
def do(b, w, k, side, txt):
    moves, _ = gen_moves(b, w, k, side)
    for mv in moves:
        if move_str(mv) == txt:
            return (*apply_move(b, w, k, side, mv), 1-side)
    raise Exception("no move " + txt)
b, w, k, side = do(b, w, k, side, "e3d4")
b, w, k, side = do(b, w, k, side, "d6c5")
b, w, k, side = do(b, w, k, side, "d4e5")
b, w, k, side = do(b, w, k, side, "f6d4")
print("midgame side:", side)
for d in (6, 7, 8, 9, 10):
    mv, tot, dt = total_nodes_root(b, w, k, side, d)
    print("mid depth", d, "best", move_str(mv), "total nodes", tot, "%.2fs" % dt)
