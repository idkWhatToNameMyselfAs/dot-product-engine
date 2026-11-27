import numpy as np
MAX_BIT = 16
S_MAX = (1 << (MAX_BIT - 1)) - 1
S_MIN = -(1 << (MAX_BIT - 1))
'''
Arch:
P: number of parallel product/sum engines
multiplier_bank: multiply p element of a and b, return array of 16/p elements
'''

def multiplier_bank(a: np.ndarray, b: np.ndarray, p: int) -> np.ndarray:
    a = a.astype(np.int64)
    b = b.astype(np.int64)
    ratio = MAX_BIT // p
    prod = a.reshape(ratio, p) * b.reshape(ratio, p)
    return prod

def adder(prod: np.ndarray) -> np.ndarray:
    s =  prod.sum(axis=1) #add every row together
    p = prod.shape[1]
    tree_w = 16 + (p.bit_length() - 1)  # s(16 + log2 P)
    TREE_MAX = (1 << (tree_w - 1)) - 1
    TREE_MIN = -(1 << (tree_w - 1))
    assert np.all((s >= TREE_MIN) & (s <= TREE_MAX)), "sum overflow"
    return s

def accumulator(arr: np.ndarray):
    acc = 0
    for s in arr:
        acc = acc + int(s)
        assert (acc >= -(1 << (21 - 1)) and acc <= (1 << (21 - 1)) -1), "acc overflow"
    return acc

def scale_sat(cfg_shift: int, acc: int, rnd: bool):
    if rnd and cfg_shift > 0:
        acc += 1 << (cfg_shift - 1) #rnd half up
    y = acc >> cfg_shift
    if y > S_MAX: return S_MAX, True
    elif y < S_MIN: return S_MIN, True
    return y, False

def engine(a, b, p, shift, rnd):
    prod = multiplier_bank(a, b, p)
    arr = adder(prod)
    s = accumulator(arr)
    return (scale_sat(shift, s, rnd))