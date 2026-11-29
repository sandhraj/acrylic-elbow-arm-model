# app.py - motorised elbow model: servo at the shoulder drives the forearm 1:1
# through the cord parallelogram. pos 0.0 = arm straight, 1.0 = fully bent.
# Wiring (this build): servo signal D2/GPIO4 via 220 ohm, servo + from external 5 V
# with 470 uF cap, common GND; 10k knob across 3V3/GND, wiper on A0.
import json, time, math
from machine import Pin, PWM, ADC

CFG = 'config.json'
# pmin = pulse with the arm straight (knob fully down), pmax = fully bent (knob fully up),
# range = elbow travel in degrees between them (for the on-screen drawing)
cfg = {'pmin': 759, 'pmax': 2092, 'range': 126}
try:
    with open(CFG) as f:
        cfg.update(json.load(f))
except Exception:
    pass

HARD_MIN, HARD_MAX = 500, 2500   # never send pulses outside this, even when calibrating
ADC_MIN, ADC_MAX = 10, 1020      # knob readings treated as fully down / up
TAKEBACK = 40                    # knob must move this much to take control back
SLEW = 1 / 40                    # web moves glide: max change per 20 ms tick (~0.8 s full travel)
CURL_MS, REST_BENT_MS, REST_STRAIGHT_MS = 1400, 600, 800   # demo timings (as in the Arduino sketch)

_adc = ADC(0)
_pwm = PWM(Pin(4), freq=50, duty=0)

# mode: pot | web | demo | cal ; phase (demo): flex, hold_bent, extend, hold_straight
S = {'mode': 'pot', 'pos': 0.0, 'target': 0.0, 'pot': 0, 'pulse': 0, 'phase': '',
     'err': None, 'lag': 0, 'slow': 0}
_f = None
_duty = -1
_webpot = 0
_last_t = 0
_demo = {'t0': 0, 'from': 0.0, 'to': 1.0, 'dur': CURL_MS}


def _read():
    return sum(_adc.read() for _ in range(8)) >> 3


def _potpos(raw):
    r = min(max(raw, ADC_MIN), ADC_MAX)
    return (r - ADC_MIN) / (ADC_MAX - ADC_MIN)


def _apply_us(p):
    global _duty
    p = min(max(p, HARD_MIN), HARD_MAX)
    d = int(p * 1024 / 20000 + 0.5)
    if d != _duty:
        _pwm.duty(d)
        _duty = d
    S['pulse'] = int(p)


def _apply(pos):
    _apply_us(cfg['pmin'] + (cfg['pmax'] - cfg['pmin']) * pos)
    S['pos'] = pos


def _take(mode):
    global _webpot
    if S['mode'] == 'pot':
        _webpot = S['pot']
    S['mode'] = mode


def _demo_start(phase, now):
    to = 1.0 if phase == 'flex' else 0.0
    _demo.update(t0=now, to=to, dur=max(300, int(CURL_MS * abs(to - S['pos']))))
    _demo['from'] = S['pos']
    S['phase'] = phase


def _demo_step(now):
    el = time.ticks_diff(now, _demo['t0'])
    ph = S['phase']
    if ph in ('flex', 'extend'):
        t = min(el / _demo['dur'], 1.0)
        e = 0.5 - 0.5 * math.cos(t * math.pi)          # ease in and out, like a muscle
        _apply(_demo['from'] + (_demo['to'] - _demo['from']) * e)
        if t >= 1.0:
            S['phase'] = 'hold_bent' if ph == 'flex' else 'hold_straight'
            _demo['t0'] = now
    elif ph == 'hold_bent' and el >= REST_BENT_MS:
        _demo_start('extend', now)
    elif ph == 'hold_straight' and el >= REST_STRAIGHT_MS:
        _demo_start('flex', now)


def tick():
    """Called every 20 ms from a timer."""
    global _f, _last_t
    now = time.ticks_ms()
    if _last_t:
        g = time.ticks_diff(now, _last_t)
        if g > S['lag']:
            S['lag'] = g
        if g > 40:
            S['slow'] += 1
    _last_t = now
    raw = _read()
    S['pot'] = raw
    m = S['mode']
    if m != 'pot' and abs(raw - _webpot) > TAKEBACK:
        S['mode'] = m = 'pot'
        S['phase'] = ''
    if m == 'pot':
        t = _potpos(raw)
        _f = t if _f is None else _f + (t - _f) * 0.3
        if S['pulse'] == 0 or abs(_f - S['pos']) >= 1 / 180:
            _apply(_f)
        S['target'] = S['pos']
    elif m == 'web':
        d = S['target'] - S['pos']
        if d:
            _apply(S['target'] if abs(d) <= SLEW else S['pos'] + (SLEW if d > 0 else -SLEW))
    elif m == 'demo':
        _demo_step(now)
        S['target'] = S['pos']
    # 'cal': hold the jogged pulse


def set_pos(pos):
    pos = min(max(float(pos), 0.0), 1.0)
    _take('web')
    S['phase'] = ''
    S['target'] = pos


def set_mode(m):
    global _f
    if m == 'pot':
        S['mode'] = 'pot'
        S['phase'] = ''
        _f = None
    elif m == 'demo':
        _take('demo')
        _demo_start('flex' if S['pos'] < 0.5 else 'extend', time.ticks_ms())
    elif m == 'stop':                       # stop demo, hold where it is
        _take('web')
        S['phase'] = ''
        S['target'] = S['pos']


def jog(us):
    """Calibration: move the servo to a raw pulse width and hold it."""
    _take('cal')
    S['phase'] = ''
    _apply_us(int(us))


def save_cal(pmin, pmax, rng):
    pmin, pmax, rng = int(pmin), int(pmax), int(rng)
    if not (HARD_MIN <= pmin <= HARD_MAX and HARD_MIN <= pmax <= HARD_MAX):
        raise ValueError('pulse must be %d-%d us' % (HARD_MIN, HARD_MAX))
    if abs(pmax - pmin) < 200:
        raise ValueError('straight and bent must be at least 200 us apart')
    if not 20 <= rng <= 180:
        raise ValueError('range must be 20-180 degrees')
    cfg.update(pmin=pmin, pmax=pmax, range=rng)
    with open(CFG, 'w') as f:
        json.dump(cfg, f)
    set_mode('pot')
