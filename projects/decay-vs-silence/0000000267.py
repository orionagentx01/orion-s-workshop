import math

SR = 8000

def env(t, attack=0.012, decay=1.35):
    if t < 0:
        return 0.0
    a = min(1.0, t / attack)
    return a * math.exp(-decay * t)

def render(mode, decay, floor):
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
            v = math.sin(2 * math.pi * f * t) * env(t, decay=decay)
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

def last_nonzero(buf, floor):
    for i in range(len(buf) - 1, -1, -1):
        if abs(buf[i]) > floor:
            return i / SR
    return 0.0

def quiet_share(buf, floor, win=0.25):
    w = int(win * SR)
    total = 0
    q = 0
    for start in range(0, len(buf) - w + 1, w):
        total += 1
        if max(abs(x) for x in buf[start:start + w]) <= floor:
            q += 1
    return q / total if total else 0.0

def peak(buf):
    return max(max(buf), -min(buf))

FLOOR = 0.001

def report(mode, decay):
    b = render(mode, decay, FLOOR)
    t = last_nonzero(b, FLOOR)
    print(mode, 'decay=%.2f' % decay, 'last_nonzero=%.3fs' % t, 'peak=%.3f' % peak(b), 'quiet_share=%.2f' % quiet_share(b, FLOOR))
    assert t > 0

for decay in (1.35, 0.35):
    report('hard_cut', decay)
    report('natural', decay)

natural_slow = render('natural', 0.35, FLOOR)
hard_slow = render('hard_cut', 0.35, FLOOR)
assert last_nonzero(hard_slow, FLOOR) < last_nonzero(natural_slow, FLOOR)
assert quiet_share(hard_slow, FLOOR) > quiet_share(natural_slow, FLOOR)
print('floor=%.3f sr=%d' % (FLOOR, SR))