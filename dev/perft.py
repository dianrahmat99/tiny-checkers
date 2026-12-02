import sys, time
sys.path.insert(0, '.')
from engine import *

def perft(b, w, k, side, depth):
    moves, caps = gen_moves(b, w, k, side)
    if depth == 1:
        return len(moves)
    n = 0
    for mv in moves:
        nb, nw, nk = apply_move(b, w, k, side, mv)
        n += perft(nb, nw, nk, 1-side, depth-1)
    return n

b, w, k, side = parse_pos("bbbbbbbbbbbb........wwwwwwwwwwww b 0")
for d in range(1, 7):
    t0 = time.time()
    print("perft", d, perft(b, w, k, side, d), "%.2fs" % (time.time()-t0))

# capture-compulsory + multi-jump sanity: position where black can double-jump
# b on c3, w on d4 and f6, empty e5 g7: c3-e5-g7
b2, w2, k2, s2 = parse_pos("....b...........w...w............ b 0")
# squares: index of c3 = rank2 -> 8..11: a3=8,b3=9,c3=10,d3=11 ; d4 rank3: 12..15 b4=12? file: rank3 odd -> files 1,3,5,7 -> b4=12,d4=13,f4=14,h4=15
# build manually instead:
b2 = 1<<10; w2 = (1<<13)|(1<<21)  # d4=13, f6: rank5 -> files 1,3,5,7 -> b6=20,d6=21,f6=22,h6=23 -> f6=22
w2 = (1<<13)|(1<<22)
moves, caps = gen_moves(b2, w2, 0, 0)
print("jump test moves:", [(move_str(m), bin(m[2])) for m in moves], "caps:", caps)
