# BPJ-2H: large-cabin, round-the-world hybrid

![BPJ-2H](img/bpj2h_hero.png)

> **Everything about range here rests on one assumption: the DMVE is 10 times ("10x") as efficient as a perfect conventional engine.** In cruise that means 602 kW of electricity in and 6,020 kW of thrust power out. The other 5,420 kW would have to come from a source that has not been identified or measured. Known physics does not allow it from the generators alone. No DMVE has been built. Do not quote the range without this assumption.

| | BPJ-2H |
|---|---|
| Passengers / crew | 12 on the long mission, 16 seats / 6 pilots, plus 2 robot attendants |
| Range, **assuming 10x** | 35,400 nm |
| Once around the Earth (21,639 nm), **assuming 10x** | about 44 hours, 13,800 lb of the 25,300 lb of fuel |
| Range on jets alone, no reserves | 4,090 nm |
| Cruise | Mach 0.85, 488 kt, 41,000 ft |
| Maximum takeoff weight | 80,000 lb |
| Operating empty weight | 52,310 lb, including 5% growth margin |
| Jets | 2 × 10,000 lbf class |
| DMVEs | 2 × 3,000 lbf, assumed |
| Generators | 1,300 kW total |
| Takeoff field, all engines / no DMVEs | 4,390 / 6,180 ft |
| Overall length / span over winglets | 114 ft 10 in / 101 ft 0 in |
| Fuselage diameter | 8 ft 10 in |

![Three-view](img/bpj2h_three_view.png)

The fuselage has the length and width typical of a large-cabin business jet. The wing is ordinary for the class (aspect ratio 8), with a wider root that carries the landing gear. The shape is original, not a copy of any manufacturer's.

## Why carry twice the fuel the trip needs?

The extra fuel protects against the assumption being wrong.

![Range](img/bpj2h_range.png)

- **Weaker DMVEs:** the trip still works down to 6.1x.
- **DMVE failure in flight:** the jets restart and the airplane diverts. The jets-only distance available, without reserves:

| Distance flown | Jets-only range left |
|---|---|
| 0 | 4,090 nm |
| 5,000 nm | 3,490 nm |
| 10,000 nm | 3,010 nm |
| 15,000 nm | 2,540 nm |
| 20,000 nm | 2,070 nm |

Keep the route within these distances of a suitable airport, less reserves and wind. If the DMVE turns out to be a normal engine, at or below 100%, this airplane is at best a jet with a range of about 4,000 nm before reserves.

## Engine roles

| At 41,000 ft | Climb rate, ft/min |
|---|---|
| All four | +2,770 |
| Jets only | −980 (must descend) |
| DMVEs only | +540 |

| Takeoff at 80,000 lb | Climb gradient (2.4% is the design minimum) |
|---|---|
| All four | 21.1% |
| One jet failed | 10.1% |
| Both DMVEs failed | 13.6% |
| One jet and both DMVEs failed | 2.6% |

One DMVE alone cannot hold 41,000 ft early in the trip. Losing one means restarting a jet or descending.

## Landing gear

![Landing gear](img/bpj2h_gear.png)

Two wheels on each leg. The main legs fold inward into the belly fairing. Results are in `design/bpj2h_gear.json`; run `python3 -m bpj.gear` to repeat the checks.

| Check | Result | Limit used |
|---|---|---|
| DMVE pod above ground, parked | 2 ft 10 in | |
| Pod above ground, flat tire and strut compressed | 2 ft 0 in | 6 in |
| Roll before a pod touches | 20° | 8° |
| Roll before a wingtip touches | 11.7° | |
| Nose-up angle before the tail touches | 12.7° | 10° |
| Tip-back angle | 19° | 15° |
| Overturn angle | 56° | 63° or less |
| Weight on the nose gear | 6.8% to 9.5% | 5% to 15% |
| Stowed wheels below the cabin floor | 3.5 in | 3 in |

- Main tires about 36 × 11.7 in, nose tires 25.6 × 6.9 in. Strut stroke 15.5 in for a 10 ft/s landing.
- **The gear forced a change to the wing.** It has to sit behind the centre of gravity, which was too close to the thin rear edge of the original wing. The root is now 8 ft longer. That added 576 lb of wing, and more drag. With the generators also moved aft, range at 10x fell from 39,300 to 36,200 nm. The robots below bring it to 35,400 nm.
- Not done: strut strength, brakes, doors, braces, retraction mechanism, emergency extension.

## Cabin

![Cabin](img/bpj2h_cabin.png)

- **12 suites, each with a seat and a 6.3 ft bed.** Four have a guest seat, for 16 seats in all.
- **4 crew bunks,** one for every pilot not flying, and docks for 2 robots.
- Water and food for 18 people come to about 1,080 lb with a 50% margin. The allowance covers it.
- The overwing exits open into suites 5 to 8, so beds there must stow clear of the exits. Exit type and number need checking against Part 25.

## Crew and robots

| Crew | Hours at the controls, each pilot | Range, assuming 10x |
|---|---|---|
| 4 pilots + 2 human attendants (before) | 22.2 | 36,200 nm |
| **6 pilots + 2 robots (selected)** | **14.8** | **35,400 nm** |
| 4 pilots + 2 robots | 22.2 | 36,400 nm |
| No human crew, 4 robots (long-term goal) | none | 37,400 nm |

The robots are GrabABots, from [bcroner/GrabABot](https://github.com/bcroner/GrabABot). They take over cabin service, which frees two places for two more pilots. That cuts each pilot's time at the controls by a third, to about 8 hours in every 24.

**What the U.S. rules allow today**

- **Robot attendants: no rule is known to require a human one here.** Flight attendants are required only above 19 passengers ([14 CFR 91.533](https://www.law.cornell.edu/cfr/text/14/91.533), [135.107](https://www.law.cornell.edu/cfr/text/14/135.107)), and this cabin has 16 seats. The robots, docks and batteries still need approval as equipment.
- **Robot pilots: not allowed.** A large airplane needs a second in command as well as a pilot in command ([91.531](https://www.law.cornell.edu/cfr/text/14/91.531)), and both must be certificated people. A transport airplane must also show its minimum crew is enough for safe operation ([25.1523](https://www.law.cornell.edu/cfr/text/14/25.1523)). No passenger jet has been approved to fly without human pilots.
- 44 hours is still beyond normal commercial duty limits, even with six pilots. A charter flight needs special approval or a crew-change stop.

**Rules for the design**

- Robots have no connection to the flight controls.
- They work only when parked or in smooth cruise, and lock in their docks otherwise.
- Pilots, not robots, handle emergencies and exits. Someone must brief passengers and be assigned to the cabin in an emergency.

**What a simulated shift showed**

GrabABot has a [simulated 44-hour shift](https://github.com/bcroner/GrabABot/blob/main/docs/SHIFT_SIM.md) in this cabin, based on assumed demand and service times.

- Two robots cope; one does not, because a single failure ends service. Docks at both ends of the cabin, as drawn here, work far better than two forward.
- **The aisle is the bottleneck.** It is 20 in wide, and a robot is in it about 55% of the time. Robots must be about 16 in wide or less, with a way to let people past.
- A robot can take 47 seconds to get back to its dock when the seat belt sign comes on.
- Each dock needs a 2 kW charger with a 1 kWh robot battery, so one robot can cover if the other fails. Average power is about 0.17 kW each, well under the 0.8 kW allowed here.

Robot weight (160 lb), dock weight (60 lb) and power (0.8 kW) are placeholders, because no robot has been built. No AGI exists to run one. Run `python3 -m bpj.crew` to repeat the comparison.

## Model check at this size

The code was run on the Gulfstream G700 using published figures, with estimates for unpublished inputs.

| | Model | Published | Error |
|---|---|---|---|
| Empty weight, lb | 54,894 | 56,765 | −3% |
| Range, nm | 7,225 | 7,750 | −7% |
| Takeoff, ft | 5,641 | 5,995 | −6% |
| Landing, ft | 3,923 | 3,150 | +25% |
| Top cruise speed, kt | 545 | 516 | +6% |

Drag and fuel burn were adjusted after a first run that was 16% short on range, so this is calibration, not proof. It checks the airframe and jets only. It says nothing about the DMVE.

Published data: [Gulfstream](https://www.gulfstream.com/en/aircraft/gulfstream-g700), [Jetcraft](https://jetcraft.com/?p=101898), [GlobalAir](https://www.globalair.com/aircraft-specifications/gulfstream-aerospace/gulfstream-g700-specifications/1669).

## Open items

- **Certification moves to 14 CFR Part 25,** the airliner rules, because it is over 19,000 lb.
- Crew: 6 pilots in shifts and 2 robots. 3,040 lb is allowed for supplies, cabin items, robots and docks.
- Flutter, deep stall and engine restart after 40 cold hours at altitude are not analyzed.
- Limit load factor 3.0 g (gust). Cabin pressure difference 10.1 psi for a 5,000 ft cabin at 45,000 ft.

**First step: measure a DMVE.** See [BENCH_TEST.md](BENCH_TEST.md). Set `mission_eta` in `design/bpj2h.json` to the measured value and rerun `python3 -m bpj.hybrid design/bpj2h.json`.
