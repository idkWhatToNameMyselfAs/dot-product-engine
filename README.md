# dot-product-engine

A parameterized, pipelined signed fixed-point dot-product engine with ready/valid streaming interfaces, targeting FPGA.

## Specification

| Parameter           | Value                                   |
|---------------------|-----------------------------------------|
| Vector length N     | 16 (compile-time)                       |
| Operands            | signed 8-bit                            |
| Product             | s16, exact                              |
| Accumulator         | s21                                     |
| Multipliers P       | 1, 2, 4, 8, 16 (compile-time parameter) |
| Initiation interval | 16/P cycles                             |
| Output              | s16, saturating                         |
| Output shift        | 0 to 5 bits, runtime                    |
| Target clock        | >100 MHz post-route                     |
| Interface           | ready/valid at both ends                |

Each vector is delivered as P operand pairs per beat over 16/P beats. The output is shifted, then rounded, then clamped to s16.

## Interface

| Port         | Dir | Width | Description                              |
|--------------|-----|-------|------------------------------------------|
| `clk`        | in  | 1     | Clock                                    |
| `rst_n`      | in  | 1     | Active-low reset                         |
| `s_valid`    | in  | 1     | Input beat valid                         |
| `s_ready`    | out | 1     | Engine ready to accept a beat            |
| `s_a`        | in  | 8×P   | P signed 8-bit operands (vector A)       |
| `s_b`        | in  | 8×P   | P signed 8-bit operands (vector B)       |
| `s_last`     | in  | 1     | Marks the final beat of a vector         |
| `cfg_shift`  | in  | 3     | Output right-shift, 0 to 5               |
| `cfg_round`  | in  | 1     | Rounding enable                          |
| `m_valid`    | out | 1     | Result valid                             |
| `m_ready`    | in  | 1     | Downstream ready to accept a result      |
| `m_data`     | out | 16    | Signed 16-bit saturated result           |
| `m_overflow` | out | 1     | Result was saturated                     |

A transfer occurs on a clock edge where both valid and ready are high. Valid never depends combinationally on ready, and data is held stable while valid is high.

## Requirements

Python 3.13 (tested with 3.13.7).

| Library  | Used for                                     | Tested version |
|----------|----------------------------------------------|----------------|
| `numpy`  | Bit-accurate reference model (`model/`)      | 2.5.5          |
| `pytest` | Unit tests for the model                     | 9.2.0          |
| `cocotb` | RTL testbench, using the model as reference (planned) | —     |

```sh
python -m venv venv
venv/Scripts/activate        # Windows; use `source venv/bin/activate` elsewhere
pip install numpy pytest cocotb
```

cocotb also needs an HDL simulator on `PATH`, such as Icarus Verilog or Verilator.

Run the model tests with:

```sh
python -m pytest model/
```
