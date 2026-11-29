# web.py - elbow arm admin web app + over-the-air update server.
import asyncio, gc, json, os, time, machine, network, hashlib, binascii
from machine import Pin
import app, wifimgr


def _part(s, sep):
    """str/bytes.partition() - not built into this MicroPython build."""
    i = s.find(sep)
    if i < 0:
        return s, s[:0], s[:0]
    return s[:i], sep, s[i + len(sep):]

PROTECTED = ('main.py', 'recovery.py', 'recovery.mpy', 'token.txt')
TOKEN = open('token.txt').read().strip()
_t0 = time.ticks_ms()


def _ver():
    try:
        return open('version.txt').read().strip()
    except Exception:
        return '?'


VER = _ver()


def _q(qs):
    d = {}
    for p in qs.split('&'):
        if '=' in p:
            k, v = p.split('=', 1)
            d[k] = wifimgr._unq(v)
    return d


def _mkdirs(name):
    path = ''
    for p in name.split('/')[:-1]:
        path = path + '/' + p if path else p
        try:
            os.mkdir(path)
        except OSError:
            pass


def _ls(d=''):
    out = []
    for e in os.ilistdir(d or '/'):
        n = (d + '/' + e[0]) if d else e[0]
        if e[1] == 0x4000:
            out += _ls(n)
        else:
            out.append([n, os.stat(n)[6]])
    return out


def _state():
    sta = network.WLAN(network.STA_IF)
    s = dict(app.S)
    try:
        rssi = sta.status('rssi')
    except Exception:
        rssi = None
    s.update(wifi=wifimgr.current(), pmin=app.cfg['pmin'], pmax=app.cfg['pmax'], range=app.cfg['range'], ip=sta.ifconfig()[0], rssi=rssi,
             up=time.ticks_diff(time.ticks_ms(), _t0) // 1000, heap=gc.mem_free(), ver=VER)
    app.S['lag'] = 0
    return s


async def _send(w, code, body, ctype='application/json'):
    if not isinstance(body, (bytes, str)):
        body = json.dumps(body)
    if isinstance(body, str):
        body = body.encode()
    w.write(('HTTP/1.0 %d OK\r\nContent-Type: %s\r\nContent-Length: %d\r\n'
             'Cache-Control: no-store\r\nConnection: close\r\n\r\n'
             % (code, ctype, len(body))).encode())
    w.write(body)
    await w.drain()


async def _send_file(w, name, ctype):
    try:
        size = os.stat(name)[6]
    except OSError:
        await _send(w, 404, {'err': 'not found'})
        return
    w.write(('HTTP/1.0 200 OK\r\nContent-Type: %s\r\nContent-Length: %d\r\n'
             'Cache-Control: no-cache\r\nConnection: close\r\n\r\n' % (ctype, size)).encode())
    buf = bytearray(512)
    with open(name, 'rb') as f:
        while True:
            n = f.readinto(buf)
            if not n:
                break
            w.write(buf[:n])
            await w.drain()


async def _upload(r, w, q, h):
    name = q.get('file', '')
    if not name or '..' in name or name.startswith('/'):
        return await _send(w, 400, {'err': 'bad name'})
    if name in PROTECTED and q.get('force') != '1':
        return await _send(w, 403, {'err': 'protected file'})
    n = int(h.get('content-length', '0'))
    _mkdirs(name)
    sha = hashlib.sha256()
    tmp = name + '.tmp'
    left = n
    with open(tmp, 'wb') as f:
        while left > 0:
            c = await r.read(min(512, left))
            if not c:
                break
            f.write(c)
            sha.update(c)
            left -= len(c)
    dig = binascii.hexlify(sha.digest()).decode()
    if left or (h.get('x-sha256') and h['x-sha256'] != dig):
        os.remove(tmp)
        return await _send(w, 400, {'err': 'incomplete or bad checksum'})
    try:
        os.remove(name)
    except OSError:
        pass
    os.rename(tmp, name)
    await _send(w, 200, {'ok': True, 'file': name, 'size': n, 'sha256': dig})


async def _reboot_soon():
    await asyncio.sleep_ms(500)
    machine.reset()


async def _handle(r, w):
    try:
        line = await r.readline()
        if not line:
            return
        method, path, _ = line.decode().split(' ', 2)
        h = {}
        while True:
            l = await r.readline()
            if l in (b'\r\n', b'\n', b''):
                break
            k, _, v = _part(l.decode(), ':')
            h[k.strip().lower()] = v.strip()
        path, _, qs = _part(path, '?')
        q = _q(qs)

        if path == '/' or path == '/index.html':
            await _send_file(w, 'www/index.html', 'text/html')
        elif path == '/api/state':
            await _send(w, 200, _state())
        elif path == '/api/set':
            app.set_pos(q.get('pos', '0'))
            await _send(w, 200, _state())
        elif path == '/api/mode':
            app.set_mode(q.get('m', 'pot'))
            await _send(w, 200, _state())
        elif path == '/api/jog':
            app.jog(q.get('us', '0'))
            await _send(w, 200, _state())
        elif path == '/api/cal':
            try:
                app.save_cal(q['pmin'], q['pmax'], q['range'])
                await _send(w, 200, _state())
            except Exception as e:
                await _send(w, 400, {'err': str(e)})
        elif path == '/api/reboot' and method == 'POST':
            await _send(w, 200, {'ok': True})
            asyncio.create_task(_reboot_soon())
        elif path == '/api/wifi':
            await _send(w, 200, {'saved': wifimgr.saved(), 'current': wifimgr.current(),
                                 'max': wifimgr.MAX_NETS})
        elif path == '/api/wifi-forget' and method == 'POST':
            wifimgr.forget(q.get('ssid', ''))
            await _send(w, 200, {'saved': wifimgr.saved(), 'current': wifimgr.current(),
                                 'max': wifimgr.MAX_NETS})
        elif path == '/api/wifi-setup' and method == 'POST':
            # open the setup hotspot after a restart, keeping the saved networks
            with open('setup.flag', 'w') as f:
                f.write('1')
            await _send(w, 200, {'ok': True})
            asyncio.create_task(_reboot_soon())
        elif path.startswith('/ota/'):
            if h.get('x-token') != TOKEN:
                return await _send(w, 401, {'err': 'bad token'})
            name = q.get('file', '')
            if path == '/ota/upload' and method == 'POST':
                await _upload(r, w, q, h)
            elif path == '/ota/ls':
                st = os.statvfs('/')
                await _send(w, 200, {'files': _ls(), 'free': st[0] * st[3]})
            elif path == '/ota/get':
                await _send_file(w, name, 'application/octet-stream')
            elif path == '/ota/rm':
                if name in PROTECTED and q.get('force') != '1':
                    return await _send(w, 403, {'err': 'protected file'})
                try:
                    os.remove(name)
                    await _send(w, 200, {'ok': True})
                except OSError:
                    await _send(w, 404, {'err': 'no such file'})
            elif path == '/ota/reboot':
                await _send(w, 200, {'ok': True})
                asyncio.create_task(_reboot_soon())
            elif path == '/ota/wifi-forget':
                wifimgr.forget()
                await _send(w, 200, {'ok': True, 'note': 'rebooting into WiFi setup'})
                asyncio.create_task(_reboot_soon())
            else:
                await _send(w, 404, {'err': 'unknown'})
        else:
            await _send(w, 404, {'err': 'not found'})
    except Exception as e:
        print('req err', repr(e))
    finally:
        try:
            w.close()
            await w.wait_closed()
        except Exception:
            pass


def _servo_tick(_t):
    try:
        app.tick()
    except Exception as e:
        app.S['err'] = repr(e)


async def _main():
    # Servo runs from a timer so web requests can't delay it.
    global _tim
    _tim = machine.Timer(-1)
    _tim.init(period=20, mode=machine.Timer.PERIODIC, callback=_servo_tick)
    await asyncio.start_server(_handle, '0.0.0.0', 80, backlog=4)
    while True:
        await asyncio.sleep(3600)


def _setup_button():
    """Hold the FLASH button during the 3 s fast blink after power-up to
    open WiFi setup. (Don't hold it while plugging in: that enters bootloader.)"""
    led = Pin(2, Pin.OUT)
    btn = Pin(0, Pin.IN, Pin.PULL_UP)
    pressed = False
    for i in range(30):
        led.value(i % 2)
        app.tick()
        if btn.value() == 0:
            pressed = True
            break
        time.sleep_ms(100)
    led.value(1)   # LED off (active low)
    return pressed


def run():
    app.tick()
    asked = False
    try:
        os.remove('setup.flag')          # "Add a WiFi network" on the admin page
        asked = True
    except OSError:
        pass
    if _setup_button():
        print('setup button pressed')
        asked = True
    if asked:
        # back to the saved networks after 5 idle minutes, if there are any
        wifimgr.portal(app.tick, timeout=300 if wifimgr.load() else None)
    ip = wifimgr.connect(20, app.tick)
    if not ip:
        # No saved WiFi -> wait in setup forever. Saved but unreachable -> retry every 5 min.
        wifimgr.portal(app.tick, timeout=300 if wifimgr.load() else None)
    print('READY http://%s/ ver=%s' % (ip, VER))
    gc.collect()
    gc.threshold(gc.mem_free() // 4 + gc.mem_alloc())   # smaller, quicker automatic collections
    asyncio.run(_main())
