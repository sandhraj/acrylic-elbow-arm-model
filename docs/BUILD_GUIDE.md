# Motorised Elbow Model: Complete Guide & Engineering Drawings

**Author:** Sandheep Rajendran · Open-source design (code MIT, drawings and docs CC BY 4.0)

## 1. Overview

A working model of the human elbow for a school project on muscles and joints. It is a right arm seen from the side, cut from 3 mm acrylic. An MG90S servo at the shoulder pulls two cords, the **biceps** in front and the **triceps** behind, so the forearm bends and straightens like a real arm. A knob moves the arm, a button runs slow "biceps curls" on their own, and a phone can move it over Wi-Fi.

What it teaches:

- The elbow is a **hinge joint**: it bends in one plane only.
- Muscles work in **antagonistic pairs**: they can only pull, so one bends the joint and the other straightens it.
- Muscles attach near the joint, which makes the forearm a **third-class lever**: a short pull gives a large, fast movement of the hand.

**Key specifications**

| Item | Value |
| --- | --- |
| Overall height | 200 mm (backboard) |
| Base footprint | 145 × 90 mm |
| Upper arm (shoulder to elbow pivot) | 70 mm |
| Forearm (elbow to wrist pivot) | 54 mm |
| Shoulder / elbow pivot height above base | 174 mm / 104 mm |
| Elbow movement | 0° (straight) to 130° (fully bent) |
| Servo to elbow ratio | 1 : 1 |
| Cord attachment radius (both horns) | 16.8 mm |
| Cord length (biceps and triceps) | 70 mm, stays constant through the whole movement |
| Servo | MG90S metal gear, 5 V, about 1.8 kg·cm. The arm needs well under 0.5 kg·cm |
| Controller | ESP8266 (NodeMCU or Wemos D1 mini), USB powered. No servo driver needed |
| Material | One 171 × 285 mm piece of 3 mm acrylic, cut only (no engraving) |

## 2. How it works

**The muscles.** Two horns (lever arms) do the work. One is on the servo at the shoulder, and one is bolted to the forearm at the elbow. The biceps cord ties the front tips of the two horns together, and the triceps cord ties the back tips together. When the servo turns one way, it pulls the biceps cord up, which pulls the front of the forearm up, so the elbow bends. Turning back pulls the triceps cord, which straightens the arm. Neither cord can push, which is exactly why real joints need a pair of muscles.

**Why the cords never go slack.** The two horns use holes at the same distance from their centres (16.8 mm). The horns, plus the two cords and the upper arm between the pivots, form a **parallelogram**. In a parallelogram, opposite sides stay parallel and the same length however it leans. So both horns always point the same way, the elbow turns exactly as far as the servo (1:1), and both cords stay exactly 70 mm long the whole time. If the holes don't match, the parallelogram breaks: one hole's difference (about 2.6 mm) lets a cord go nearly 5 mm slack at one end of the movement.

**Where the muscles attach.** Each cord starts at the shoulder (the muscle's **origin**) and ends on the forearm near the elbow (its **insertion**). The back tip of the elbow horn sticks up behind the elbow, just like the olecranon of the ulna, the bony point where the real triceps attaches.

**The lever.** The cords pull between 7 and 17 mm from the elbow pivot, but the hand is about 90 mm away. A 30 mm pull on the biceps sweeps the hand through a large arc. That makes the arm fast and far-reaching, but the muscle has to pull several times harder than the weight in the hand. The horn has its best grip when the forearm is near horizontal, which is the same position where a real arm works hardest to hold a load.

**The control.** The ESP8266 plays the role of the brain and nerves. It reads the knob (potentiometer) and moves the servo to match, easing in and out so the motion looks natural. Press the button and it runs slow curls on its own, printing which muscle is contracting to the Serial Monitor. It also makes its own Wi-Fi hotspot, so a phone can move the arm with an on-screen slider. The Wi-Fi admin version (section 6) joins your home Wi-Fi instead. Its admin page shows the arm live, and you drag it on screen to move the real arm.

![The arm straight, half bent and fully bent, with the two horns staying parallel](../images/motion_preview.png)

## 3. Components and parts list

A shopping list with spare quantities to buy is in [`drawings/BOM.md`](../drawings/BOM.md).

**Laser-cut acrylic (3 mm, one 171 × 285 mm piece)**

| # | Part | Qty | Size (mm) | Job |
| --- | --- | --- | --- | --- |
| A1 | Base | 1 | 145 × 90 | Holds the frame; holes for knob and button (the button hole is unused in the Wi-Fi version) |
| A2 | Backboard | 1 | 70 × 203 (incl. tabs) | The "torso"; servo window near the top |
| A3 | Gusset | 2 | 43 × 78 | Triangle braces behind the backboard |
| A4 | Upper arm (humerus) | 1 | 48 × 111 | Sits flat on the backboard |
| A5 | Forearm (radius and ulna) | 1 | 34 × 83 | Two slots set the elbow horn angle |
| A6 | Hand | 1 | 33 × 51 | Bolted at the wrist |
| A7 | Elbow spacer | 1 | Ø 11 | Gap between the bones (the "cartilage") |

**Fasteners**

| Where | Part | Qty |
| --- | --- | --- |
| Elbow pivot | M3 × 20 bolt + 2 × M3 nut (locked against each other) + M3 washer | 1 |
| Upper arm to backboard | M3 × 12 bolt + M3 nut + a drop of thread-locker | 2 |
| Wrist | M3 × 10 bolt + M3 nut + a drop of thread-locker | 2 |
| Elbow horn to forearm | M2 × 10 bolt + M2 nut (plain; tighten firmly) | 2 |
| Servo to backboard | the 2 self-tapping screws that come with the MG90S | 2 |
| Feet | stick-on rubber bumpers | 4 |

**Nuts:** the model uses plain hex nuts, which are easy to buy. [DWG-05](../drawings/DWG-05_fastener_locations.png) shows where each one goes.

- **Wrist and upper arm:** tighten the nut, then add a tiny drop of medium thread-locker (Loctite 243 or similar) where the bolt comes out of the nut. Keep it off the acrylic: thread-locker can crack it.
- **Elbow:** no thread-locker. Use two nuts locked against each other, so the joint keeps swinging freely.
- **Nylock nuts (optional, M3 only):** you can use M3 nylock nuts instead of plain nut + thread-locker, and one M3 nylock instead of the two elbow nuts.
- **M2 nuts:** these are always plain, because M2 nylocks are hard to find in shops. Tighten them firmly; the horn is clamped flat against the forearm, so they stay put.

**Electronics**

| Part | Qty | Notes |
| --- | --- | --- |
| MG90S servo (metal gear) | 1 | With its horns: the metal double-arm horn goes on the servo; the plastic cross horn goes at the elbow |
| ESP8266 board (NodeMCU v2/v3 or Wemos D1 mini) | 1 | Plus micro-USB cable. Drives the one servo directly, so no servo driver board is needed |
| 10 kΩ potentiometer + knob | 1 | Panel mount, 7 mm bush |
| Mini push button, momentary (PBS-110 type) | 1 | Panel mount, 7 mm hole. Arduino sketch only; the Wi-Fi version starts the demo from its admin page |
| 470 µF electrolytic capacitor, 10 V or more | 1 | Recommended; steadies the servo supply |
| Jumper wires (Dupont) | ~10 | Female-to-female for the board's header pins |
| USB power bank | 1 | Better than a laptop port |
| **Wi-Fi admin version only:** 220 Ω resistor | 1 | In series with the servo signal wire, to protect the pin |
| **Wi-Fi admin version only:** 5 V supply, 2 A or more | 1 | Powers the servo separately (DWG-06); its GND joins the board's GND |

**Consumables**

- Braided fishing line, 20–30 lb: about 40 cm. Braid doesn't stretch; nylon monofilament does.
- Fevikwik or acrylic cement for the tab joints, and a drop for each knot.
- Medium-strength thread-locker (Loctite 243 or similar): a small tube, for the wrist and upper-arm nuts. Not needed if you use nylock nuts.

**Tools**

- Small screwdrivers, pliers or a 5.5 mm spanner for M3 nuts
- Side cutters (to trim the cross horn's short arms)
- Hand drill with a 3 mm bit (to open up the cross horn's centre)
- Ruler or calipers (to match the horn holes)
- Soldering iron, optional (for neat wires to the knob and button)

## 4. Engineering drawings

Six A4 drawing sheets, plus the cut layout. All dimensions are in millimetres. The DXF and SVG files are the master for cutting; these sheets are for checking parts and understanding the design. DWG-01 to DWG-04 and DWG-06 are also in [`engineering_drawings.pdf`](../drawings/engineering_drawings.pdf). DWG-05 has its own PDF, [`DWG-05_fastener_locations.pdf`](../drawings/DWG-05_fastener_locations.pdf).

| Sheet | Title | Scale | What it shows |
| --- | --- | --- | --- |
| DWG-01 | General arrangement | about 1:2 | Front elevation with key heights and lengths; plan view of the base; build notes |
| DWG-02 | Arm parts | 1:1 on A4 | Upper arm, forearm, hand and spacer, with hole tables. Includes a 50 mm scale-check bar |
| DWG-03 | Frame parts | about 1:1.25 | Backboard, base and gusset, with hole and slot tables |
| DWG-04 | Wiring diagram | not to scale | ESP8266, servo, knob, button and capacitor connections (Arduino sketch) |
| DWG-05 | Fastener locations | not to scale | Where every screw, nut and washer goes: front view, base from above, elbow section, key |
| DWG-06 | Wiring diagram, Wi-Fi admin version | not to scale | Servo on D2 through 220 Ω, separate 5 V servo supply, knob (firmware/elbow_arm_wifi) |

**How to read the hole tables.** Each hole or slot has a red letter on the drawing. The table gives its X and Y position from the part's datum (marked on each sheet: usually the main pivot hole), its size and what it is for. Rectangles are listed as width × height.

**Design rules used throughout:**

- M3 holes are Ø 3.3 (clearance). M2 slots are 2.3 wide.
- Slots for 3 mm tabs are 3.2 wide, so tabs push in snugly and are then glued.
- The servo window is the MG90S body (22.8 × 12.2 mm) plus 0.4 mm clearance.
- The laser's kerf (about 0.1–0.2 mm) is not compensated; the clearances above allow for it.

**DWG-01 General arrangement:** the assembled model, key heights and the base layout.

![DWG-01 General arrangement](../drawings/DWG-01_general_arrangement.png)

**DWG-02 Arm parts:** print at 100% on A4 and check the 50 mm bar to compare parts 1:1.

![DWG-02 Arm parts](../drawings/DWG-02_arm_parts.png)

**DWG-03 Frame parts:** backboard, base and gussets.

![DWG-03 Frame parts](../drawings/DWG-03_frame_parts.png)

**DWG-04 Wiring diagram (ESP8266):**

![DWG-04 Wiring diagram](../drawings/DWG-04_wiring.png)

**DWG-05 Fastener locations:** where every screw goes, with an elbow close-up.

![DWG-05 Fastener locations](../drawings/DWG-05_fastener_locations.png)

**DWG-06 Wiring diagram (Wi-Fi admin version):**

![DWG-06 Wiring diagram, Wi-Fi admin version](../drawings/DWG-06_wiring_wifi.png)

**Cut layout:** all eight parts nested on one 171 × 285 mm piece, at least 3 mm apart.

![Nested cut layout, 171 x 285 mm](../images/cut_sheet_preview.png)

## 5. Assembly

The exploded diagram shows where every part goes. Its two section drawings show the layer order at the shoulder and at the elbow.

**Layer stack (back to front)**

- **Shoulder:** servo (from behind, tabs on the back face of the backboard) → backboard → upper arm → shoulder horn.
- **Elbow:** bolt head (sitting in the Ø 7 hole in the backboard) → upper arm → spacer → forearm → elbow horn (hub facing you) → washer → nut 1 → nut 2 (locked against nut 1).

**Steps**

1. **Peel and dry-fit the frame.** Peel off the protective film. Push the backboard's two bottom tabs and both gussets' bottom tabs into the base slots, and the gussets' front tabs into the backboard slots. When everything sits square, glue the joints with Fevikwik or acrylic cement.
2. **Fit the servo.** Push the MG90S into the backboard's window from the back, shaft at the top end of the window and pointing to the front. The mounting tabs rest on the back face. Fix it with its two screws, which self-tap into the Ø 1.6 pilot holes.
3. **Prepare the elbow horn.** Snip the plastic cross horn's two short arms off flush with the hub. Drill the centre out to 3 mm. Measure the shoulder horn's outermost hole from its centre (about 16.8 mm) and mark the elbow-horn hole at the same distance.
4. **Fit the elbow horn.** Lay it on the front of the forearm with the hub over the elbow hole and the long arm along the two slots. Bolt it down with 2 × M2 × 10 through whichever horn holes sit over the slots: heads behind the forearm, nuts on top.
5. **Attach the hand.** Bolt it to the front of the forearm's wrist end with 2 × M3 × 10 and nuts. When they're tight, put a tiny drop of thread-locker where each bolt comes out of its nut, keeping it off the acrylic. Nylock nuts can be used instead. Take the top bolt out later if you want to show the wrist as a second hinge.
6. **Make the elbow.** Push the M3 × 20 from behind through the upper arm, spacer, forearm and elbow horn hub. Add the washer and the first nut. Tighten it until the forearm swings freely without wobbling. Then hold the first nut still with a spanner and tighten the second nut hard against it, so the two lock together. No thread-locker here. Alternatively, use one M3 nylock nut and tighten it until the forearm swings freely.
7. **Mount the arm.** Lay the upper arm flat on the front of the backboard. The top of the servo pokes into the upper arm's window and the elbow bolt head drops into the Ø 7 hole. Fix it with 2 × M3 × 12 bolts from the front, nuts on the back, then add a drop of thread-locker on each nut (or use nylock nuts).
8. **Wire and program.** For the Arduino sketch, wire the ESP8266 as in DWG-04, mount the knob and button in the base and upload the sketch (section 6). For the Wi-Fi admin version, wire as in DWG-06 instead (no button) and install the firmware (section 6). On power-up the servo goes to its REST position.
9. **Fit the shoulder horn.** With the servo powered at REST and the arm hanging straight, press the metal horn onto the spline parallel to the elbow horn: front end pointing down and forward, about 25° off vertical. Fix it with the horn screw. If the spline teeth stop it lining up exactly, adjust `REST_DEG` in the sketch a few degrees until the two horns are exactly parallel.
10. **Tie the muscles.** Keep the servo powered at REST and the arm hanging straight.
    - **Biceps:** front tip of the shoulder horn to the front tip of the elbow horn.
    - **Triceps:** back tip to back tip.
    - Use the matching holes (R 16.8 on both horns). Each cord should be just snug, the same length as the gap between the pivots (70 mm). Knot on top of the horn and put a drop of glue on each knot.

**Exploded assembly diagram:**

![Exploded assembly diagram with parts list and layer sections](../drawings/assembly_diagram.png)

## 6. Electronics and code

There are two firmware options. They need different wiring:

- **Arduino sketch** (below, DWG-04): knob, demo button, and its own phone hotspot.
- **Wi-Fi admin version** ([further down](#wi-fi-admin-version-micropython), DWG-06): joins your home Wi-Fi, gives an admin page with a draggable arm, and updates over Wi-Fi.

**Wiring for the Arduino sketch** (see DWG-04)

| From | To (NodeMCU label) |
| --- | --- |
| Servo orange (signal) | D5 (GPIO14) |
| Servo red (+) | VIN (5 V from USB) |
| Servo brown (−) | GND |
| Pot middle leg (wiper) | A0 |
| Pot outer legs | 3V3 and GND. Not 5 V: the NodeMCU's A0 takes 0–3.3 V. Swap them if the knob works backwards |
| Button | D6 (GPIO12) and GND (no resistor; the sketch uses the internal pull-up) |
| 470 µF capacitor (recommended) | Across VIN and GND near the servo, + leg to VIN |

Power the board from a USB power bank. Laptop ports often can't supply the servo's starting current, which makes the board reset. Avoid D3, D4 and D8 for anything else you add: they affect how the ESP8266 boots.

**Do you need a servo driver?** No. The ESP8266 drives one MG90S directly; its 3.3 V signal works with the servo, and the servo's power comes from VIN, not the ESP8266's own 3.3 V regulator. A PCA9685 driver board only makes sense if you later add several servos (a moving wrist or fingers, for example).

**The sketch** ([`elbow_arm_esp8266.ino`](../firmware/elbow_arm_esp8266/elbow_arm_esp8266.ino)). In the Arduino IDE, add the ESP8266 board package (Boards Manager URL `https://arduino.esp8266.com/stable/package_esp8266com_index.json`), then pick **NodeMCU 1.0 (ESP-12E Module)** or **LOLIN(WEMOS) D1 mini**. The Servo and Wi-Fi libraries come with the board package.

| Setting | Default | What it does |
| --- | --- | --- |
| `REST_DEG` | 25 | Servo angle with the arm hanging straight. Fine-tune so the two horns are parallel |
| `RANGE_DEG` | 130 | Servo travel from straight to fully bent. 1:1, so this is also the elbow travel. Keep it at 150 or below |
| `REVERSE` | false | Set to true if the arm bends when it should straighten |
| `PULSE_MIN_US` / `PULSE_MAX_US` | 500 / 2400 | MG90S pulse range. Set explicitly because the ESP8266 core's default (1000–2000 µs) gives only about 90° of travel |
| `WIFI_ON`, `AP_SSID`, `AP_PASS` | true, ElbowArm, elbow123 | The phone hotspot. Set `WIFI_ON` to false to turn it off |

**Modes**

- **MOVE (knob):** the arm follows the knob, smoothed so it moves like a muscle rather than jerking.
- **DEMO (button):** slow biceps curls with ease-in and ease-out. The Serial Monitor (115200 baud) prints which muscle is contracting. Press again to stop.
- **Phone:** join the Wi-Fi network **ElbowArm** (password `elbow123`) and open `http://192.168.4.1`. The page has a slider and a demo button. Turning the knob takes control back.

**Calibration, in order**

1. Upload the sketch with the horn off. The servo goes to `REST_DEG`.
2. Fit the shoulder horn parallel to the elbow horn (arm hanging straight). Adjust `REST_DEG` until it's exact.
3. Tie the cords at REST.
4. Turn the knob slowly to full. If the servo buzzes or strains at the bent end, lower `RANGE_DEG` by 5–10.

### Wi-Fi admin version (MicroPython)

The [`firmware/elbow_arm_wifi`](../firmware/elbow_arm_wifi) firmware is an alternative to the Arduino sketch. The board joins your home Wi-Fi and serves an admin page. The page draws the arm live: backboard, servo, both horns, and the biceps and triceps cords. You drag the forearm on screen and the real arm follows. After a one-time USB install, every update goes over Wi-Fi.

**Wiring for this version** (see DWG-06; it differs from DWG-04):

| From | To | Notes |
| --- | --- | --- |
| Servo signal (yellow/orange) | **D2 (GPIO4)** through a **220 Ω** resistor | The resistor protects the pin |
| Servo + (red) | **External 5 V supply** | Not VIN; the servo gets its own supply |
| Servo − (brown) | Supply GND **and** board GND | The shared ground is required |
| 470 µF capacitor | Across the servo's 5 V and GND, near the servo | + leg to 5 V |
| Pot outer legs | 3V3 and GND | Knob fully down = arm straight |
| Pot middle leg (wiper) | A0 | |
| Demo button | Not used | The biceps-curl demo is started from the admin page |
| Board power | USB (power bank or phone charger) | The servo still runs from its own 5 V supply |

Don't connect the external 5 V to the board's VV/VIN pin while USB is plugged in: that would push 5 V back into the computer. Use 115200 baud for any USB work; boards with clone FT232R USB chips are unreliable at higher speeds.

**Wi-Fi login (setup).** The board remembers up to 5 Wi-Fi networks. At power-up it joins the strongest saved one in range. On first start, or when no saved network is in range, it makes a setup hotspot, **Servo-Setup-XXXX** (password `servo-setup`). Join it from a phone and a sign-in page opens; if it doesn't, go to `http://192.168.4.1`. Pick your home network (2.4 GHz only), type its password and tap **Connect**. The page then shows the board's new address. Write it down, switch the phone to that same Wi-Fi network and open the address. A network is saved only once the board has connected to it, so a wrong password doesn't replace a good one.

**At a new location** (school, a friend's house), the board finds none of its saved networks and opens the setup hotspot by itself after about 20 seconds; the slow blue blink shows it's ready. Do the setup once. Next time it joins that network automatically. Either way, the setup hotspot is only for setup: to use the admin page, your phone must be on **the same Wi-Fi network as the board**. Open the address the setup page showed. School Wi-Fi that needs a username or a login page won't work with the ESP8266. Use your phone's hotspot instead (2.4 GHz), and open the admin page on that same phone.

To add another network while the board is already connected, either:
- use **Add a Wi-Fi network** on the admin page (saved networks are kept), or
- power up the board and hold its **FLASH** button while the blue LED blinks fast (the first 3 seconds).

**Admin page** (`http://<board address>/`):

- **Arm control:** drag the forearm in the drawing, or use the slider, to move the real arm. The arm glides to each new position. The biceps cord turns bold red while the elbow bends (flexion); the triceps cord turns bold blue while it straightens (extension).
- **Presets:** **Straight**, **Half** and **Bent**, plus **Start biceps curls** for the demo.
- **Knob:** turning it always takes control back. **Back to knob** does the same.
- **Status:** knob position, servo pulse, servo timing, Wi-Fi signal, address, uptime, free memory and firmware version.
- **Calibration:** set the pulse for *straight* and *fully bent* in 10 µs steps. **Go** moves the real arm there so you can check it, then **Save calibration**. The tested values are 759 µs straight, 2092 µs bent and 126° of travel. They match `REST_DEG` = 25 and 130° travel in the Arduino sketch. Stop if the servo buzzes or strains: that end is past the arm's limit.
- **Wi-Fi & board:** the saved networks with a **Forget** button each, **Add a Wi-Fi network**, and restart.

**Updates over Wi-Fi.** `python3 ota.py push` compiles the code, uploads it with a checksum, restarts the board and checks it came back. If new code ever fails to start, the board falls back to a small recovery server that still accepts updates, so USB isn't needed again. See the firmware [README](../firmware/elbow_arm_wifi/README.md) for details.

## 7. Tips

**Laser cutting**

- Send the DXF (layer CUT) or the SVG; both are 1:1 in mm. Ask the shop to cut from an offcut about 175 × 290 mm, which is often cheaper than starting a new sheet.
- Ask them to measure the sheet. "3 mm" acrylic is often 2.7–2.9 mm; thinner sheet makes the tab slots loose, but glue still fixes it.
- Keep the protective film on until assembly so the parts don't scratch.
- Check one M3 bolt in a Ø 3.3 hole and one tab in a slot before you leave the shop.

**Mechanical**

- Matching holes on the two horns matter more than anything else. Measure both from the centre of the hub, not from the edge.
- Do not overtighten the elbow. Set the first nut so the forearm drops under its own weight when the servo is unpowered, then lock the second nut against it.
- Thread-locker attacks acrylic. Add it only after tightening, as a tiny drop on the bolt end beyond the nut, and wipe away anything that runs towards the plastic.
- Acrylic cracks if bolts are forced. Open any tight hole with a 3.5 mm drill by hand rather than forcing the bolt.
- Glue the frame tabs only after the dry fit is square; Fevikwik sets in seconds.

**Cords**

- Use braided fishing line; monofilament stretches and the arm will feel sloppy.
- A double overhand knot plus a drop of glue is enough. Leave a 5 mm tail.
- Tie both cords with the servo powered at REST, so the horn can't move while you tie.

**Electronics**

- Calibrate before tying the cords; a wrong `REST_DEG` with cords tied can strain the servo.
- If the servo jitters, it's almost always the power supply: use a power bank and add the capacitor.
- Don't run the servo against a stop. If you hear it buzzing at either end, reduce `RANGE_DEG`.

**Presentation**

- Add printed labels: humerus, radius, ulna, biceps, triceps, tendon, elbow (hinge joint).
- Use DEMO mode, the phone slider, or the Wi-Fi version's **Start biceps curls** button while presenting, so both hands are free to point. On the admin page, the biceps or triceps cord lights up as it pulls, which makes a good live diagram to project.
- Show the lever: bend the arm slowly and point out how a small pull near the elbow makes the hand move a long way.
- Unplug the servo and move the arm by hand to show that each muscle can only pull, never push.
- Remove the top wrist bolt to show a second hinge joint.

## 8. Troubleshooting

| Problem | Likely cause | Fix |
| --- | --- | --- |
| One cord goes slack partway through the movement | Horns not parallel, or tie holes at different distances from the centre | Adjust `REST_DEG`; re-tie at matching holes |
| Arm bends when it should straighten | Servo turns the other way | Sketch: set `REVERSE = true`. Wi-Fi version: swap the Straight and Bent values in Calibration |
| Knob works backwards | Pot outer legs swapped | Swap the 3V3 and GND legs, or set `REVERSE` |
| Board resets or servo jitters | Weak USB supply | Use a power bank; add the 470 µF capacitor |
| Servo only moves about 90° | Default ESP8266 pulse range | Keep `PULSE_MIN_US` 500 and `PULSE_MAX_US` 2400 in `servo.attach` |
| Servo buzzes at full bend | Asking for more travel than the arm allows | Sketch: lower `RANGE_DEG` by 5–10. Wi-Fi version: move the Bent value 30–50 µs towards Straight in Calibration |
| Phone can't find ElbowArm | Wi-Fi off or board still booting | Check `WIFI_ON = true`; wait a few seconds after power-up |
| Elbow stiff or sticky | Elbow nuts too tight | Hold the inner nut, undo the outer one, back the inner nut off a quarter turn, then lock the outer nut against it again (with a nylock, just back it off a quarter turn) |
| Elbow wobbles | Elbow nuts too loose | Undo the outer nut, tighten the inner one until the wobble just stops, then lock the outer nut against it again |
| Wrist or upper-arm nuts work loose | No thread-locker | Retighten and add a drop of thread-locker (off the acrylic), or use M3 nylock nuts |
| Shoulder horn rubs the upper servo screw | Tall screw head | Use a lower-profile head, or put a thin washer under the horn |
| Tabs loose in slots | Thin sheet | Glue the joints |
| Phone drops the Servo-Setup hotspot | Phone leaves networks without internet | Wait for the sign-in page, or open `http://192.168.4.1` straight away; turn off mobile data and auto-join for your home Wi-Fi during setup |
| Admin page won't open | Board got a new address, or it's in setup mode | Check your router's device list, or look for the Servo-Setup hotspot (slow LED blink) |
| Board's LED blinks fast all the time | Recovery mode: the app failed to start | Run `python3 ota.py crashlog`, fix and `push` again |

## 9. Files

| File | What it is |
| --- | --- |
| [`cad/arm_model_cut_3mm_acrylic.dxf`](../cad/arm_model_cut_3mm_acrylic.dxf) / [`.svg`](../cad/arm_model_cut_3mm_acrylic.svg) | Laser cut files, 1:1 mm, cut lines only, all parts nested on 171 × 285 mm |
| [`drawings/engineering_drawings.pdf`](../drawings/engineering_drawings.pdf) | DWG-01 to DWG-04 and DWG-06 as one A4 PDF |
| [`drawings/DWG-05_fastener_locations.pdf`](../drawings/DWG-05_fastener_locations.pdf) / [`.png`](../drawings/DWG-05_fastener_locations.png) | Fastener locations |
| [`drawings/BOM.md`](../drawings/BOM.md) | Parts list with spare quantities to buy |
| [`drawings/assembly_diagram.png`](../drawings/assembly_diagram.png) / `.pdf` | Exploded view, parts list and layer sections |
| [`firmware/elbow_arm_esp8266/elbow_arm_esp8266.ino`](../firmware/elbow_arm_esp8266/elbow_arm_esp8266.ino) | ESP8266 sketch: knob, demo button and phone control |
| [`firmware/elbow_arm_wifi/`](../firmware/elbow_arm_wifi) | MicroPython Wi-Fi version: admin page with a draggable arm, Wi-Fi setup from a phone, updates over Wi-Fi |
| [`generator/`](../generator) | Python scripts that regenerate the parts, nesting, drawings and diagrams from parameters |

Design and documentation by Sandheep Rajendran. Code under the MIT licence; drawings and documentation under CC BY 4.0. You're free to build, change and share the model; please credit the author.
