# CoreScope — CPU Pipeline Performance Simulator
A C++ timing model with a Streamlit dashboard for targeted performance experiments on a simplified five-stage in-order CPU.

## Run (macOS/Linux)
```sh
g++ -std=c++17 -O2 engine.cpp -o engine
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m streamlit run app.py
```
## Instruction syntax
ADD/SUB/AND/OR/XOR Rd, Ra, Rb; LOAD Rd, Ra; STORE Ra, Rb; NOP. Registers R0–R31 are ordinary registers. Comments begin with #. One instruction per line.

## Model
Single issue, fixed stage latency, in-order execution, separate instruction/data memory, same-cycle WB/ID register access. ALU results forward after EX; loads after MEM. Store operands are conservatively required at EX. RAW dependencies use the latest writer. Stalls hold decode and delay following instructions. CPI and IPC include pipeline fill/drain. The timeline is an instruction schedule, not an exact signal-level trace of the fetch buffer.

## Scope
Timing only: no register values, memory contents, branches, caches, structural hazards, RTL, or real x86 execution. Dependency report lists dependencies that cause a stall, not all RAW dependencies. No real hardware performance claims.
