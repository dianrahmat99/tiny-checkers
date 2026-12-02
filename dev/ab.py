import os, sys, time, importlib.util
os.environ["MAKEFUN_ENV_URL"] = "http://127.0.0.1:1/"
sys.path.insert(0, '.')

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

from engine import gen_moves, apply_move, parse_pos, move_str

class Wrap:
    def __init__(self, mod):
        self.m = mod; self.t = 0.0; self.moves = 0
    def __call__(self, b, w, k, side, moves, caps):
        lg = [move_str(mv) for mv in moves]
        t0 = time.time()
        txt = self.m.C(b, w, k, side, 0, lg)
        self.t += time.time() - t0; self.moves += 1
        for mv in moves:
            if move_str(mv) == txt:
                return mv
        raise Exception("illegal " + txt)

def play_game(bfn, wfn, max_plies=400):
    b, w, k, side = parse_pos("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
    quiet = 0; plies = 0
    while plies < max_plies:
        moves, caps = gen_moves(b, w, k, side)
        if not moves:
            return 1 - side
        mv = (bfn if side == 0 else wfn)(b, w, k, side, moves, caps)
        quiet = 0 if caps else quiet + 1
        b, w, k = apply_move(b, w, k, side, mv)
        side = 1 - side; plies += 1
        if quiet >= 40:
            return -1
    return -1

if __name__ == '__main__':
    pa, pb, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    A = Wrap(load("va", pa)); B = Wrap(load("vb", pb))
    res = {0:0, 1:0, -1:0}
    for i in range(n):
        if i % 2 == 0:
            r = play_game(A, B); res[{0:0,1:1,-1:-1}[r]] += 1
        else:
            r = play_game(B, A); res[{0:1,1:0,-1:-1}[r]] += 1
    print(f"A({pa}) vs B({pb}): A W/D/L = {res[0]}/{res[-1]}/{res[1]} in {n}; A {A.t:.1f}s ({1000*A.t/max(A.moves,1):.0f}ms/mv), B {B.t:.1f}s ({1000*B.t/max(B.moves,1):.0f}ms/mv)")
