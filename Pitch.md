# Eight-minute presentation and two-minute Q&A

Open the HTML in advance and keep the video nearby. Start with the grazing preset.

**0:00–0:45 | Slides 1 and 2**

“These two planets miss each other by 347 kilometres. Would you call that a safe miss? With the velocity uncertainty I entered, about one in three plausible trajectories ends in contact. PeriLab lets you test that difference.”

**0:45–2:05 | Slide 3 and live demo**

Replay the path. Explain that the ring marks where the incoming centre would be at contact. Run the trials. Show the threshold, then move the sideways slider slightly above and below 1. The single answer switches abruptly. The probability changes gradually. The error scale is a modelling choice.

**2:05–3:00 | Slide 4**

Draw attention to the separate distance range. Explain why near-boundary cases deserve a fresh audit. An easy miss and an obvious hit tell very little about performance where the decision is difficult.

**3:00–4:05 | Slide 5**

“Gravity bends the orbit. Conservation of energy gives the available speed at contact. Angular momentum tells us how much would have to be sideways. If that requirement exceeds the available speed, the planets miss.” Explain that the network learns the small probability error left by approximating a curved boundary with a straight line.

**4:05–4:50 | Slide 6**

Open Direct hit. Change incoming mass. The normalized geometry stays fixed, while the physical speed and impact energy change. Explain that predictions stop at contact. Show Export case.

**4:50–6:15 | Slides 7 and 8**

Run Distance stress test. Ask which estimate the audience trusts before running the simulation. Compare 0.07%, 34.28% and 34.67%. The raw network extrapolates poorly. A finite Monte Carlo sample fluctuates. The more precise benchmark is an integral. Explain the 5,000-case audit and 0.00201 percentage-point error.

**6:15–7:15 | Slide 9**

Invite a judge to change one input. Explain what remains fixed. The next experiment needs materials and hydrodynamic data to distinguish a merger from a grazing escape.

**7:15–8:00 | Slides 10 and 11**

Credit the sources and assistance. Close with “The most useful prediction here is knowing when a single orbit gives us too much confidence.” Leave the results in view.

## Likely questions

- **Why ML if the physics is known?** The deterministic condition is inexpensive. Uncertain inputs require an integral. The model approximates that integral and exposes the difference between raw and physically informed extrapolation. For one high-precision case I would use quadrature.
- **Is the feature leaking the answer?** The critical speed uses nominal inputs only. It cannot tell us the exact probability over noisy states. The network never sees the integrated label at inference.
- **Why is the error so small?** The simulator is smooth and low dimensional, and the first-order approximation already does most of the work. This measures agreement with equations under the same assumptions.
- **Why does the probability barely change with mass?** The sliders hold speed in mutual escape units and separation in summed radii. Holding physical speed fixed instead would change the dimensionless input.
- **Are the results real?** The tests ran on generated examples. No telescope observations or real collisions were used.
- **Can you predict debris?** No. The current outputs describe first contact, not the post-impact remnant.
