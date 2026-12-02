import sys, time, random
sys.path.insert(0, '.')
from engine import *

def play_game(black_fn, white_fn, max_plies=400, verbose=False):
    b, w, k, side = parse_pos("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
    quiet = 0
    plies = 0
    while plies < max_plies:
        moves, caps = gen_moves(b, w, k, side)
        if not moves:
            return 1 - side  # side to move loses; 0=black wins,1=white wins
        mv = (black_fn if side == 0 else white_fn)(b, w, k, side, moves, caps)
        if caps: quiet = 0
        else: quiet += 1
        b, w, k = apply_move(b, w, k, side, mv)
        side = 1 - side
        plies += 1
        if quiet >= 40:
            return -1  # draw
    return -1

def engine_fn(budget, max_depth=30):
    s = Searcher(budget)
    def fn(b, w, k, side, moves, caps):
        if len(moves) == 1: return moves[0]
        return s.root(b, w, k, side, max_depth)
    return fn

def depth_fn(depth):
    # fixed-depth searcher (proxy for house depth levels), huge node budget
    return engine_fn(10**9, depth)

def random_fn(b, w, k, side, moves, caps):
    return random.choice(moves)

def greedy_fn(b, w, k, side, moves, caps):
    best, bestsc = None, -10**9
    for mv in moves:
        sc = 0
        c = mv[2]
        while c:
            sq = lsb(c); c &= c-1
            sc += 130 if (k >> sq) & 1 else 100
        if mv[3][-1] in (28,29,30,31) and side == 0: sc += 30
        if mv[3][-1] in (0,1,2,3) and side == 1: sc += 30
        if sc > bestsc: bestsc, best = sc, mv
    return best

if __name__ == '__main__':
    import sys
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 12000
    opp = sys.argv[2] if len(sys.argv) > 2 else 'depth4'
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    if opp == 'random': ofn = random_fn
    elif opp == 'greedy': ofn = greedy_fn
    elif opp.startswith('depth'): ofn = depth_fn(int(opp[5:]))
    else: raise Exception(opp)
    efn = engine_fn(budget)
    res = {0: 0, 1: 0, -1: 0}
    t0 = time.time(); mt = 0.0
    for i in range(n):
        # alternate colours: engine black on even games
        if i % 2 == 0:
            r = play_game(efn, ofn)
            res[{0: 0, 1: 1, -1: -1}[r]] += 1
        else:
            r = play_game(ofn, efn)
            res[{0: 1, 1: 0, -1: -1}[r]] += 1
    dt = time.time() - t0
    print(f"budget={budget} vs {opp}: engine W/D/L = {res[0]}/{res[-1]}/{res[1]} in {n} games, {dt:.1f}s total ({dt/n:.2f}s/game)")
