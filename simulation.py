import streamlit as st
import numpy as np
import matplotlib.pyplot as plt  # for graphs


#this was taken from the wheeler derived formula for inductance of a solenoid
u0 = 4 * np.pi * 1e-7
MM_PER_IN = 25.4


def mm_to_in(mm):
    return mm / MM_PER_IN


def mm_to_m(mm):
    return mm / 1000.0


def wheeler_geometry_mm_to_in(r_mm, l_mm):
    """Convert Wheeler inputs from mm to inches."""
    return mm_to_in(r_mm), mm_to_in(l_mm)


def wheeler_L_uH(r_in, l_in, N):
    """Wheeler solenoid: L (µH) = r² N² / (9r + 10l); r and l in inches."""
    if r_in <= 0 or l_in <= 0 or N <= 0:
        return float("nan")
    return (r_in**2 * N**2) / (9 * r_in + 10 * l_in)


def wheeler_L_from_mm(r_mm, l_mm, N):
    """r, l in mm → Wheeler inductance in henries."""
    r_in, l_in = wheeler_geometry_mm_to_in(r_mm, l_mm)
    return wheeler_L_uH(r_in, l_in, N) / 1e6


def ideal_solenoid(r, l, N):
    if r <= 0 or l <= 0 or N <= 0:
        return float("nan")
    A = np.pi * r * r
    return u0 * N * N * A / l


st.title("Arbust's RLC Circuit Inductance Calculator")
st.write(
    "Inductance uses the Wheeler formula "
    r"$L\,(\mu\mathrm{H}) = \dfrac{r^2 N^2}{9r + 10l}$"
    ". Enter *r* (radius) and *l* (coil length) in **mm** in the sidebar; "
    "they are converted to inches before the formula runs. The RLC sweep uses that *L*."
)

st.sidebar.header("Circuit parameters")
c_micro = st.sidebar.number_input("Capacitance (µF)", value=10.0, step=0.1)
r_ohm = st.sidebar.number_input("Resistance (Ω)", value=10.0, step=0.5)
v_input = st.sidebar.number_input("Input voltage (V)", value=5.0, step=0.1)

st.sidebar.header("Inductor geometry")
st.sidebar.caption(
    "Wheeler variables: *r* = mean coil radius, *l* = axial coil length, *N* = turns. "
    f"mm → in: divide by {MM_PER_IN}."
)
radius_mm = st.sidebar.number_input("Radius r (mm)", value=20.0, min_value=0.01, step=0.1)
coil_length_mm = st.sidebar.number_input("Coil length l (mm)", value=50.0, min_value=0.01, step=0.1)
N_turns = st.sidebar.number_input("Turns N", value=100, min_value=1, step=1)

r_in, l_in = wheeler_geometry_mm_to_in(radius_mm, coil_length_mm)
r_m = mm_to_m(radius_mm)
l_m = mm_to_m(coil_length_mm)

st.sidebar.caption(
    f"Converted for Wheeler: r = {r_in:.4f} in, l = {l_in:.4f} in"
)

C = c_micro * 0.000001

Nt = float(N_turns)
L_wheeler_uH = wheeler_L_uH(r_in, l_in, Nt)
L_wheeler = wheeler_L_from_mm(radius_mm, coil_length_mm, Nt)
L_ideal = ideal_solenoid(r_m, l_m, Nt)
inductance_predicted = L_wheeler

st.sidebar.metric("Predicted inductance (Wheeler)", f"{L_wheeler_uH:.3f} µH")
if np.isfinite(L_ideal):
    st.sidebar.caption(
        "Ideal long solenoid (reference): "
        + str(round(L_ideal * 1e6, 3))
        + " µH — use only if length ≫ radius."
    )

st.header("1. Frequency sweep")
st.write("Series RLC magnitude; current peak is near resonance for moderate R.")

f_min = st.number_input("Min frequency (Hz)", value=10)
f_max = st.number_input("Max frequency (Hz)", value=2000)

if inductance_predicted != inductance_predicted:  # nan
    st.error("bad")
    st.stop()
if inductance_predicted <= 0:
    st.error("Invalid geometry; inductance could not be calculated.")
    st.stop()

npoints = 500
freqs = np.linspace(f_min, f_max, npoints)
twopi = 6.283185307179586  # 2*pi
omega = twopi * freqs
XL = omega * inductance_predicted
XC = 1.0 / (omega * C)
diff = XL - XC
Z = np.sqrt(pow(r_ohm, 2) + pow(diff, 2))
current = v_input / Z

fig, ax = plt.subplots()
ax.plot(freqs, current, color="black")
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Current (A)")
ax.grid(True, linestyle="--")
st.pyplot(fig)

st.header("2. Results")
idx = np.argmax(current)
peak_freq = float(freqs[idx])
# resonance freq
f0_analytic = 1.0 / (twopi * np.sqrt(inductance_predicted * C))

st.write(
    "Predicted inductance (geometry): **"
    + str(round(inductance_predicted * 1000000, 4))
    + " µH** ("
    + format(inductance_predicted, ".6e")
    + " H)"
)
st.write("Simulated peak frequency: **{:.2f} Hz**".format(peak_freq))
st.write(
    f"Analytic resonance with predicted L: **{f0_analytic:.2f} Hz** (1/(2π√(LC)))"
) 

L_from_peak = 1 / (4 * (np.pi**2) * (peak_freq**2) * C)
msg = "Inductance implied by simulated peak and C: **" + format(L_from_peak, ".6e") + " H** (should match predicted L if the peak is resolved)"
st.success(msg)

with st.expander("Geometry summary"):
    d_over_l = l_m / (2 * r_m) if r_m > 0 else None
    st.write(
        {
            "Radius r (mm)": radius_mm,
            "Coil length l (mm)": coil_length_mm,
            "Turns N": int(N_turns),
            "Radius r (in)": r_in,
            "Coil length l (in)": l_in,
            "Wheeler L (µH)": L_wheeler_uH,
            "Length / diameter": d_over_l,
        }
    )

if st.checkbox("Show raw data"):
    arr = np.stack([freqs, current], axis=1)
    st.write(arr)

st.header("3. Current, resonance, and bandwidth")

I_peak = float(current[idx])

# −3 dB (half-power) bandwidth from the swept |I(f)| curve
half_power_level = I_peak / np.sqrt(2)
above_half = current >= half_power_level
if np.any(above_half):
    band_indices = np.where(above_half)[0]
    f_low = float(freqs[band_indices[0]])
    f_high = float(freqs[band_indices[-1]])
    bandwidth_hz = f_high - f_low
else:
    f_low = f_high = bandwidth_hz = float("nan")

# Series RLC quality factor and analytic bandwidth (narrow-band approx.)
Q_series = (1.0 / r_ohm) * np.sqrt(inductance_predicted / C) if r_ohm > 0 else float("nan")
bandwidth_analytic = f0_analytic / Q_series if Q_series > 0 and np.isfinite(Q_series) else float("nan")
I_at_resonance = v_input / r_ohm if r_ohm > 0 else float("nan")

col_a, col_b, col_c = st.columns(3)
col_a.metric("Peak current (sweep)", f"{I_peak:.4f} A")
col_b.metric("Resonance current V/R", f"{I_at_resonance:.4f} A")
if np.isfinite(bandwidth_hz):
    col_c.metric("Bandwidth (−3 dB, sweep)", f"{bandwidth_hz:.1f} Hz")
else:
    col_c.metric("Bandwidth (−3 dB, sweep)", "—")

st.markdown(
    """
### Why current matters

In a **series RLC** circuit driven by a fixed AC voltage, **current** is the quantity that
directly tells you how hard the loop is working. At resonance the inductive and capacitive
reactances cancel, impedance is smallest, and **current is largest** — that peak is what we
use here to locate the resonant frequency and cross-check inductance from geometry (Wheeler).

Current also sets **I²R losses** (heating in the resistor and wiring), limits safe component
ratings, and is what you would measure with an ammeter or infer from a sense resistor in a
real experiment.

### How current is calculated in this app

For each frequency *f* in the sweep we use angular frequency ω = 2π*f* and the standard
series impedances:

- Inductive reactance: **X_L = ωL**
- Capacitive reactance: **X_C = 1/(ωC)**
- Magnitude impedance: **|Z| = √(R² + (X_L − X_C)²)**

Ohm's law for the magnitude of phasor current:

**I(f) = V / |Z(f)|**

with *V* = input voltage and *R* = series resistance from the sidebar. The plot in section 1
is exactly this |I(f)| curve. The simulated peak frequency is where |I| is maximum on the
grid; the analytic value is **f₀ = 1/(2π√(LC))** using Wheeler *L*.

At resonance **X_L = X_C**, so **|Z| = R** and **I_peak ≈ V/R** (shown as “Resonance current V/R”).

### Bandwidth and quality factor

A resonant circuit does not respond at a single frequency only. Near *f₀*, current stays high
over a **bandwidth** Δ*f* — the span of frequencies where response is still strong.

- **Quality factor** (series): **Q = (1/R) √(L/C) = ω₀L/R = 1/(ω₀RC)**
- **Analytic bandwidth** (moderate *Q*): **Δf ≈ f₀ / Q = R / (2πL)**

On the plot, **−3 dB bandwidth** is estimated by finding where |I| drops to
**I_peak / √2** (half power). Wider Δ*f* means a more damped, less selective peak; narrow
Δ*f* means high *Q* and a sharp resonance — important when tuning filters or matching
an LC measurement to a known *C*.

**Higher R** → lower *Q* → wider bandwidth and a lower, broader current peak.
**Lower R** → higher *Q* → sharper peak and larger maximum current (watch component limits).
"""
)

if np.isfinite(Q_series):
    st.write(
        f"For your settings: **Q ≈ {Q_series:.2f}**, "
        f"**f₀ ≈ {f0_analytic:.1f} Hz**, "
        f"analytic **Δf ≈ {bandwidth_analytic:.1f} Hz** "
        f"(sweep −3 dB: **{f_low:.1f}–{f_high:.1f} Hz**, Δf ≈ **{bandwidth_hz:.1f} Hz** "
        f"if the peak lies inside the sweep range)."
    )
