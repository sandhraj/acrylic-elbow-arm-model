# wifimgr.py - connect to saved WiFi, or run a setup hotspot + captive portal
# so a phone can choose the network and enter its password.
import network, socket, time, json, binascii, machine, select, gc


def _part(s, sep):
    """str/bytes.partition() - not built into this MicroPython build."""
    i = s.find(sep)
    if i < 0:
        return s, s[:0], s[:0]
    return s[:i], sep, s[i + len(sep):]

CFG = 'wifi.json'
AP_PW = 'servo-setup'
AP_IP = '192.168.4.1'


MAX_NETS = 5


def load():
    """Saved networks, most recently used first: [{'ssid':..., 'pw':...}, ...]."""
    try:
        with open(CFG) as f:
            c = json.load(f)
    except Exception:
        return []
    nets = c.get('nets')
    if nets is None and c.get('ssid'):          # old single-network format
        nets = [{'ssid': c['ssid'], 'pw': c.get('pw', '')}]
    return nets or []


def _write(nets):
    if not nets:
        forget()
        return
    # top-level ssid/pw = most recent network, kept for recovery.py (permanent, reads the old format)
    with open(CFG, 'w') as f:
        json.dump({'ssid': nets[0]['ssid'], 'pw': nets[0]['pw'], 'nets': nets[:MAX_NETS]}, f)


def remember(ssid, pw):
    """Put a network first in the list (adding it if new); keeps the newest MAX_NETS."""
    nets = load()
    if nets and nets[0]['ssid'] == ssid and nets[0]['pw'] == pw:
        return                                   # already first: don't rewrite flash
    _write([{'ssid': ssid, 'pw': pw}] + [n for n in nets if n['ssid'] != ssid])


def forget(ssid=None):
    """Forget one network, or all of them when ssid is None."""
    if ssid is not None:
        _write([n for n in load() if n['ssid'] != ssid])
        return
    import os
    try:
        os.remove(CFG)
    except OSError:
        pass


def saved():
    return [n['ssid'] for n in load()]


def current():
    sta = network.WLAN(network.STA_IF)
    try:
        return sta.config('essid') if sta.isconnected() else None
    except Exception:
        return None


def connect(timeout=15, tick=None):
    """Join the strongest saved network in range. Returns IP string or None.
    Blinks the blue LED fast the whole time it isn't connected yet. Pressing
    FLASH gives up early (same effect as letting it time out) so you don't
    have to wait out the full attempt if you already know it won't connect."""
    nets = load()
    if not nets:
        return None
    network.WLAN(network.AP_IF).active(False)
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    try:
        network.hostname('elbowarm')
    except Exception:
        pass
    led = machine.Pin(2, machine.Pin.OUT)
    btn = machine.Pin(0, machine.Pin.IN, machine.Pin.PULL_UP)
    blink = 0
    seen = {}
    try:
        for n in sta.scan():
            try:
                s = n[0].decode()
            except Exception:
                continue
            seen[s] = max(seen.get(s, -999), n[3])
    except Exception:
        pass
    order = sorted([n for n in nets if n['ssid'] in seen], key=lambda n: -seen[n['ssid']])
    if not order:
        order = nets[:1]                        # none seen (maybe a hidden network): try the newest
    print('WIFI saved %d, in range: %s' % (len(nets), [n['ssid'] for n in order]))
    for n in order:
        sta.disconnect()
        sta.connect(n['ssid'], n['pw'])
        t = time.ticks_ms()
        while not sta.isconnected() and time.ticks_diff(time.ticks_ms(), t) < timeout * 1000:
            if btn.value() == 0:                # FLASH: stop waiting, go straight to setup
                sta.disconnect()
                return None
            blink += 1
            if blink % 5 == 0:                  # fast blink (~5 Hz): toggle every 100 ms
                led.value(not led.value())
            if tick:
                tick()
            time.sleep_ms(20)
        if sta.isconnected():
            remember(n['ssid'], n['pw'])
            return sta.ifconfig()[0]
    sta.disconnect()
    return None


# ---------------------------------------------------------------- portal

def _esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def _unq(s):
    b = s.replace('+', ' ').encode()
    out = bytearray()
    i = 0
    while i < len(b):
        if b[i] == 37 and i + 2 < len(b):
            try:
                out.append(int(b[i + 1:i + 3].decode(), 16))
                i += 3
                continue
            except Exception:
                pass
        out.append(b[i])
        i += 1
    return out.decode()


def _form(body):
    d = {}
    for p in body.split('&'):
        if '=' in p:
            k, v = p.split('=', 1)
            d[_unq(k)] = _unq(v)
    return d


def _scan(sta):
    try:
        nets = sta.scan()
    except Exception:
        return []
    seen = {}
    for n in nets:
        try:
            s = n[0].decode()
        except Exception:
            continue
        if s and (s not in seen or n[3] > seen[s]):
            seen[s] = n[3]
    return sorted(seen.items(), key=lambda x: -x[1])


_CSS = ('<meta name=viewport content="width=device-width,initial-scale=1">'
        '<style>body{font-family:system-ui,sans-serif;max-width:420px;margin:0 auto;'
        'padding:16px;background:#f4f5f7;color:#1c1e21}h1{font-size:1.3em}'
        '.c{background:#fff;border-radius:12px;padding:16px;margin:12px 0;'
        'box-shadow:0 1px 3px #0002}label{display:block;padding:8px 0;'
        'border-bottom:1px solid #eee}input[type=text],input[type=password]{width:100%;'
        'box-sizing:border-box;padding:10px;font-size:1em;margin:6px 0;border:1px solid #ccc;'
        'border-radius:8px}button{width:100%;padding:12px;font-size:1em;border:0;'
        'border-radius:8px;background:#2563eb;color:#fff;margin-top:10px}'
        'small{color:#666}.s{float:right;color:#888}</style>')


def _page_form(nets):
    known = saved()
    rows = ''
    for i, (s, r) in enumerate(nets[:15]):
        bars = 'good' if r > -60 else ('ok' if r > -75 else 'weak')
        rows += ('<label><input type=radio name=ssid value="%s"%s> %s<span class=s>%s</span></label>'
                 % (_esc(s), ' checked' if i == 0 else '', _esc(s), bars))
    return ('<!doctype html><html><head><title>Elbow arm WiFi setup</title>' + _CSS +
            '</head><body><h1>Elbow arm &mdash; WiFi setup</h1>'
            '<form method=post action=/save><div class=c><b>Choose your network</b>' + rows +
            '<label><input type=radio name=ssid value=""> Other (type below)</label>'
            '<input type=text name=other placeholder="Network name (if not listed)"></div>'
            '<div class=c><b>Password</b><input type=password name=pw placeholder="WiFi password">'
            '<button>Connect</button></div></form>'
            '<p><a href="/?rescan=1">Scan again</a></p>'
            '<small>2.4&nbsp;GHz networks only. The board remembers up to 5 networks'
            + (' (saved: ' + ', '.join(_esc(k) for k in known) + ')' if known else '') +
            '.</small></body></html>')


def _page_status():
    return ('<!doctype html><html><head><title>Connecting</title>' + _CSS +
            '</head><body><h1>Connecting&hellip;</h1><div class=c id=m>Trying to join the network.'
            '</div><small>If this page stops updating, reconnect your phone to the '
            '<b>Servo-Setup</b> WiFi and open <b>http://192.168.4.1/</b> again.</small>'
            '<script>function p(){fetch("/status").then(r=>r.json()).then(s=>{var m=document.'
            'getElementById("m");if(s.status=="ok"){m.innerHTML="<b>Connected!</b><br>Your board'
            ' is at:<br><a style=\\"font-size:1.4em\\" href=\\"http://"+s.ip+"/\\">http://"+s.ip+'
            '"/</a><br><br>Note this address. Switch your phone back to your normal WiFi and open '
            'it. The setup hotspot turns off in about 2 minutes."}else if(s.status=="fail"){'
            'm.innerHTML="<b>Could not connect.</b> Check the password.<br><a href=/>Try again</a>"'
            '}else setTimeout(p,1500)}).catch(()=>setTimeout(p,2000))}p()</script></body></html>')


def _dns_reply(q):
    """Answer every A query with our IP; answer other types (e.g. AAAA) with no records."""
    try:
        i = 12
        parts = []
        while q[i]:
            parts.append(q[i + 1:i + 1 + q[i]].decode())
            i += q[i] + 1
        qtype = (q[i + 1] << 8) | q[i + 2]
        qend = i + 5
        head = q[:2] + b'\x81\x80' + q[4:6]
        if qtype == 1:
            return (head + q[4:6] + b'\x00\x00\x00\x00' + q[12:qend] +
                    b'\xc0\x0c\x00\x01\x00\x01\x00\x00\x00\x0a\x00\x04' +
                    bytes(int(x) for x in AP_IP.split('.'))), '.'.join(parts)
        return head + b'\x00\x00\x00\x00\x00\x00' + q[12:qend], '.'.join(parts)
    except Exception:
        return None, None


def _read_req(cl):
    data = b''
    while b'\r\n\r\n' not in data and len(data) < 3000:
        c = cl.recv(512)
        if not c:
            break
        data += c
    head, _, body = _part(data, b'\r\n\r\n')
    lines = head.decode().split('\r\n')
    method, path = lines[0].split(' ')[:2]
    n = 0
    host = ''
    for l in lines[1:]:
        k, _, v = _part(l, ':')
        k = k.strip().lower()
        if k == 'content-length':
            n = int(v.strip())
        elif k == 'host':
            host = v.strip()
    while len(body) < n and len(body) < 1024:
        c = cl.recv(512)
        if not c:
            break
        body += c
    return method, path, host, body.decode()


def _send(cl, body, ctype='text/html'):
    b = body.encode()
    cl.write(('HTTP/1.0 200 OK\r\nContent-Type: %s\r\nContent-Length: %d\r\n'
              'Cache-Control: no-store\r\nConnection: close\r\n\r\n' % (ctype, len(b))).encode())
    cl.write(b)


def _redirect(cl):
    cl.write(('HTTP/1.0 302 Found\r\nLocation: http://%s/\r\nContent-Length: 0\r\n'
              'Cache-Control: no-store\r\nConnection: close\r\n\r\n' % AP_IP).encode())


def portal(tick=None, timeout=None):
    """Run the setup hotspot. Never returns: resets the board when done.
    timeout: seconds before resetting to retry saved WiFi (None = wait forever)."""
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    sta.disconnect()
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    mac = binascii.hexlify(ap.config('mac')).decode()[-4:].upper()
    essid = 'Servo-Setup-' + mac
    ap.config(essid=essid, password=AP_PW, authmode=3)
    ap.ifconfig((AP_IP, '255.255.255.0', AP_IP, AP_IP))
    nets = _scan(sta)
    print('PORTAL ssid=%s pw=%s http://%s/' % (essid, AP_PW, AP_IP))

    dns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    dns.bind(socket.getaddrinfo('0.0.0.0', 53)[0][-1])
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(socket.getaddrinfo('0.0.0.0', 80)[0][-1])
    srv.listen(3)
    pl = select.poll()
    pl.register(dns, select.POLLIN)
    pl.register(srv, select.POLLIN)

    led = machine.Pin(2, machine.Pin.OUT)
    st = {'status': 'idle', 'ip': None}
    seen = set()
    pending = None
    t0 = time.ticks_ms()
    t_conn = t_ok = 0
    blink = 0
    while True:
        for ev in pl.poll(20):
            s = ev[0]
            if s == dns:
                try:
                    data, addr = dns.recvfrom(512)
                    r, qn = _dns_reply(data)
                    if r:
                        dns.sendto(r, addr)
                        if qn not in seen:
                            seen.add(qn)
                            print('PORTAL dns', qn)
                except Exception:
                    pass
            elif s == srv:
                try:
                    cl, ca = srv.accept()
                    print('PORTAL accept', ca[0])
                except Exception as e:
                    print('PORTAL accept err', repr(e))
                    continue
                try:
                    cl.settimeout(4)
                    method, path, host, body = _read_req(cl)
                    p, _, qs = _part(path, '?')
                    print('PORTAL http', method, host, path)
                    if host and host.split(':')[0] != AP_IP:
                        _redirect(cl)       # phone's "is there internet?" checks -> sign-in page
                    elif p == '/status':
                        _send(cl, json.dumps(st), 'application/json')
                    elif p == '/save' and method == 'POST':
                        f = _form(body)
                        ssid = f.get('ssid') or f.get('other', '').strip()
                        if ssid:
                            pending = (ssid, f.get('pw', ''))
                            sta.connect(*pending)
                            st['status'] = 'connecting'
                            t_conn = time.ticks_ms()
                            print('PORTAL connecting to', ssid)
                        _send(cl, _page_status())
                    elif st['status'] in ('connecting', 'ok'):
                        _send(cl, _page_status())
                    else:
                        if 'rescan=1' in qs:
                            nets = _scan(sta)
                        _send(cl, _page_form(nets))
                except Exception as e:
                    print('PORTAL req err', repr(e))
                try:
                    cl.close()
                except Exception:
                    pass
                gc.collect()
        if tick:
            tick()
        now = time.ticks_ms()
        blink += 1
        if blink >= 25:          # slow blink = setup mode
            blink = 0
            led.value(not led.value())
        if st['status'] == 'connecting':
            if sta.isconnected():
                remember(*pending)              # saved only once it has really connected
                st['status'] = 'ok'
                st['ip'] = sta.ifconfig()[0]
                t_ok = now
                print('PORTAL connected ip=%s' % st['ip'])
            elif time.ticks_diff(now, t_conn) > 25000:
                st['status'] = 'fail'
                sta.disconnect()
                print('PORTAL connect failed')
        elif st['status'] == 'fail' and time.ticks_diff(now, t_conn) > 60000:
            st['status'] = 'idle'
        if st['status'] == 'ok' and time.ticks_diff(now, t_ok) > 120000:
            machine.reset()
        if timeout and st['status'] == 'idle' and time.ticks_diff(now, t0) > timeout * 1000:
            machine.reset()
