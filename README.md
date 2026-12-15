# PeriLab | PS-06 — Prediction of Planetary Collisions

Team PeriLab · [Aditya Singhal](https://www.linkedin.com/in/aditya-singhal-922a4827b/) · DOOMSNIGHT ML Sprint 2026, GDG on Campus NSEC

[Launch simulator](https://adi238ind.github.io/PeriLab/) · [Watch the demo](https://adi238ind.github.io/PeriLab/PeriLab-Demo.mp4) · [View slides](https://adi238ind.github.io/PeriLab/PeriLab.pdf)

## Try it in one minute

Open **PeriLab.html** in a modern browser. The standalone file includes both trained models. No installation, internet connection, server or keys are needed. Use **PeriLab-Demo.mp4** for a 44-second visual walkthrough generated with the same simulator. The 11-page presentation is **PeriLab.pdf**. The last slide links directly to the online project.

1. Select **Grazing pass**. The nominal orbit misses by 347 km, yet measurement uncertainty gives a 34.69% probability of contact.
2. Choose **Run 16,384 trials**. The fixed-seed check gives 35.09%. Each trial samples new velocity components and computes periapsis.
3. Choose **Find grazing threshold**. The deterministic outcome is just at contact. Move the transverse slider a little to either side and compare the probability with the nominal result.
4. Choose **Distance stress test** and run the trials again. At 16 contact radii the raw network gives 0.07%, the hybrid gives 34.28% and the sample gives 34.67%. This example illustrates extrapolation risk.
5. Choose **Direct hit**. Change incoming mass while keeping speed in escape units fixed. Observe the physical speed and energy. Export the case as JSON.

## Question and scope

How do mass, velocity, size and separation affect whether two approaching planets touch, and what are the conditions at impact? For a student, a single orbit hides the effect of uncertain velocities. PeriLab draws the trajectory, estimates the probability of touching and reports speed, angle from the normal and centre-of-mass kinetic energy at contact, or surface clearance for a miss.

This educational model assumes isolated spherical bodies, inverse-square gravity and a planar approach. It stops at first contact or closest approach. No fragmentation, material strength, spin, tides, atmosphere, many-body dynamics, post-impact claims or observational calibration. The example probabilities are conditional on a chosen noise model. Do not interpret them as forecasts for known planets.

## Physics

One length unit R is the sum of radii. One speed unit is sqrt(2 G (M1+M2)/R). With Earth as target and mass ratio m, equal density gives R = 6371 (1 + m^(1/3)) km. At fixed dimensionless geometry mass changes the physical scale, not the dimensionless probability.

Let d be separation in R, u positive inward speed and v transverse speed in escape units. Specific angular momentum is d v. Conserving energy gives squared speed at contact u² + v² + 1 − 1/d. For contact the squared radial speed there must be nonnegative. Therefore

    (d² − 1) v² ≤ u² + 1 − 1/d
    L = sqrt((u² + 1 − 1/d) / (d² − 1))

L is the critical transverse speed. The implementation uses the conic in the target frame. Replay approximates flight time by integrating path length divided by speed and compresses the result to 2.6 seconds. The exported eventSeconds field is in physical seconds. The narrow paths change transverse speed by one standard deviation each way. Relative kinetic energy uses half the reduced mass times the squared physical impact speed.

Reference for the underlying energy and angular momentum relations: [JPL, Fundamentals of Orbital Mechanics, chapter 7](https://spsweb.fltops.jpl.nasa.gov/portaldataops/mpg/MPG%20Book/Release/Chapter7-OrbitalMechanics.pdf). The probability model and datasets are specific to this project.

## What the model learns

Independent normal velocity errors have standard deviations s u and s u/d. Inward draws are folded positive. This is a controlled teaching assumption. The transverse scale keeps angular momentum uncertainty comparable across separations. Integrate the conditional Gaussian probability of −L ≤ V ≤ L at each sampled radial velocity using 64-point Gauss–Hermite quadrature. No observed collision data are used.

The linearized baseline approximates this integral with Φ(z), where z = (L − v) / (s u sqrt(1/d² + [u/((d²−1)L)]²)). The residual model learns 1000 times the difference from Φ(z). Features are z clipped to ±6, u, s, 1/d and v/L. These use only the given state and physical constants. The final estimate clips Φ(z) + network output / 1000 to [0,1]. A separate raw network uses d, u, v and s to predict clipped probability logits. Both use standardized inputs, tanh layers of 32 and 16 units, Adam and early stopping. The comparison changes both representation and training target. It does not isolate one feature's effect.

The exact integral remains practical here. The neural network is a compact approximation for repeated use and a way to study extrapolation. No speed advantage is claimed.

## Reproduce

Use Python 3.12, Node.js 22+ and the pinned Python dependencies. Run from this directory.

    python -m pip install -r requirements.txt
    python validate.py
    python audit.py
    node test.js

Rebuild with the following commands. The supplied weights were trained using one OpenBLAS thread. Floating point and early stopping can vary across platforms. The presentation and HTML performance table describe the supplied run.

    python train.py
    python build.py
    node test.js
    python audit.py

On Linux set OPENBLAS_NUM_THREADS=1 before training. On Windows PowerShell use $env:OPENBLAS_NUM_THREADS="1". The generator in train.py reconstructs the development data from seed 806. CSV files provide the evaluation cases and reference predictions. scores.json uses probability units. Multiply errors by 100 for percentage points.

## Evidence and limitations

18,000 development examples include a 10% early stopping split. Training inputs cover d from 3 to 12, u from 0.3 to 1.6, v/L from 0 to 2 and s from 0.01 to 0.14, sampled uniformly and independently. The standard and distance sets use seeds 807 and 808. They informed design decisions. After freezing the model, audit.py drew a fresh near-grazing set with seed 971845, v/L from 0.9 to 1.1, d from 3 to 18 and 128-point quadrature.

| Mean absolute error, percentage points | Standard 4,000 | Distant 2,000 |
|---|---:|---:|
| Nominal yes/no | 2.65240 | 2.62412 |
| Raw neural network | 0.23212 | 6.73888 |
| Linearized physics | 0.03851 | 0.04290 |
| Hybrid | 0.00040 | 0.00046 |

Many cases have probabilities near zero or one. For the 5,000 fresh boundary cases, hybrid MAE was 0.00201 percentage points, 95th percentile absolute error 0.00619, and maximum 0.03470. Linearized MAE was 0.23061. See audit.txt. All scores measure numerical agreement within the assumed simulator.

The live sensitivity plot sweeps transverse speed from 0 to twice the critical value. Each sample check reports a 95% Wilson interval for the trial proportion. It captures sampling variability under the model, not uncertainty in the physics.

The independent Cartesian solver agreed on 150/150 nominal outcomes including 78 contacts. The largest relative timing error against the numerical solver was 0.00173%. The JavaScript checks compare 6,000 exported predictions, 96 path cases and nine Monte Carlo results. At 16,384 trials the worst-case sampling standard error is about 0.39 percentage points. Use quadrature to judge small errors.

ChatGPT assisted with project design, implementation, evaluation, documentation and presentation. Organizer artwork is retained in the official event template.
