#!/usr/bin/env python3
"""Update the elbow arm board over WiFi.

  ota.py status                    show board state
  ota.py push [FILES...]           compile + upload files, then reboot
                                   (no FILES = whole app: web, app, wifimgr, www/index.html)
  ota.py ls | get FILE | rm FILE | reboot | crashlog | wifi-forget
Options: --host IP (saved after first use), --no-reboot, --force (allow protected files)
"""
import sys, os, json, hashlib, subprocess, time, urllib.request, urllib.error, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, 'board')
TOKEN_F = os.path.join(HERE, '.ota_token')
HOST_F = os.path.join(HERE, 'board_host.txt')
def _find_mpy_cross():
    import shutil
    for c in (os.environ.get('MPY_CROSS'), os.path.join(HERE, '.venv', 'bin', 'mpy-cross'),
              shutil.which('mpy-cross'), os.path.expanduser('~/esp8266-tools/venv/bin/mpy-cross')):
        if c and os.path.exists(c):
            return c
    raise SystemExit('mpy-cross not found: pip install -r requirements.txt (version 1.24.1)')


MPY_CROSS = None
APP_FILES = ['wifimgr.py', 'app.py', 'web.py', 'www/index.html']
PROTECTED = ('main.py', 'recovery.py', 'recovery.mpy', 'token.txt')
NO_COMPILE = ('main.py', 'boot.py')


def token():
    return open(TOKEN_F).read().strip()


def req(host, path, data=None, headers=None, timeout=15, raw=False):
    h = {'X-Token': token()}
    h.update(headers or {})
    r = urllib.request.Request('http://%s%s' % (host, path), data=data, headers=h,
                               method='POST' if data is not None else 'GET')
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        body = e.read()
        raise SystemExit('board said %s: %s' % (e.code, body.decode(errors='replace')))
    return body if raw else json.loads(body)


def build(rel):
    """Return (remote_name, bytes) for a board/ file, compiling .py to .mpy."""
    src = os.path.join(BOARD, rel)
    if rel.endswith('.py') and os.path.basename(rel) not in NO_COMPILE:
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, 'o.mpy')
            p = subprocess.run([MPY_CROSS or _find_mpy_cross(), '-march=xtensa', '-o', out, src],
                               capture_output=True, text=True)
            if p.returncode:
                raise SystemExit('compile error in %s:\n%s' % (rel, p.stderr))
            return rel[:-3] + '.mpy', open(out, 'rb').read()
    return rel, open(src, 'rb').read()


def wait_up(host, secs=60):
    t = time.time()
    while time.time() - t < secs:
        try:
            return req(host, '/api/state', timeout=3)
        except (OSError, SystemExit, ValueError):
            time.sleep(2)
    return None


def main():
    a = sys.argv[1:]
    def flag(f):
        if f in a:
            a.remove(f)
            return True
        return False
    host = None
    if '--host' in a:
        i = a.index('--host'); host = a[i + 1]; del a[i:i + 2]
        open(HOST_F, 'w').write(host)
    host = host or (open(HOST_F).read().strip() if os.path.exists(HOST_F) else None)
    if not host:
        raise SystemExit('no board address yet: use --host IP')
    force, noreboot = flag('--force'), flag('--no-reboot')
    cmd = a.pop(0) if a else 'status'

    if cmd == 'status':
        print(json.dumps(req(host, '/api/state'), indent=1))
    elif cmd == 'ls':
        r = req(host, '/ota/ls')
        for n, s in sorted(r['files']):
            print('%7d  %s' % (s, n))
        print('free: %d KB' % (r['free'] // 1024))
    elif cmd == 'get':
        sys.stdout.buffer.write(req(host, '/ota/get?file=' + a[0], raw=True))
    elif cmd == 'crashlog':
        sys.stdout.buffer.write(req(host, '/ota/get?file=crash.txt', raw=True))
    elif cmd == 'rm':
        print(req(host, '/ota/rm?file=%s%s' % (a[0], '&force=1' if force else '')))
    elif cmd == 'reboot':
        print(req(host, '/ota/reboot'))
    elif cmd == 'wifi-forget':
        print(req(host, '/ota/wifi-forget'))
    elif cmd == 'push':
        files = a or APP_FILES
        builds = [build(f) for f in files]          # compile everything before touching the board
        for name, _ in builds:
            if name in PROTECTED and not force:
                raise SystemExit('%s is protected (permanent loader). Use --force only if you '
                                 'are sure: a broken one cannot be fixed over WiFi.' % name)
        on_board = {n for n, _ in req(host, '/ota/ls')['files']}
        stamp = time.strftime('%Y-%m-%d %H:%M')
        builds.append(('version.txt', stamp.encode()))
        for name, data in builds:
            sha = hashlib.sha256(data).hexdigest()
            r = req(host, '/ota/upload?file=%s%s' % (name, '&force=1' if force else ''), data,
                    {'X-SHA256': sha, 'Content-Type': 'application/octet-stream'}, timeout=60)
            print('uploaded %-16s %6d bytes  sha256 ok' % (name, r['size']))
            if name.endswith('.mpy') and name[:-4] + '.py' in on_board:
                req(host, '/ota/rm?file=' + name[:-4] + '.py')
                print('removed  %s (replaced by .mpy)' % (name[:-4] + '.py'))
        if noreboot:
            return
        req(host, '/ota/reboot')
        print('rebooting...', end='', flush=True)
        time.sleep(4)
        s = wait_up(host)
        if not s:
            raise SystemExit('\nboard did not come back. Check http://%s/ or the setup hotspot.' % host)
        if s.get('mode') == 'RECOVERY':
            print('\nAPP FAILED TO START - board is in recovery mode. Crash log:\n' + s.get('crash', ''))
            print('Fix the code and run push again.')
            sys.exit(1)
        print(' up. firmware %s, mode %s' % (s['ver'], s['mode']))
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
