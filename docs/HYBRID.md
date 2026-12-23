# BPJ-1H: four-engine hybrid

![BPJ-1H](img/bpj1h_hero.png)

Two turbofans at the tail plus two Dark Matter Vectoring Engines (DMVE) under the wings. The DMVE is an intended electric engine that pushes with electromagnetic waves, powered by onboard jet-fuel generators.

- **Takeoff and climb:** all four engines.
- **Cruise at 41,000 ft:** jets off, DMVEs only.
- **Goal:** fly around the world nonstop.

> **The DMVE does not exist yet, and there is no test data for it.** Its size, weight and thrust here are placeholders. **The goal is not a predicted capability.** On generator power alone, this airplane cannot reach it even with a perfect DMVE. The reasons are below.

## What works on paper

The jets shrink from 3,600 to 2,800 lbf each, and each DMVE is assumed to give 800 lbf.

| At 41,000 ft | Climb rate, ft/min |
|---|---|
| All four engines | +2,840 |
| Jets only | −250 (cannot hold altitude) |
| DMVEs only | +280 (can cruise, cannot usefully climb) |

So all four are needed to reach 41,000 ft, and the DMVEs can then hold it, if they meet their assumed thrust at close to 100% efficiency.

**All four must not be needed to survive a takeoff.** The airplane has to climb away safely after an engine fails. This layout does:

| Takeoff at 19,000 lb | Climb gradient (2.4% is the design minimum) |
|---|---|
| All four | 25.7% |
| One jet failed | 12.8% |
| Both DMVEs failed | 17.3% |
| One jet and both DMVEs failed | 4.3% |

## Range

![Range against efficiency](img/bpj1h_range.png)

| DMVE efficiency | Range, 4 passengers |
|---|---|
| 80% (the generators would also need about 20% more power) | 1,830 nm |
| 100%, perfect | 2,270 nm |
| 100%, with a 45% efficient generator instead of 30% | 3,360 nm |
| **988%, needed to circle the Earth** | **21,639 nm** |

Efficiency is thrust power out divided by electrical power in. **Above 100%, an engine puts out more energy than it receives.** An engine that runs only on the generators cannot do that, whatever its mechanism.

The same limit as thrust per kilowatt at cruise speed:

| | N per kW |
|---|---|
| Needed for circumnavigation | 47.8 |
| Perfect engine at 401 kt | 4.84 |
| Pure electromagnetic beam, no air pushed (1/c) | 0.0000033 |

So a DMVE in air has to push on the air, as microwave-plasma and ion thrusters do. High thrust per kilowatt measured on a stationary bench does not carry over to 401 kt.

**Could dark matter supply the missing energy?** In this project "dark matter" means anything smaller than a hydrogen atom, which is broader than the astronomers' meaning. No measured supply of usable energy is known for either. For the astronomers' kind, the density inferred near Earth is far too low (about 0.3 GeV/cm³, moving at about 230 km/s). Matching cruise drag by stopping that flow would need a collector of 2×10¹⁴ m², about 40% of the Earth's surface. Converting all of its mass to energy would still need 112,000 m².

## What would circle the Earth

With a 40% generator and an 85% efficient electric fan, the share of takeoff weight that must be fuel:

| Lift-to-drag ratio | Fuel share |
|---|---|
| 14 (BPJ-1H) | 85% |
| 20 | 74% |
| 25 | 66% |
| 30 | 59% |
| 37 | 51% |

This leaves out reserves, climb and wind. BPJ-1H is 29% fuel. A real circumnavigator needs very long, thin wings and more than half its weight in fuel. Voyager (1986) and GlobalFlyer (2005) did it that way, with one or two people aboard.

## Other limits

- **Flight time is about 55 hours.** That needs relief pilots, beds, food, water and a lavatory, none of which are in the weight.
- **If the DMVEs quit over an ocean,** the jets must restart and reach land. Even with the hypothetical 988% engine, jets-only range falls from 1,320 nm (5,000 nm into the flight) to 600 nm (18,000 nm in).
- **Weight is at the 19,000 lb Part 23 limit,** with no room to grow.
- The under-wing pods have not been checked for ground clearance or flutter.

## The next step is a bench test

1. Build a small DMVE and measure thrust and electrical power together. Include a zero-thrust control, and run it in both directions to expose heat, cable and magnetic errors.
2. Repeat in a wind tunnel at rising airspeed. Thrust × airspeed ÷ power is the number that matters.
3. Put the measured efficiency into `hybrid.fly()` in `bpj/hybrid.py` to get the real range.

A result above 100% would need independent replication before anyone relies on it.

Full procedure: [BENCH_TEST.md](BENCH_TEST.md).

Run the study with `python3 -m bpj.hybrid`. All numbers are in `design/bpj1h_results.json`. The accuracy limits in [DESIGN.md](DESIGN.md) apply here too.
