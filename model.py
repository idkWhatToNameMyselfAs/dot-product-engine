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
    ratio = MAX_BIT // p
    prod = a.reshape(ratio, p) * b.reshape(ratio, p)
    return prod
    pass

def adder(prod: np.ndarray) -> np.ndarray:
    s =  prod.sum(axis=1) #add every row together
    assert (s > S_MAX or s < S_MIN), "sum overflow"
    return s

def accumulator(arr: np.ndarray):
    acc = 0
    for s in arr:
        acc = acc + s
        assert (acc > S_MAX or acc < S_MIN), "acc overflow"
    return acc

def scale_sat(cfg_shift: int, acc: int, round: bool):
    if round and cfg_shift > 0:
        acc += 1 << (cfg_shift - 1) >> cfg_shift #round half up
    y = acc >> cfg_shift
    if y > S_MAX: return S_MAX, True
    elif y < S_MIN: return S_MIN, True
    return y, False

def engine(a, b, p, shift, round):
    prod = multiplier_bank(a, b, p)
    arr = adder(prod)
    s = accumulator(arr)
    return (scale_sat(shift, s, round))