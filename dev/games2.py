import sys, time, random
sys.path.insert(0, '.')
from engine import *
from games import play_game, engine_fn, depth_fn, random_fn, greedy_fn

class Timed:
    def __init__(self, fn):
        self.fn = fn; self.t = 0.0; self.moves = 0
    def __call__(self, b, w, k, side, moves, caps):
        t0 = time.time()
        r = self.fn(b, w, k, side, moves, caps)
        self.t += time.time() - t0; self.moves += 1
        return r

if __name__ == '__main__':
    budget = int(sys.argv[1]); opp = sys.argv[2]; n = int(sys.argv[3])
    ofn = depth_fn(int(opp[5:])) if opp.startswith('depth') else (random_fn if opp=='random' else greedy_fn)
    efn = Timed(engine_fn(budget))
    res = {0:0, 1:0, -1:0}
    for i in range(n):
        if i % 2 == 0:
            r = play_game(efn, ofn); res[{0:0,1:1,-1:-1}[r]] += 1
        else:
            r = play_game(ofn, efn); res[{0:1,1:0,-1:-1}[r]] += 1
    print(f"budget={budget} vs {opp}: engine W/D/L = {res[0]}/{res[-1]}/{res[1]} in {n} games; engine think {efn.t:.1f}s total, {efn.t/n:.2f}s/game, {1000*efn.t/max(efn.moves,1):.0f}ms/move")
