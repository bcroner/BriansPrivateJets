# DMVE bench test

**Question:** how much thrust does a DMVE make per watt, and does it hold up at speed?

![Test rig](img/bench_rig.png)

The one number that matters is

    efficiency = thrust (N) x airspeed (m/s) / electrical power (W)

BPJ-2H needs at least 6.1 (610%) to circle the Earth and is designed around 10 (1,000%). An engine using only its own electricity cannot exceed 1.

## What to expect at 100 W

| Airspeed | A perfect ordinary engine | 6.1, minimum for the trip | 10, assumed |
|---|---|---|---|
| 0 | Any value, proves nothing | same | same |
| 10 m/s | 10 N | 61 N | 100 N |
| 20 m/s | 5 N | 31 N | 50 N |
| 30 m/s | 3.3 N | 20 N | 33 N |

The gap is huge, so **a modest rig can settle this.** It needs a force error near 0.1 N, not laboratory precision.

**Zero-airspeed tests cannot answer the question.** Any engine that pushes air, even a desk fan, gives high thrust per watt when standing still. That advantage shrinks as speed rises.

## Before you start

You need a DMVE prototype. This document covers measuring one, not building one. Start at 100 W or less.

**Safety**
- **Electromagnetic energy can burn eyes and tissue without warning.** Run only inside a closed, shielded enclosure with a door interlock. Check for leaks with a calibrated RF survey meter against the exposure limits for your frequency.
- High voltage can kill. Have a qualified person check the supply, grounding and discharge procedure. Never work on it alone.
- Discharges in air make ozone and nitrogen oxides. Vent outdoors.
- Emergency stop within reach, a CO₂ extinguisher nearby, and nobody in line with the device or the tunnel.
- Transmitting radio energy outside a shielded enclosure may need an FCC license.
- **The easiest safe route is a university RF or aerospace lab.** They have the shielding, the tunnel and the skeptics.

## Parts

| Part | Specification |
|---|---|
| Load cell and amplifier | 100 N range, 0.02 N or better, shielded |
| Thrust stand | Two flexure blades on a stiff base; first resonance above 20 Hz |
| Calibration weights | 1 g to 5 kg, with a low-friction pulley |
| Power analyzer | True power at the device terminals, 1%, rated for the waveform and frequency |
| Dummy load | Resistor or absorber, same power, **same housing, weight and wiring** |
| Wind tunnel | 0 to 30 m/s, open area at least 10 times the device's front area |
| Pitot tube, pressure, temperature | Airspeed within 2% |
| Logger | 100 samples per second or more; also temperature and tilt |
| Shielded enclosure, interlock, RF survey meter | Suited to the frequency |

If power is pulsed or at radio frequency, an ordinary wattmeter reads wrong. **Measure the input to the whole power supply as well.** If efficiency is above 1 only by one of the two measurements, the power measurement is the problem.

## Procedure

1. **Calibrate.** Hang known weights before and after each session. Put the results into the constants at the top of `bench/analyze.py`.
2. **Run each block off, on, off,** with equal times, such as 30 s each. The two "off" readings remove drift and air drag.
3. **Do six blocks** of each of these, in random order:
   - the DMVE at 0, 10, 20 and 30 m/s;
   - the dummy load at the same speeds and power;
   - the DMVE turned to push the other way, at zero airspeed.
4. **Analyze:** `python3 bench/analyze.py runs.csv`. The column names are at the top of that file. It refuses data without dummy runs.
5. **Write down the pass and fail rules first,** before any data. Keep every run, including bad ones.

## Reading the result

| Result | Meaning | Next |
|---|---|---|
| No thrust detected | Any thrust is below the error | Improve the device |
| Efficiency 1 or less | A normal electric thruster | Put the value in `design/bpj1h.json` studies; jets remain the main engine |
| Above 1 by more than the error | Extraordinary, and most likely an error | Work through the list below, then have an independent lab repeat it with their own instruments |
| Above 6.1, repeated independently | The round-the-world design has a basis | Scale up |

**Usual causes of false thrust:** cables stiffening as they warm, hot air rising, the housing tilting as it heats, magnetic pull between supply wires and the Earth or the stand, electrical noise in the load cell, static charge pulling on nearby walls, and tunnel airflow changing when the device is on.

Earlier claims of unusual electromagnetic thrust, such as the EmDrive, disappeared when cables, heat and magnetic effects were controlled. This procedure is built to catch those.

## Check the tool first

`python3 bench/analyze.py --demo` runs it on invented data for a dead device, an ordinary one and a 10x one. The automated tests confirm it recovers the right answer and does not mistake a false force for thrust.
