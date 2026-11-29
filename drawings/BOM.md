# Parts list (BOM)

Everything needed to build the motorised elbow model. "Buy" includes spares, because small screws and nuts go missing.

## Laser-cut parts

3 mm acrylic, one piece about 175 × 290 mm. Cut file: [`cad/arm_model_cut_3mm_acrylic.dxf`](../cad/arm_model_cut_3mm_acrylic.dxf)

| Part | Qty |
|---|---|
| Base | 1 |
| Backboard | 1 |
| Gusset | 2 |
| Upper arm | 1 |
| Forearm | 1 |
| Hand | 1 |
| Elbow spacer | 1 |

## Fasteners

Pan or socket head bolts (not truss/mushroom heads). See [DWG-05](DWG-05_fastener_locations.pdf) for where each one goes.

| Item | Used for | Need | Buy |
|---|---|---|---|
| M3 × 20 bolt | Elbow pivot | 1 | 3 |
| M3 × 12 bolt | Upper arm to backboard | 2 | 4 |
| M3 × 10 bolt | Wrist | 2 | 4 |
| M3 hex nut | Elbow (2, locked against each other), wrist, upper arm | 6 | 10 |
| M3 flat washer, metal | Elbow | 1 | 4 |
| M2 × 10 bolt (M2 × 8 also fits) | Elbow horn to forearm | 2 | 4 |
| M2 hex nut | Elbow horn | 2 | 4 |
| M2 × 8 self-tapping screw | Servo to backboard (normally in the servo bag) | 2 | 4 |
| M7 × 0.75 panel nut + washer | Potentiometer (check thread on your pot) | 1 | 2 |
| Stick-on rubber feet | Base | 4 | 4 |
| M3 nylock nut (optional) | Instead of plain M3 nut + thread-locker; one nylock replaces the two elbow nuts | (5) | 8 |

**Nylock nuts are optional, and only for M3.** The plain nuts with thread-locker above are the standard build. M2 nylocks aren't needed (they're also hard to find in shops): the M2 nuts on the elbow horn stay plain and are tightened firmly.

## Electronics

This table is for the Arduino sketch, wired as in [DWG-04](DWG-04_wiring.png). For the Wi-Fi admin version, see the changes below it.

| Item | Qty | Notes |
|---|---|---|
| MG90S metal-gear servo, with horns | 1 | Metal double-arm horn on the servo; plastic cross horn at the elbow |
| ESP8266 NodeMCU v2/v3 or Wemos D1 mini | 1 | Drives the servo directly; no servo driver board needed |
| 10 kΩ linear potentiometer (B10K), panel mount, + knob | 1 | Powered from 3V3, not 5 V |
| Momentary push button, 7 mm panel mount (PBS-110 type) | 1 | Push-to-make, not latching |
| 470 µF 16 V electrolytic capacitor | 1 | Across VIN–GND, near the servo |
| 220–470 µF 16 V electrolytic capacitor | 1 | Across VIN–GND, at the board (brownout protection) |
| 100 µF ≥6.3 V electrolytic capacitor | 1 | Across 3V3–GND (Wi-Fi current spikes, steadier knob reading) |
| 0.1 µF ceramic capacitor | 1 | Optional, across VIN–GND at the board |
| 330 Ω resistor | 1 | Optional, in series in the servo signal wire |
| Dupont jumper wires, female–female (+ a few male–female) | ~10 | |
| Micro-USB data cable, short and thick | 1 | Not charge-only |
| USB power bank | 1 | Keep total capacitance on the 5 V line under about 1000 µF |

### Wi-Fi admin version ([DWG-06](DWG-06_wiring_wifi.png))

Same as the table above, with these changes:

| Change | Item | Qty | Notes |
|---|---|---|---|
| Leave out | Momentary push button | – | The demo is started from the admin page |
| Add | 220 Ω resistor | 1 | In series in the servo signal wire (D2). Use this instead of the optional 330 Ω |
| Add | 5 V supply, 2 A or more, with a DC jack or screw terminal | 1 | Powers the servo only. Its GND joins the board's GND |
| Move | 470 µF 16 V capacitor | 1 | Across the servo supply's + and GND, near the servo (not across VIN) |
| Keep | USB power bank or phone charger, micro-USB data cable | 1 | Powers the board |

## Consumables

| Item | Qty |
|---|---|
| Braided fishing line, 20–30 lb | ~40 cm |
| Medium-strength thread-locker (Loctite 243 or similar) | 1 small tube (not needed with nylock nuts) |
| Fevikwik / super glue | 1 tube |

Thread-locker: a tiny drop on the wrist and upper-arm nuts only, kept off the acrylic (it can crack it). The elbow uses two nuts locked against each other instead.

## Tools

- Phillips screwdrivers PH0 and PH1 (or Allen keys for socket-head bolts)
- 5.5 mm spanner (M3 nuts) and 4 mm spanner (M2 nuts), or small pliers
- Side cutters (to trim the cross horn's short arms)
- Hand drill with a 3 mm bit (to open the cross horn's centre)
- Ruler or calipers (to match the horn holes)
- Multimeter (to check VIN is about 4.5–5 V)
- Soldering iron (optional)
