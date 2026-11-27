# Python model

`model.py` is the bit-accurate reference model of the dot-product engine. Each function corresponds to one pipeline stage. All arithmetic is exact (`int64` / Python `int`); asserts check that each intermediate value fits the width chosen for that stage in the RTL.

## Constants

| Name | Value | Meaning |
|---|---|---|
| `MAX_BIT` | 16 | Vector length N (also used as the output width) |
| `S_MAX`, `S_MIN` | 32767, −32768 | s16 output range |

## Functions

### `multiplier_bank(a, b, p)`
Splits the two 16-element vectors into 16/P beats of P lanes and multiplies them element by element. Inputs are widened to `int64` first so 8-bit products cannot wrap.

| | Name | Type | Description |
|---|---|---|---|
| in | `a`, `b` | `np.ndarray`, shape (16,) | Signed 8-bit operand vectors |
| in | `p` | `int` | Multipliers per beat: 1, 2, 4, 8 or 16 |
| out | — | `np.ndarray`, shape (16/P, P) | Exact s16 products; row = beat, column = lane |

### `adder(prod)`
Models the adder tree: sums each beat's P products into one value. Asserts every sum fits s(16 + log₂P).

| | Name | Type | Description |
|---|---|---|---|
| in | `prod` | `np.ndarray`, shape (16/P, P) | Products from `multiplier_bank` |
| out | — | `np.ndarray`, shape (16/P,) | One tree sum per beat |

### `accumulator(arr)`
Adds the per-beat sums into one total for the vector. Asserts the running total fits s21.

| | Name | Type | Description |
|---|---|---|---|
| in | `arr` | `np.ndarray`, shape (16/P,) | Beat sums from `adder` |
| out | — | `int` | Full-precision dot product (s21) |

### `scale_sat(cfg_shift, acc, rnd)`
Converts the accumulator total to the s16 output: arithmetic right shift, optional round-half-up, then clamp. Order is shift → round → clamp, matching the RTL.

| | Name | Type | Description |
|---|---|---|---|
| in | `cfg_shift` | `int` | Right-shift amount, 0 to 5 |
| in | `acc` | `int` | Total from `accumulator` |
| in | `rnd` | `bool` | Apply round-half-up before shifting |
| out | — | `(int, bool)` | `(m_data, m_overflow)`: s16 result and whether it saturated |

### `engine(a, b, p, shift, rnd)`
Top-level model: runs the four stages in order and returns what the hardware should output for one vector. This is the only function the testbench compares against.

| | Name | Type | Description |
|---|---|---|---|
| in | `a`, `b` | `np.ndarray`, shape (16,) | Signed 8-bit operand vectors |
| in | `p` | `int` | Multipliers per beat: 1, 2, 4, 8 or 16 |
| in | `shift` | `int` | Output shift, 0 to 5 |
| in | `rnd` | `bool` | Rounding enable |
| out | — | `(int, bool)` | `(m_data, m_overflow)` |
