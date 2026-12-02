# Dev version of the tiny checkers engine (readable; golf later)
import sys

# ---- board geometry ----
# sq 0..31, rank = sq>>2, file = (sq&3)*2 + (rank&1)
STEP = [[-1]*4 for _ in range(32)]
JUMP = [[-1]*4 for _ in range(32)]
for sq in range(32):
    r, f = sq >> 2, (sq & 3) * 2 + ((sq >> 2) & 1)
    for d, (dr, df) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
        r1, f1 = r+dr, f+df
        if 0 <= r1 < 8 and 0 <= f1 < 8:
            STEP[sq][d] = r1*4 + (f1 >> 1)
        r2, f2 = r+2*dr, f+2*df
        if 0 <= r2 < 8 and 0 <= f2 < 8:
            JUMP[sq][d] = r2*4 + (f2 >> 1)

CROWN_B = 0xF0000000  # squares 28..31 (rank 7)
CROWN_W = 0xF          # squares 0..3 (rank 0)
MATE = 100000

# ---- PST (house formula) ----
ADV = [0,0,2,4,7,11,16,0]
MAN_PST = [0]*32
KING_PST = [0]*32
for sq in range(32):
    r, f = sq >> 2, (sq & 3) * 2 + ((sq >> 2) & 1)
    v = ADV[r]
    if 2 <= r <= 5 and 2 <= f <= 5: v += 3
    if f == 0 or f == 7: v -= 1
    if r == 0: v += 8 if f in (2,6) else (4 if f == 4 else 0)
    MAN_PST[sq] = v
    c = min(f,7-f) + min(r,7-r)
    KING_PST[sq] = 3*c - 6

def lsb(m):
    return (m & -m).bit_length() - 1

def evaluate(b, w, k, side):
    mat = 0; pos = 0; n = 0
    m = b
    while m:
        sq = lsb(m); m &= m-1; n += 1
        if (k >> sq) & 1:
            mat += 130; pos += KING_PST[sq]
        else:
            mat += 100; pos += MAN_PST[sq]
    m = w
    while m:
        sq = lsb(m); m &= m-1; n += 1
        sqm = 31 - sq
        if (k >> sq) & 1:
            mat -= 130; pos -= KING_PST[sqm]
        else:
            mat -= 100; pos -= MAN_PST[sqm]
    trade = int(mat * (24 - n) / 96)
    s = mat + pos + trade
    return s if side == 0 else -s

# ---- move generation ----
# move = (from, to, caps_mask, path_tuple)
def gen_jumps(sq0, sq, king, first, last, occ, them, taken, crown, path, out):
    any_jump = False
    for d in range(first, last+1):
        land = JUMP[sq][d]
        if land < 0 or (occ >> land) & 1: continue
        mid = STEP[sq][d]
        if not (them >> mid) & 1: continue
        any_jump = True
        t = taken | (1 << mid)
        if not king and (crown >> land) & 1:
            out.append((sq0, land, t, path + (land,)))
        else:
            gen_jumps(sq0, land, king, first, last, occ & ~(1 << mid), them & ~(1 << mid), t, crown, path + (land,), out)
    if not any_jump and taken:
        out.append((sq0, sq, taken, path))

def gen_moves(b, w, k, side):
    # side 0 = black, 1 = white
    us = b if side == 0 else w
    them = w if side == 0 else b
    crown = CROWN_B if side == 0 else CROWN_W
    man_first = 0 if side == 0 else 2
    out = []
    m = us
    while m:
        sq = lsb(m); m &= m-1
        king = (k >> sq) & 1
        first, last = (0, 3) if king else (man_first, man_first+1)
        gen_jumps(sq, sq, king, first, last, (us | them) & ~(1 << sq), them, 0, crown, (sq,), out)
    if out:
        return out, True
    m = us
    while m:
        sq = lsb(m); m &= m-1
        king = (k >> sq) & 1
        first, last = (0, 3) if king else (man_first, man_first+1)
        for d in range(first, last+1):
            to = STEP[sq][d]
            if to < 0 or ((us | them) >> to) & 1: continue
            out.append((sq, to, 0, (sq, to)))
    return out, False

def apply_move(b, w, k, side, mv):
    f, t, caps, path = mv
    bitf = 1 << f; bitt = 1 << t
    if side == 0:
        nb = (b & ~bitf) | bitt
        nw = w & ~caps
    else:
        nw = (w & ~bitf) | bitt
        nb = b & ~caps
    nk = k & ~caps & ~bitf
    # crown?
    crown = CROWN_B if side == 0 else CROWN_W
    if (k >> f) & 1:
        nk |= bitt
    elif (crown >> t) & 1:
        nk |= bitt
    return nb, nw, nk

# ---- search ----
class Searcher:
    def __init__(self, node_budget):
        self.budget = node_budget
        self.nodes = 0
        self.tt = {}
        self.kill = {}
        self.hist = {}
        self.aborted = False

    def order(self, moves, caps, tt_mv, ply, side):
        # returns moves sorted by heuristic score desc
        def key(mv):
            f, t, cp, path = mv
            s = 0
            if tt_mv and f == tt_mv[0] and t == tt_mv[1]:
                s += 100000
            if cp:
                # MVV-LVA-ish: value of captured pieces
                v = 0
                c = cp
                while c:
                    sq = lsb(c); c &= c-1
                    v += 130  # approx; kings worth more, refined below
                s += 10000 + v*10 - (0 if ((self.kings>>f)&1) else 0)
                # prefer capturing with man? keep simple
            else:
                crown = CROWN_B if side == 0 else CROWN_W
                if (crown >> t) & 1: s += 5000
                if (f, t) == self.kill.get((ply, 0)): s += 4000
                if (f, t) == self.kill.get((ply, 1)): s += 3000
                s += self.hist.get((side, f, t), 0)
            return -s
        return sorted(moves, key=key)

    def search(self, b, w, k, side, depth, alpha, beta, ply):
        self.nodes += 1
        if self.nodes > self.budget:
            self.aborted = True
            raise _Abort()
        if depth <= 0:
            return self.qsearch(b, w, k, side, alpha, beta, ply)
        key = (b, w, k, side)
        tt = self.tt.get(key)
        tt_mv = None
        if tt and tt[0] >= depth:
            _, flag, sc, mv = tt
            if flag == 0: return sc
            if flag == 1 and sc >= beta: return sc
            if flag == 2 and sc <= alpha: return sc
            tt_mv = mv
        elif tt:
            tt_mv = tt[3]
        moves, caps = gen_moves(b, w, k, side)
        if not moves:
            return -MATE + ply
        self.kings = k
        moves = self.order(moves, caps, tt_mv, ply, side)
        best = -MATE - 1
        best_mv = None
        flag = 2
        a = alpha
        for mv in moves:
            nb, nw, nk = apply_move(b, w, k, side, mv)
            sc = -self.search(nb, nw, nk, 1-side, depth-1, -beta, -a, ply+1)
            if sc > best:
                best = sc; best_mv = mv
            if sc > a:
                a = sc
                flag = 0
                if a >= beta:
                    flag = 1
                    if not caps:
                        if self.kill.get((ply,0)) != (mv[0], mv[1]):
                            self.kill[(ply,1)] = self.kill.get((ply,0))
                            self.kill[(ply,0)] = (mv[0], mv[1])
                        self.hist[(side, mv[0], mv[1])] = self.hist.get((side, mv[0], mv[1]), 0) + depth*depth
                    break
        self.tt[key] = (depth, flag, best, (best_mv[0], best_mv[1]) if best_mv else None)
        return best

    def qsearch(self, b, w, k, side, alpha, beta, ply):
        self.nodes += 1
        if self.nodes > self.budget:
            self.aborted = True
            raise _Abort()
        moves, caps = gen_moves(b, w, k, side)
        if not moves:
            return -MATE + ply
        if not caps:
            return evaluate(b, w, k, side)
        self.kings = k
        moves = self.order(moves, caps, None, ply, side)
        best = -MATE - 1
        a = alpha
        for mv in moves:
            nb, nw, nk = apply_move(b, w, k, side, mv)
            sc = -self.qsearch(nb, nw, nk, 1-side, -beta, -a, ply+1)
            if sc > best: best = sc
            if sc > a:
                a = sc
                if a >= beta: break
        return best

    def root(self, b, w, k, side, max_depth):
        moves, caps = gen_moves(b, w, k, side)
        if not moves: return None
        if len(moves) == 1: return moves[0]
        best_mv = moves[0]
        self.kings = k
        for depth in range(1, max_depth+1):
            self.nodes = 0
            self.aborted = False
            try:
                ordered = self.order(moves, caps, None, 0, side)
                best = -MATE-1
                a = -MATE
                cur = None
                for mv in ordered:
                    nb, nw, nk = apply_move(b, w, k, side, mv)
                    sc = -self.search(nb, nw, nk, 1-side, depth-1, -MATE, -a, 1)
                    if sc > best:
                        best = sc; cur = mv
                    if sc > a: a = sc
                if cur: best_mv = cur
            except _Abort:
                break
        return best_mv

class _Abort(Exception):
    pass

# ---- position parsing ----
NAMES = []
for sq in range(32):
    r, f = sq >> 2, (sq & 3) * 2 + ((sq >> 2) & 1)
    NAMES.append(chr(97+f) + str(r+1))

def parse_pos(text):
    parts = text.split()
    s = parts[0]
    b = w = k = 0
    for i, ch in enumerate(s):
        if ch == 'b': b |= 1 << i
        elif ch == 'B': b |= 1 << i; k |= 1 << i
        elif ch == 'w': w |= 1 << i
        elif ch == 'W': w |= 1 << i; k |= 1 << i
    side = 0 if parts[1] == 'b' else 1
    return b, w, k, side

def move_str(mv):
    return ''.join(NAMES[sq] for sq in mv[3])

if __name__ == '__main__':
    # quick self-test: perft-ish node counts and nps from start
    import time
    b, w, k, side = parse_pos("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
    s = Searcher(10**9)
    t0 = time.time()
    mv = s.root(b, w, k, side, 6)
    dt = time.time() - t0
    print("best:", move_str(mv), "nodes:", s.nodes, "time: %.2fs" % dt, "nps: %.0f" % (s.nodes/max(dt,1e-9)))
