# Elbow arm: WiFi admin firmware (MicroPython)

An alternative to the Arduino sketch in [`../elbow_arm_esp8266`](../elbow_arm_esp8266). The board joins your home WiFi and serves an admin page. The page shows the arm, its muscles and its angle live, and you drag the forearm on screen to move the real arm. After a one-time USB install, all updates go over WiFi.

## Wiring (this build)

This build is wired as in [DWG-06](../../drawings/DWG-06_wiring_wifi.png), which differs from DWG-04 and the Arduino sketch:

| From | To | Notes |
|---|---|---|
| Servo signal (yellow) | **D2 (GPIO4)** through a **220 Ω** resistor | The resistor protects the pin; the servo still sees 3.3 V pulses |
| Servo + (red) | **External 5 V supply** | Not the board's VIN/VV |
| Servo − (brown) | Supply GND **and** board GND | The shared ground is required |
| 470 µF capacitor | Across the servo's 5 V and GND, close to the servo | + leg to 5 V |
| Knob (10 kΩ pot) outer legs | 3V3 and GND | Knob fully down = arm straight |
| Knob wiper (middle) | A0 | This board has the A0 divider, so 0–3.3 V reads about 7–1024 |
| Blue LED | GPIO2 (on the board) | Status light, see below |
| FLASH button | GPIO0 (on the board) | Opens WiFi setup, see below |

- **No demo button is wired.** The biceps-curl demo is started from the admin page.
- **USB:** don't feed the external 5 V into the board's VV pin while USB is plugged in. That would push 5 V back into the computer.
- **Board:** this ESP8266 board has an onboard FT232R USB chip (likely a clone), and it is only reliable at **115200 baud**. Use that for any USB work.

## Calibration

| Setting (`config.json`) | Value | Meaning |
|---|---|---|
| `pmin` | 759 µs | Arm straight (knob fully down) |
| `pmax` | 2092 µs | Arm fully bent (knob fully up) |
| `range` | 126° | Elbow travel between them, used for the on-screen drawing |

These limits were set by hand on the real arm. They agree with the Arduino sketch's `REST_DEG` = 25 and 130° of travel, which put straight at about 764 µs and bent at about 2136 µs. You can change them from the **Calibration** section of the admin page: **Go** moves the real arm to the value so you can check it, and **Save calibration** writes it to `config.json` on the board. The board never sends pulses outside 500–2500 µs.

## Using it

- **Admin page:** `http://<board address>/`. The board prints its address during WiFi setup and also uses the hostname `elbowarm`.
- **Moving the arm:** drag the forearm on the drawing or use the slider. The arm glides to the new position at a steady speed. The drawing shows the biceps (red) or triceps (blue) cord thickening while that muscle pulls.
- **Presets and demo:** **Straight**, **Half**, **Bent** and **Start biceps curls**. The curls use the same timing as the Arduino sketch: 1.4 s eased curls with 0.6 s and 0.8 s rests.
- **The knob always wins:** turning it takes control back from the page. **Back to knob** does the same.
- **Status panel:** knob position, servo pulse, servo timing, WiFi signal, uptime, free memory and firmware version.
- **WiFi & board section:** the saved networks (up to 5) with a **Forget** button each, **Add a WiFi network** (opens the setup hotspot and keeps the saved networks), and restart.

## WiFi setup

The board remembers up to **5 networks**, newest first; adding a sixth drops the oldest. At power-up it scans and joins the strongest saved network in range, trying the next one if that fails. With none saved or none in range, it starts a hotspot:

- **Network:** `Servo-Setup-XXXX`
- **Password:** `servo-setup`
- **Page:** `http://192.168.4.1/`

Your phone shows a sign-in page where you pick your network and type its password. The network is saved only after the board has really connected, and the page then shows the board's address on that network.

- **At a new location,** this happens by itself. After setting up once, the board joins that network automatically next time.
- **If no saved network is in range** (or one is just temporarily down), the board retries every 5 minutes while the hotspot sits unused. The knob keeps working the whole time.
- **To use the admin page,** your phone must be on the **same WiFi network as the board**. The setup hotspot is only for setup.
- **Networks that need a username or a login page** (common at schools) can't be used. Use a phone hotspot (2.4 GHz) instead.

`wifi.json` on the board keeps the newest network in its old top-level `ssid`/`pw` fields as well as the `nets` list, so the permanent `recovery.py` can still connect.

To open setup by hand, power the board on and **hold FLASH while the blue LED blinks fast** (the first 3 seconds). Don't hold FLASH while plugging the board in: that enters the chip's bootloader instead.

| LED | Meaning |
|---|---|
| Fast blink for 3 s after power-up | Press FLASH now to open WiFi setup |
| Slow blink | WiFi setup hotspot is running |
| Fast blink continuously | Recovery mode (the app failed to start) |
| Off | Running normally |

## Updating over WiFi

```bash
pip install -r requirements.txt          # mpy-cross must be 1.24.1 to match the board
python3 ota.py --host <board-ip> status  # first time only: saves the address
python3 ota.py push                      # app.py, web.py, wifimgr.py, www/index.html
python3 ota.py push www/index.html       # or just the files you changed
```

`push` works in this order:

1. Compiles every `.py` file to `.mpy` before touching the board, so a syntax error stops it early.
2. Uploads each file with a SHA-256 check.
3. Restarts the board and waits for it to come back.
4. Tells you if the app failed to start.

**Other commands:** `ls`, `get FILE`, `rm FILE`, `reboot`, `crashlog`, `wifi-forget` (forgets all saved networks).

Update commands need the token in `.ota_token`. It's created on first install and is **not** committed, and neither is `board_host.txt`.

**Safety net:** `main.py`, `recovery.py` and `token.txt` are permanent. `ota.py` refuses to overwrite them, and the board refuses too. If the app crashes on start, `main.py` runs `recovery.py`: a minimal server with the same update commands. You fix the code and `push` again, and USB is never needed.

## Files

| File | What it does |
|---|---|
| `board/main.py` | Permanent loader: runs `web.py`, or `recovery.py` if that fails |
| `board/recovery.py` | Permanent fallback update server |
| `board/web.py` | Admin web app and update endpoints; drives the servo from a 20 ms timer so web traffic can't stall it |
| `board/app.py` | Arm logic: knob, web glide, biceps-curl demo, calibration |
| `board/wifimgr.py` | WiFi connect and the setup hotspot (captive portal) |
| `board/www/index.html` | The admin page |
| `ota.py` | WiFi update tool |
| `deploy_usb.py` | One-time USB install (115200 baud) onto MicroPython 1.24.1 |

## First install on a new board (USB, once)

1. Flash MicroPython (ESP8266_GENERIC v1.24.1) with esptool at `--baud 115200`.
2. Run `python3 deploy_usb.py /dev/ttyUSB0`.
3. Reset the board and set up WiFi from your phone. Every update after that goes over WiFi.

**Note:** this MicroPython build has no `str.partition()` or `bytes.partition()`. The code uses a small `_part()` helper instead.
