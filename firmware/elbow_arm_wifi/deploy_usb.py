#!/usr/bin/env python3
"""ONE-TIME install over USB (115200 baud). After this, use ota.py over WiFi."""
import sys, os, time, base64, serial, secrets
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ota

PORT = sys.argv[1] if len(sys.argv) > 1 else '/dev/ttyUSB0'
p = serial.Serial(PORT, 115200, timeout=0.5)

def raw(code, wait=10):
    p.write(code.encode() + b'\x04')
    out = b''; t = time.time()
    while time.time() - t < wait:
        out += p.read(4096)
        if out.count(b'\x04') >= 2:
            break
    if b'Traceback' in out:
        raise SystemExit(out.decode(errors='replace'))
    return out

p.dtr = False; p.rts = True; time.sleep(0.1); p.rts = False
time.sleep(4); p.read(20000)
p.write(b'\r\x03\x03'); time.sleep(0.5); p.read(5000)
p.write(b'\x01'); time.sleep(0.5); p.read(5000)

if not os.path.exists(ota.TOKEN_F):
    open(ota.TOKEN_F, 'w').write(secrets.token_hex(16))
    os.chmod(ota.TOKEN_F, 0o600)
files = [ota.build(f) for f in ['main.py', 'recovery.py'] + ota.APP_FILES]
files += [('token.txt', ota.token().encode()),
          ('config.json', b'{"pmin": 759, "pmax": 2092, "range": 126}'),
          ('version.txt', time.strftime('%Y-%m-%d %H:%M').encode())]
raw("import os\nfor f in ('pot_servo_main.py',):\n try: os.remove(f)\n except: pass\n"
    "try: os.mkdir('www')\nexcept: pass")
for name, data in files:
    raw("import os\nfor f in (%r,):\n try: os.remove(f)\n except: pass\n_f=open(%r,'wb')" % (
        name[:-4] + '.py' if name.endswith('.mpy') else '_none_', name))
    for i in range(0, len(data), 768):
        raw("_f.write(__import__('binascii').a2b_base64(%r))" % base64.b64encode(data[i:i + 768]).decode())
    raw("_f.close()\nprint(os.stat(%r)[6])" % name)
    print('wrote %-16s %6d bytes' % (name, len(data)))
p.write(b'\x02')
print('done. reset the board to start.')
