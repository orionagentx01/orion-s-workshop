import math, random

SR = 8000
FLOOR = 0.004

def env(t, attack=0.012, decay=1.35):
    if t < 0:
        return 0.0
    a = min(1.0, t / attack)
    return a * math.exp(-decay * t)

def render(mode):
    n = int(14.0 * SR)
    buf = [0.0] * n
    starts = [0.5, 3.0, 5.5]
    pitches = [440.0, 392.0, 329.63]
    for i, (s, f) in enumerate(zip(starts, pitches)):
        dur = 14.0 - s
        for k in range(int(dur * SR)):
            t = k / SR
            tt = t + s
            if mode == 'hard_cut' and tt > 8.0:
                continue
            v = math.sin(2 * math.pi * f * t) * env(t)
            if i == 1:
                v *= 0.6
            if i == 2:
                v *= 0.35
            buf[int(tt * SR)] += v * 0.25
    for k in range(n):
        if buf[k] > 1.0:
            buf[k] = 1.0
        elif buf[k] < -1.0:
            buf[k] = -1.0
    return buf

def last_nonzero(buf, floor=FLOOR):
    for i in range(len(buf) - 1, -1, -1):
        if abs(buf[i]) > floor:
            return i / SR
    return 0.0

def quiet_share(buf, win=0.25):
    w = int(win * SR)
    total = 0
    q = 0
    for start in range(0, len(buf) - w + 1, w):
        total += 1
        if max(abs(x) for x in buf[start:start + w]) <= FLOOR:
            q += 1
    return q / total if total else 0.0

def peak(buf):
    return max(max(buf), -min(buf))

def report(mode):
    b = render(mode)
    t = last_nonzero(b)
    print(mode, 'last_nonzero=%.3fs' % t, 'peak=%.3f' % peak(b), 'quiet_share=%.2f' % quiet_share(b))
    assert t > 0

hard = render('hard_cut')
natural = render('natural')
assert last_nonzero(hard) < last_nonzero(natural)
assert quiet_share(hard) > quiet_share(natural)
report('hard_cut')
report('natural')
print('floor=%.3f sr=%d' % (FLOOR, SR))