# Algaephyte A-01 — engineering design study (rev A, 2026-12-20)

Status: **concept design study**. No physical A-01 unit has been assembled,
calibrated or tested. Every number marked "design target" is a specification
to build against, not a measurement. The Blender renders and the spec sheet
exported through Canva are concept visualisations, not photographs of a built
instrument.

This file is the one source of truth for the page copy, the Blender model and
the spec sheet. If a number changes, change it here first.

## Form and materials

| Item | Specification |
| --- | --- |
| Overall size | 300 mm wide x 300 mm deep x 470 mm high (vessel and lid fitted) |
| Base enclosure | 300 x 300 x 78 mm, 6061-T6 aluminium, bead-blasted, hard-anodised charcoal-forest |
| Base edges | 4 mm chamfer, 3 mm corner radius |
| Feet | 4 x nitrile rubber, 30 mm diameter, 6 mm high |
| Front fascia | 3 mm smoked polycarbonate inset, laser-etched "ALGAEPHYTE", "A-01" and "ORR BIOLOGICALS - LOS ANGELES" |
| Vessel | Borosilicate glass 3.3, 180 mm outer diameter x 260 mm high, 3.0 mm wall, rounded base; **no base port** - all wetted connections enter through the lid; etched graduations at 1, 2, 3, 4 L |
| Vessel volume | 5.0 L nominal, 4.2 L working (design) |
| Lid | 316L stainless steel, 196 mm diameter x 12 mm, silicone gasket, 3 x M4 captive thumbscrews |
| Lid ports | 10 ports, numbered in the port map below |
| Target dry mass | 6.5 kg without culture |

## Port map (lid)

All wetted connections to the culture are made through the 196 mm 316L lid.
The vessel is a plain glass cylinder with a rounded base and no base outlet.

| Port | Fitting | Carries |
| --- | --- | --- |
| 1 | Centre bezel, Ø 34 mm | Downward imager pod: 8 MP camera + 6-LED ring |
| 2 | Ø 12 mm compression gland | pH glass electrode, tip about 80 mm below the lid |
| 3 | Ø 12 mm compression gland | DO probe, tip about 80 mm below the lid |
| 4 | Ø 6 mm compression gland | DS18B20 temperature sheath, tip about 90 mm below the lid |
| 5 | Ø 12 mm compression gland | EC/TDS two-electrode probe (K ≈ 1), tip about 80 mm below the lid |
| 6 | Ø 16 mm compression gland | Turbidity/OD optical dip probe: 850 nm emitter and photodiode across a 10 mm gap at the tip (about 70 mm depth), stainless shroud as a light baffle |
| 7 | Ø 8 mm push-fit | 0.22 um PTFE vent filter (silicone 4 x 6 mm not used here; disc filter screws or pushes onto the fitting) |
| 8 | Ø 8 mm push-fit | Feed line, silicone 4 x 6 mm from the peristaltic pump (headspace spout) |
| 9 | Ø 8 mm push-fit | Aeration line, silicone 4 x 6 mm to a sintered 316L sparger stone about 15 mm above the vessel floor |
| 10 | Ø 8 mm push-fit | Sample/drain dip tube reaching about 10 mm above the vessel floor; silicone 4 x 6 mm to the front-right barb, pinch clamp |

**Render status:** the Blender lid model (`blender/a01_parts_vessel.py`) has the
six original positions only: imager pod, pH, DO, temperature, vent and feed.
Ports 5 (EC/TDS), 6 (optical OD), 9 (aeration) and 10 (sample/drain) are
revision A additions required by the sensing and fluidics tables below. They
are specified here but not yet modelled in the concept renders; update the lid
model and re-render before presenting the lid as final.

## Light engine

- Two vertical light columns on the base, one each side of the vessel:
  62 mm wide x 300 mm high x 22 mm deep, bead-blasted 6061 aluminium body with
  rear heat-sink fins.
- Each column: 6 high-power LEDs behind a 2 mm frosted polycarbonate diffuser:
  2 x 660 nm deep red, 2 x 5700 K white, 2 x 450 nm royal blue.
- PWM dimming 0-100 % per column, 20 kHz, two independent channels.
- Design target: 0-600 umol m-2 s-1 at the inner vessel wall, measured later
  with a quantum meter; no light-performance claim is made today.

## Sensing (six channels plus imager)

| Channel | Sensor | Path | Existing repo support |
| --- | --- | --- | --- |
| pH | Glass electrode, BNC, analog conditioner board (lid port 2) | MCP3008 CH0 (SPI) | Yes, hardware/pi-sensors (two-point calibration required) |
| Temperature | DS18B20, stainless sheath, 1-Wire (lid port 4) | GPIO4 | Yes, hardware/pi-sensors |
| Turbidity / OD proxy | 850 nm NIR emitter + photodiode at the tip of a baffled stainless dip probe (lid port 6, 10 mm gap), analog conditioner | MCP3008 CH1 | Yes, hardware/pi-sensors (proxy only, calibrate per organism) |
| Dissolved oxygen | Galvanic or optical DO probe, analog conditioner (lid port 3) | MCP3008 CH3 | Yes, optional and disabled by default |
| Light (wall illuminance) | BH1750 digital illuminance sensor, 16-bit, on the inner face of a light column (no vessel port) | I2C | Design addition; lux is a relative proxy, not PAR |
| TDS / conductivity | Two-electrode probe, K ≈ 1, through-lid dip probe (lid port 5), analog EC/TDS conditioner board | MCP3008 CH2 | Design addition; needs calibration |

- Imager: 8 MP colour camera (CSI, fixed focus, f/2.0) in the lid centre,
  looking down into the culture; ring of 6 warm-white LEDs behind a diffuser.
  Field of view about 140 mm at the liquid surface. Images are records, not
  identity or contamination claims.

## Fluidics

- Peristaltic pump: 12 V DC, 3-roller head, 0.1-25 mL/min (design target),
  mounted in the front-right bay of the base. Silicone tubing 4 x 6 mm.
- Aeration: 12 V micro diaphragm pump inside the base draws ambient air through
  the rear air-inlet barb and a 0.22 um PTFE inline filter; 0.5 L/min design
  target; check valve at the pump outlet; silicone line 4 x 6 mm through lid
  port 9 to a sintered 316L sparger stone about 15 mm above the vessel floor.
- Vent: 0.22 um PTFE disc filter on lid port 7; it keeps the vessel from
  pressurising during feed or aeration.
- Sample / drain: dip tube through lid port 10 reaching about 10 mm above the
  vessel floor, silicone line 4 x 6 mm to a front-right barb with a pinch
  clamp. The vessel has no base port.
- Feed: lid port 8, silicone line 4 x 6 mm to the peristaltic pump and a media
  bottle position at the rear-left of the base.

## Electronics and power

- Controller: Raspberry Pi 5 (4 GB) on brass standoffs, 40-pin header. The
  read-only sensor bridge in hardware/pi-sensors is tested on a Pi 3 B+ and
  targets the same 40-pin header pinout.
- ADC: MCP3008, 8-channel 10-bit, SPI0 (CH0 pH, CH1 turbidity, CH2 EC/TDS,
  CH3 DO; CH4-7 spare).
- Display: 2.4 inch IPS, 240 x 320, ST7789, SPI1, behind the fascia window;
  shows state, the last readings and faults, never a fabricated live value.
- Controls: machined aluminium rotary encoder knob (22 mm, knurled) and one
  illuminated run button (16 mm, emerald ring, latching stop).
- Actuator drivers: low-side MOSFET for the pump with flyback diode and
  in-line fuse; two MOSFET channels for the light columns; independent
  watchdog relay module with RC timer that drops actuator power if the
  controller stops ticking.
- Power: external 12 V 4 A DC supply (48 W), 5.1 V 5 A buck for the Pi,
  3.3 V low-noise regulator for analog sensors; rear rocker switch and 2 A fuse.
- Rear I/O: 12 V DC barrel jack, USB-C service port, rocker switch, fuse
  holder, air-inlet barb (with the 0.22 um PTFE inline filter), drain/sample
  barb, 40 mm fan vent.
- Wiring: 4-wire I2C (SDA, SCL, 3V3, GND), SPI0, 1-Wire, PWM pair, pump pair;
  analog and 12 V actuator looms routed separately either side of the chassis.

## Control architecture (design)

SENSE -> MODEL -> CHECK -> PROPOSE -> VERIFY. The read-only bridge exposes no
actuator routes. Actuator permission belongs to a separate watchdog-backed
controller, not to a language model. Fault rules to test: stale or implausible
reading, malformed proposal, lost inference, and command/output disagreement.

## What exists today (do not overstate)

- `hardware/pi-sensors/`: tested read-only Python bridge for Pi 3 B+ (DS18B20,
  MCP3008 CH0 pH, CH1 turbidity, optional CH3 DO), with unit tests.
- `tools/algaephyte/`: this spec, the Blender scene that produces the concept
  renders, the print layout and exported Canva spec sheet, and a GPU render
  notebook for Kaggle/Colab (written, not yet run; see `gpu/README.md`).
- Design notes in the blog: six culture signals, control-loop architecture,
  bounded AI proposals, digital twin and Droop/Steele notes.

Nothing in this repository is a built or validated A-01 instrument. Parts are
proposed, not ordered. Design targets are not results.
