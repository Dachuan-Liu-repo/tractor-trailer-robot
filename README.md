# Tractor–Trailer Robot

A palm-sized differential-drive tractor that tows, parks and picks up passive
trailers, designed in SolidWorks as a testbed for multi-agent path finding with
articulated robots.

![Simulation demo](docs/sim_demo.gif)

*Three tractors bring three loaded trailers to their goals, handing them over on the way (GIF at 2× speed).*

**Status: CAD design and kinematic simulation. Not built yet.**

![CAD model](docs/images/iso_front.png)

- 185 × 78 × 48 mm, 157 g
- Hitch on the drive-axle midpoint, so turning in place does not move the trailer
- Hitch range ±92°, measured by an AS5600 magnetic angle sensor
- No interference over the full hitch range (checked in SolidWorks)

## Trailer handoff

![Docking](docs/images/docking.png)

A trailer stands on its own wheels and a ball caster, so it can be parked
anywhere. A tractor reverses under it, a V-shaped slot guides the kingpin in, and
a micro servo swings a latch finger behind the kingpin. The pull goes through
the finger into the deck, not through the servo.

In the simulation, handing trailers over at shared bays beats each tractor
towing its own trailer the whole way:

| | Makespan | Towing | Driving empty |
|---|---|---|---|
| Handoff | 43.9 s | 12.1 m | 4.5 m |
| No handoff | 54.6 s | 12.1 m | 9.9 m |

Not covered yet: one tractor towing two trailers.

## Files

- `cad/` – SolidWorks 2026 model, open `tractor_trailer_robot.SLDASM`
- `export/` – STEP of the assembly, STL of each of the 11 printed parts
- `sim/index.html` – the simulation above, open it in a browser
- `drawings/` – 2D drawings of the printed parts (PDF)
- `analysis/calcs.py` – design calculations

## Parts

Pololu #3065 gearmotor ×2, #1452 wheels, #951 ball caster ×2, #2130 DRV8833 driver ·
Seeed XIAO ESP32C3 · Adafruit #6357 AS5600, #2201 micro servo, #1578 LiPo ·
Ø6 × 2.5 mm diametric magnet. Their CAD models (`vendor/`) come from Pololu,
Seeed Studio and Adafruit.

## References

- J.-P. Laumond, "Controllability of a multibody mobile robot," *IEEE Trans. Robotics and Automation*, 9(6), 1993. (tractor–trailer kinematics)
- R. Stern et al., "Multi-Agent Pathfinding: Definitions, Variants, and Benchmarks," *SoCS*, 2019.
- H. Ma, J. Li, T. K. S. Kumar, S. Koenig, "Lifelong Multi-Agent Path Finding for Online Pickup and Delivery Tasks," *AAMAS*, 2017.
- B. Coltin, M. Veloso, "Online Pickup and Delivery Planning with Transfers for Mobile Robots," *ICRA*, 2014. (handing loads between robots)

Designed by Dachuan Liu.
