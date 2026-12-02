import os, sys, time, importlib.util
os.environ["MAKEFUN_ENV_URL"] = "http://127.0.0.1:1/"
sys.path.insert(0, '.')
spec = importlib.util.spec_from_file_location("draft", "main_draft.py")
DR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(DR)
from engine import *
from games import play_game, depth_fn

class DraftTimed:
    def __init__(self):
        self.t = 0.0; self.moves = 0
    def __call__(self, b, w, k, side, moves, caps):
        # convert dev-engine move format to draft: dev moves are (f,t,caps,path)
        # draft C needs position string + legal list; build them
        pos_chars = ['.']*32
        for i in range(32):
            if (b >> i) & 1: pos_chars[i] = 'B' if (k >> i) & 1 else 'b'
            elif (w >> i) & 1: pos_chars[i] = 'W' if (k >> i) & 1 else 'w'
        # quiet count unknown in this harness; use 0 (draw rule not exercised here except via play_game)
        lg = [''.join(DR.N[x] for x in mv[3]) for mv in moves]
        t0 = time.time()
        txt = DR.C(b, w, k, side, 0, lg)
        self.t += time.time() - t0; self.moves += 1
        for mv in moves:
            if ''.join(DR.N[x] for x in mv[3]) == txt:
                return mv
        raise Exception("draft chose illegal " + txt)

if __name__ == '__main__':
    opp = sys.argv[1] if len(sys.argv) > 1 else 'depth6'
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    ofn = depth_fn(int(opp[5:]))
    efn = DraftTimed()
    res = {0:0, 1:0, -1:0}
    for i in range(n):
        if i % 2 == 0:
            r = play_game(efn, ofn); res[{0:0,1:1,-1:-1}[r]] += 1
        else:
            r = play_game(ofn, efn); res[{0:1,1:0,-1:-1}[r]] += 1
    print(f"draft L={DR.L} vs {opp}: W/D/L = {res[0]}/{res[-1]}/{res[1]} in {n}; think {efn.t:.1f}s total, {efn.t/n:.2f}s/game, {1000*efn.t/max(efn.moves,1):.0f}ms/move")
