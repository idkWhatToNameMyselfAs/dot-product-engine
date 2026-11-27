import math
import numpy as np
import pytest
import model.model as model

PS = [1, 2, 4, 8, 16]
S16_MIN, S16_MAX = -(1 << 15), (1 << 15) - 1

def ref(a, b, shift=0, rnd=False):
    x = int(np.dot(a.astype(np.int64), b.astype(np.int64)))
    y = math.floor(x / 2**shift + 0.5) if (rnd and shift) else x >> shift
    return max(S16_MIN, min(S16_MAX, y)), not (S16_MIN <= y <= S16_MAX)

def vec(rng):
    return rng.integers(-128, 128, 16, dtype=np.int8)

@pytest.mark.parametrize("p", PS)
def test_random_ref(p):
    rng = np.random.default_rng(p)
    for _ in range(500):
        a, b = vec(rng), vec(rng)
        shift, rnd = int(rng.integers(0, 6)), bool(rng.integers(0, 2))
        assert model.engine(a, b, p, shift, rnd) == ref(a, b, shift, rnd)

@pytest.mark.parametrize("p", PS)
@pytest.mark.parametrize("va,vb", [(-128, -128), (-128, 127), (127, 127), (0, 0)])
def test_constant_corners(p, va, vb):
    a, b = np.full(16, va, np.int8), np.full(16, vb, np.int8)
    for shift in range(6):
        for rnd in (False, True):
            assert model.engine(a, b, p, shift, rnd) == ref(a, b, shift, rnd)

def test_result_p_indep():
    rng = np.random.default_rng(0)
    for _ in range(200):
        a, b = vec(rng), vec(rng)
        results = {model.engine(a, b, p, 3, True) for p in PS}
        assert len(results) == 1

@pytest.mark.parametrize("acc,shift,expected", [
    (10, 2, 3),
    (-10, 2, -2),
    (9, 2, 2),
    (-11, 2, -3),
    (7, 0, 7)
])
def test_round_half_up(acc, shift, expected):
    assert model.scale_sat(shift, acc, True) == (expected, False)

def test_shift_before_clamp():
    # 100000 >> 2 = 25000 fits s16; clamping first would give 8191 with overflow
    assert model.scale_sat(2, 100000, False) == (25000, False)

def test_rounding_saturate():
    assert model.scale_sat(5, (1 << 20) - 1, False) == (S16_MAX, False)
    assert model.scale_sat(5, (1 << 20) - 1, True) == (S16_MAX, True)

def test_accumulator_assert_fires():
    with pytest.raises(AssertionError):
        model.accumulator(np.array([1 << 20]))
