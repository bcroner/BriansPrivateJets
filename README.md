# BriansPrivateJets: BPJ-1

A free, open-source light business jet. Civil use, 8 passengers, two crew, two turbofans. No licensing fees.

![BPJ-1](docs/img/hero.png)

> **Status: concept design, revision 0.1. Do not build or fly from these files.** They fix the size, shape, weights and predicted performance. They do not contain a structure, systems, or manufacturing drawings. See [docs/ROADMAP.md](docs/ROADMAP.md).

| | BPJ-1 (predicted) |
|---|---|
| Passengers / crew | 8 / 2 |
| Range, 4 passengers | 2,000 nm |
| Range, 8 passengers | 1,610 nm |
| Cruise / top speed | 401 / 462 kt (Mach 0.70 / 0.78) |
| Maximum altitude | 45,000 ft |
| Maximum takeoff weight | 18,200 lb |
| Operating empty weight | 11,455 lb, including 8% growth margin |
| Takeoff field, sea level / 5,000 ft | 3,420 / 4,000 ft |
| Landing distance | 2,870 ft |
| Engines | 2 × 3,600 lbf class turbofan |
| Length / span over winglets | 53 ft 8 in / 56 ft 11 in |

Range includes a 100 nm alternate and a 30-minute hold. Expect errors of about 5% on range, 10% on empty weight and 20% on field length; [docs/DESIGN.md](docs/DESIGN.md) shows why.

![Three-view](docs/img/three_view.png)

## Hybrid version: BPJ-1H

The project's intended design has four engines: two jets and two electric Dark Matter Vectoring Engines (DMVE). All four lift it to 41,000 ft, then it cruises with the jets off. The long-term goal is a nonstop flight around the world.

**The DMVE is unproven and does not exist yet.** With a perfect one, the predicted range is 2,270 nm. Circling the Earth would take about ten times the thrust that energy conservation allows from the onboard generators. See [docs/HYBRID.md](docs/HYBRID.md). The figures in the table at the top are for the two-jet BPJ-1.

![BPJ-1H](docs/img/bpj1h_hero.png)

## Large-cabin version: BPJ-2H

A 12-passenger, long-range hybrid in the size class of a Gulfstream G700, with its own shape. It is sized to fly around the world nonstop **on the assumption that the DMVE is 10 times as efficient as energy conservation allows from onboard power.** That is a project assumption, not a test result. With the jets alone it could fly about 4,100 nm before reserves. It carries 6 human pilots and 2 [GrabABot](https://github.com/bcroner/GrabABot) robot attendants, which are not built yet. See [docs/BPJ-2H.md](docs/BPJ-2H.md).

![BPJ-2H](docs/img/bpj2h_hero.png)

## What is here

| Path | Contents |
|---|---|
| `design/bpj1.json` | Every design input. Change this to change the airplane. |
| `design/bpj1_results.json` | Computed weights, performance, stability and loads |
| `design/bpj1h*.json` | The same for the four-engine hybrid |
| `design/bpj2h*.json` | The large-cabin hybrid |
| `design/check_*.json` | Three real jets used to check the method |
| `bpj/` | Sizing code (Python standard library only) |
| `cad/build.py`, `cad/out/` | Exterior 3D model: STEP and STL, in mm |
| `bench/` | Analysis tool for DMVE bench tests |
| `docs/` | Design reports, [DMVE bench test](docs/BENCH_TEST.md) and roadmap |

## Run it

```
pip install -r requirements.txt
python3 -m bpj                            # size the airplane
python3 -m bpj design/check_cj4.json      # compare the method with a real jet
python3 cad/build.py && python3 cad/figures.py
python3 -m bpj.hybrid                     # four-engine hybrid study
python3 cad/build.py bpj1h && python3 cad/hybrid_figure.py
python3 -m bpj.hybrid design/bpj2h.json   # large-cabin hybrid
python3 -m bpj.gear                       # its landing gear checks
python3 -m bpj.crew                       # human and robot crew options
python3 cad/cabin_and_rig.py              # cabin plan and test-rig drawing
python3 bench/analyze.py --demo           # DMVE test analysis on invented data
python3 cad/build.py bpj2h && python3 cad/bpj2h_figures.py
python3 -m pytest
```

## License

GNU AGPLv3, see [LICENSE](LICENSE). No warranty. Anyone who builds an aircraft is responsible for its safety, certification, and any third-party patents.
