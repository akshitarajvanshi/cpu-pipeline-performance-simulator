# cpu-pipeline-performance-simulator

CoreScope is a C++ timing model with a Streamlit dashboard for experiments on a simplified five-stage in-order CPU pipeline.

## Run (macOS/Linux)

Requirements: Python 3.9 or later and a C++17 compiler (`g++`). From the project folder:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
g++ -std=c++17 -O2 engine.cpp -o engine
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`. The dashboard can also compile `engine.cpp` automatically when the executable is missing.

## Instruction syntax

`ADD/SUB/AND/OR/XOR Rd, Ra, Rb`; `LOAD Rd, Ra`; `STORE Ra, Rb`; `NOP`. Registers R0–R31 are ordinary registers. Comments begin with `#`. Use one instruction per line.

## Model and scope

Single issue, fixed stage latency, in-order execution, separate instruction/data memory, same-cycle WB/ID register access. ALU results forward after EX; loads after MEM. Store operands are conservatively required at EX. RAW dependencies use the latest writer. Stalls hold decode and delay following instructions. CPI and IPC include pipeline fill/drain. The timeline is an instruction schedule, not an exact signal-level trace of the fetch buffer.

Timing only: no register values, memory contents, branches, caches, structural hazards, RTL, or real x86 execution. The dependency report lists dependencies that cause a stall, not all RAW dependencies. No real hardware performance claims.
