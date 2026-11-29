# recovery.py - PERMANENT, self-contained WiFi update server.
# Used only if the main app fails to start. Never updated over WiFi.
# Same /ota/* API as web.py, so ota.py works in both modes.
import network, socket, time, json, os, machine, hashlib, binascii, gc


def _part(s, sep):
    """str/bytes.partition() - not built into this MicroPython build."""
    i = s.find(sep)
    if i < 0:
        return s, s[:0], s[:0]
    return s[:i], sep, s[i + len(sep):]

PROTECTED = ('main.py', 'recovery.py', 'recovery.mpy', 'token.txt')
AP_PW = 'servo-setup'


def _wifi():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    try:
        c = json.load(open('wifi.json'))
        if not sta.isconnected():
            sta.connect(c['ssid'], c['pw'])
        t = time.ticks_ms()
        while not sta.isconnected() and time.ticks_diff(time.ticks_ms(), t) < 30000:
            time.sleep_ms(200)
    except Exception:
        pass
    if sta.isconnected():
        network.WLAN(network.AP_IF).active(False)
        return sta.ifconfig()[0]
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    mac = binascii.hexlify(ap.config('mac')).decode()[-4:].upper()
    ap.config(essid='Servo-Recovery-' + mac, password=AP_PW, authmode=3)
    return ap.ifconfig()[0]


def _send(cl, code, body, ctype='application/json'):
    if not isinstance(body, (bytes, str)):
        body = json.dumps(body)
    if isinstance(body, str):
        body = body.encode()
    cl.write(('HTTP/1.0 %d OK\r\nContent-Type: %s\r\nContent-Length: %d\r\n'
              'Connection: close\r\n\r\n' % (code, ctype, len(body))).encode())
    cl.write(body)


def _q(qs):
    d = {}
    for p in qs.split('&'):
        if '=' in p:
            k, v = p.split('=', 1)
            d[k] = v.replace('%2F', '/').replace('%2f', '/')
    return d


def _mkdirs(name):
    parts = name.split('/')[:-1]
    path = ''
    for p in parts:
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


def _handle(cl, tok):
    data = b''
    while b'\r\n\r\n' not in data and len(data) < 4096:
        c = cl.recv(512)
        if not c:
            break
        data += c
    head, _, body = _part(data, b'\r\n\r\n')
    lines = head.decode().split('\r\n')
    method, path = lines[0].split(' ')[:2]
    h = {}
    for l in lines[1:]:
        k, _, v = _part(l, ':')
        h[k.strip().lower()] = v.strip()
    path, _, qs = _part(path, '?')
    q = _q(qs)
    if path == '/' or path == '/api/state':
        try:
            crash = open('crash.txt').read()
        except Exception:
            crash = ''
        _send(cl, 200, {'mode': 'RECOVERY', 'crash': crash, 'heap': gc.mem_free()})
        return
    if not path.startswith('/ota/'):
        _send(cl, 404, {'err': 'recovery mode'})
        return
    if h.get('x-token') != tok:
        _send(cl, 401, {'err': 'bad token'})
        return
    name = q.get('file', '')
    if path == '/ota/ls':
        _send(cl, 200, {'files': _ls(), 'free': os.statvfs('/')[0] * os.statvfs('/')[3]})
    elif path == '/ota/get':
        try:
            _send(cl, 200, open(name, 'rb').read(), 'application/octet-stream')
        except Exception:
            _send(cl, 404, {'err': 'no file'})
    elif path == '/ota/rm':
        if name in PROTECTED and q.get('force') != '1':
            _send(cl, 403, {'err': 'protected'})
            return
        try:
            os.remove(name)
            _send(cl, 200, {'ok': True})
        except Exception:
            _send(cl, 404, {'err': 'no file'})
    elif path == '/ota/upload' and method == 'POST':
        if not name or '..' in name or name.startswith('/'):
            _send(cl, 400, {'err': 'bad name'})
            return
        if name in PROTECTED and q.get('force') != '1':
            _send(cl, 403, {'err': 'protected'})
            return
        n = int(h.get('content-length', '0'))
        _mkdirs(name)
        sha = hashlib.sha256()
        tmp = name + '.tmp'
        left = n
        with open(tmp, 'wb') as f:
            if body:
                f.write(body)
                sha.update(body)
                left -= len(body)
            while left > 0:
                c = cl.recv(min(512, left))
                if not c:
                    break
                f.write(c)
                sha.update(c)
                left -= len(c)
        dig = binascii.hexlify(sha.digest()).decode()
        if left or (h.get('x-sha256') and h['x-sha256'] != dig):
            os.remove(tmp)
            _send(cl, 400, {'err': 'incomplete or bad checksum'})
            return
        try:
            os.remove(name)
        except OSError:
            pass
        os.rename(tmp, name)
        _send(cl, 200, {'ok': True, 'file': name, 'size': n, 'sha256': dig})
    elif path == '/ota/reboot':
        _send(cl, 200, {'ok': True})
        cl.close()
        time.sleep_ms(300)
        machine.reset()
    else:
        _send(cl, 404, {'err': 'unknown'})


def run():
    tok = open('token.txt').read().strip()
    ip = _wifi()
    print('RECOVERY http://%s/' % ip)
    led = machine.Pin(2, machine.Pin.OUT)
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(socket.getaddrinfo('0.0.0.0', 80)[0][-1])
    srv.listen(2)
    srv.settimeout(0.25)
    while True:
        led.value(not led.value())   # fast blink = recovery mode
        try:
            cl, _ = srv.accept()
        except OSError:
            continue
        try:
            cl.settimeout(5)
            _handle(cl, tok)
        except Exception as e:
            print('req err', e)
        try:
            cl.close()
        except Exception:
            pass
        gc.collect()
