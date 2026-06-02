# Just RLC Calculator

A small Streamlit app for playing with **series RLC** circuits and **solenoid inductance** from real coil dimensions using the Wheeler Solenoid Approximation Formula. Tweak R, C, voltage, and coil geometry in the sidebar, then watch how current responds across a frequency sweep.

**Try it here:** [https://just-rlc-calculator.streamlit.app/](https://just-rlc-calculator.streamlit.app/)

## What it does

**Inductance from geometry** — Enter coil radius, length, and turn count (in mm). The app uses the **Wheeler** solenoid formula to estimate *L*, with an optional ideal long-solenoid reference for comparison.

**Frequency sweep** — Plots |I(f)| for a series RLC driven at fixed voltage. You’ll see the current peak near resonance and can compare the simulated peak frequency to the analytic value *f₀ = 1/(2π√(LC))*.

**Resonance & bandwidth** — Reports peak current, −3 dB bandwidth from the sweep, quality factor *Q*, and a short note on why current (not just impedance) is the useful quantity in a real measurement mindset.

## How to use it

1. Open the app and set **R**, **C**, and input voltage in the sidebar.
2. Enter **coil radius**, **length**, and **turns** — Wheeler *L* updates automatically.
3. Choose a **frequency range** for the sweep and read off the plot and metrics below.

There’s also a geometry summary expander and an optional raw data table if you want numbers to export.

## Under the hood

Built with **Streamlit**, **NumPy**, and **Matplotlib**. Source lives in `simulation.py`; dependencies are listed in `requirements.txt`.


made by arbust :))
