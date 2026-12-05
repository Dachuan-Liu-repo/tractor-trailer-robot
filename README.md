# Tractor–Trailer Robot

A palm-sized differential-drive tractor pulling a passive trailer, designed in
SolidWorks as a testbed for multi-agent path finding with articulated robots.

![Simulation demo](docs/sim_demo.gif)

![CAD model](docs/images/iso_front.png)

**Status: CAD design and kinematic simulation. Not built yet.**

- 185 × 78 × 47 mm, 148 g
- Hitch on the drive-axle midpoint, so turning in place does not move the trailer
- Hitch range ±92°, measured by an AS5600 magnetic angle sensor
- 8 printed parts, no supports needed
- No interference over the full hitch range (checked in SolidWorks)

## Files

- `cad/` – SolidWorks 2026 model, open `tractor_trailer_robot.SLDASM`
- `export/` – STEP of the assembly, STL of each printed part
- `sim/index.html` – the simulation above, open it in a browser
- `drawings/` – 2D drawings of the printed parts (PDF)
- `analysis/calcs.py` – design calculations

## Parts

Pololu #3065 gearmotor ×2, #1452 wheels, #951 ball caster, #2130 DRV8833 driver ·
Seeed XIAO ESP32C3 · Adafruit #6357 AS5600 and #1578 LiPo · Ø6 × 2.5 mm diametric magnet.
Their CAD models (`vendor/`) come from Pololu, Seeed Studio and Adafruit.

Designed by Dachuan Liu.
