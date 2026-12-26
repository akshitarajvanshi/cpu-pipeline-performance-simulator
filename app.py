import html
import io
import pathlib
import subprocess

import pandas as pd
import streamlit as st


ROOT = pathlib.Path(__file__).resolve().parent
ENGINE = ROOT / "engine"
SOURCE = ROOT / "engine.cpp"
SAMPLE = """LOAD R1, R0
ADD R2, R1, R3
SUB R4, R2, R5
AND R6, R4, R7
OR R8, R9, R10
NOP"""
STAGE_COLORS = {
    "IF": "#64748b",
    "ID": "#0ea5e9",
    "EX": "#8b5cf6",
    "MEM": "#f59e0b",
    "WB": "#10b981",
    "STALL": "#ef4444",
}


def ensure_engine():
    if ENGINE.is_file():
        return
    if not SOURCE.is_file():
        raise RuntimeError(f"Can't find {SOURCE.name} beside {pathlib.Path(__file__).name}.")
    try:
        result = subprocess.run(
            ["g++", "-std=c++17", "-O2", str(SOURCE), "-o", str(ENGINE)],
            text=True,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("C++ compiler g++ is missing. Install a C++17 compiler and restart the app.") from exc
    if result.returncode:
        raise RuntimeError(f"Engine build failed: {result.stderr.strip() or 'unknown compiler error'}")


def simulate(program, forwarding):
    ensure_engine()
    try:
        result = subprocess.run(
            [str(ENGINE), "on" if forwarding else "off"],
            input=program,
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )
    except PermissionError as exc:
        raise RuntimeError(f"Can't execute {ENGINE.name}; check its file permissions.") from exc
    if result.returncode:
        raise ValueError(result.stderr.strip() or "The engine rejected this workload.")
    try:
        frame = pd.read_csv(io.StringIO(result.stdout))
    except pd.errors.ParserError as exc:
        raise RuntimeError("The engine returned an invalid report. Rebuild engine.cpp and restart.") from exc
    if frame.empty or "WB" not in frame or "stalls" not in frame:
        raise ValueError("Enter at least one valid instruction.")
    return frame.fillna("")


def schedule_grid(frame, cycles):
    labels, rows = [], []
    for _, row in frame.iterrows():
        cells = [""] * cycles
        for stage in ("IF", "ID", "EX", "MEM", "WB"):
            cycle = int(row[stage])
            cells[cycle - 1] = stage
        for cycle in range(int(row.ID) + 1, int(row.EX)):
            cells[cycle - 1] = "STALL"
        labels.append(f"I{int(row.instruction)}")
        rows.append(cells)
    return labels, rows


st.set_page_config(page_title="CoreScope | CPU Pipeline Lab", page_icon="🧭", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: radial-gradient(ellipse at 10% 0%, #172554 0, #0b1220 34rem, #080d17 70rem); color: #e5edf8; }
    [data-testid="stHeader"] { background: transparent; }
    .hero { padding: 1.2rem 0 .5rem; }
    .hero-kicker { color:#7dd3fc; text-transform:uppercase; letter-spacing:.18em; font-size:.75rem; font-weight:700; }
    .hero h1 { color:#f8fafc; font-size:2.5rem; letter-spacing:-.04em; margin:.2rem 0; }
    .hero p { color:#a8b6ca; font-size:1rem; margin:.2rem 0 1.1rem; }
    .legend { display:flex; gap:.55rem; flex-wrap:wrap; margin:.3rem 0 1rem; }
    .pill { border:1px solid #ffffff20; border-radius:999px; padding:.3rem .65rem; color:#dbeafe; font-size:.78rem; }
    .dot { display:inline-block; width:.55rem; height:.55rem; border-radius:50%; margin-right:.35rem; }
    .timeline-wrap { overflow-x:auto; border:1px solid #ffffff17; border-radius:14px; background:#0d1625cc; padding:.7rem; }
    .timeline { border-collapse:separate; border-spacing:4px; min-width:100%; }
    .timeline th { color:#93a4b9; font-size:.72rem; font-weight:600; min-width:43px; padding:.2rem; }
    .timeline th:first-child { position:sticky; left:0; background:#0d1625; min-width:52px; text-align:left; }
    .timeline td { height:34px; min-width:43px; border-radius:6px; text-align:center; font-size:.72rem; font-weight:700; color:white; }
    .timeline td.label { background:transparent; color:#dbeafe; text-align:left; position:sticky; left:0; }
    .small-note { color:#9aa9bd; font-size:.82rem; }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="hero"><div class="hero-kicker">Interactive architecture lab</div>'
    '<h1>CoreScope</h1><p>See how instructions move through a five-stage CPU pipeline.</p></div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.subheader("Workload")
    st.caption("One instruction per line. Registers are R0–R31. Use # for comments.")
    if st.button("Load sample workload", use_container_width=True):
        st.session_state["workload"] = SAMPLE
    program = st.text_area("Assembly instructions", value=SAMPLE, height=250, key="workload", label_visibility="collapsed")
    forwarding = st.toggle("Enable data forwarding", value=True, help="Forward ALU results after EX and load results after MEM.")
    st.markdown("**Supported instructions**\n\n`ADD/SUB/AND/OR/XOR Rd, Ra, Rb`  \n`LOAD Rd, Ra` · `STORE Ra, Rb` · `NOP`")

try:
    current = simulate(program, forwarding)
    baseline = simulate(program, False)
    forwarded = simulate(program, True)
    cycles = int(current.WB.max())
    instruction_count = len(current)
    total_stalls = int(current.stalls.sum())
    baseline_cycles = int(baseline.WB.max())
    speedup = baseline_cycles / cycles if cycles else 1.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total cycles", cycles, help="Includes pipeline fill and drain.")
    m2.metric("CPI", f"{cycles / instruction_count:.2f}")
    m3.metric("IPC", f"{instruction_count / cycles:.2f}")
    m4.metric("Stall cycles", total_stalls)

    st.subheader("Pipeline schedule")
    st.markdown(
        '<div class="legend">' + "".join(
            f'<span class="pill"><span class="dot" style="background:{color}"></span>{stage}</span>'
            for stage, color in STAGE_COLORS.items()
        ) + "</div>",
        unsafe_allow_html=True,
    )
    labels, rows = schedule_grid(current, cycles)
    head = "<tr><th>Instruction</th>" + "".join(f"<th>C{c}</th>" for c in range(1, cycles + 1)) + "</tr>"
    body = []
    for label, cells in zip(labels, rows):
        rendered = [f'<td class="label">{html.escape(label)}</td>']
        for cell in cells:
            color = STAGE_COLORS.get(cell, "transparent")
            rendered.append(f'<td style="background:{color}" title="{html.escape(cell)}">{html.escape(cell)}</td>')
        body.append("<tr>" + "".join(rendered) + "</tr>")
    st.markdown('<div class="timeline-wrap"><table class="timeline">' + head + "".join(body) + "</table></div>", unsafe_allow_html=True)
    st.markdown("<p class='small-note'>Each row is one instruction; red cells show dependency stalls.</p>", unsafe_allow_html=True)

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Forwarding impact")
        comparison = pd.DataFrame(
            {"Cycles": [baseline_cycles, int(forwarded.WB.max())]},
            index=["Forwarding off", "Forwarding on"],
        )
        st.bar_chart(comparison, color="#38bdf8", horizontal=True)
        st.metric("Speedup with forwarding", f"{speedup:.2f}×")
    with right:
        st.subheader("Instruction report")
        st.dataframe(current, hide_index=True, use_container_width=True)
        st.download_button(
            "Download CSV report", current.to_csv(index=False), "corescope_report.csv", "text/csv",
            use_container_width=True,
        )
    with st.expander("How to read this model"):
        st.write("Single issue, in-order timing model with IF, ID, EX, MEM, and WB stages. Results are timing estimates for this simplified model; the simulator does not execute register values or model real hardware performance.")
except ValueError as exc:
    st.error(f"Workload error: {exc}")
except (OSError, subprocess.TimeoutExpired, RuntimeError) as exc:
    st.error(f"Engine unavailable: {exc}")
