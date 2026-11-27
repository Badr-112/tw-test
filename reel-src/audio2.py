import numpy as np, wave
SR = 44100; DUR = 16.5; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(11); T = np.arange(N) / SR

def lp(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def hp(x, cut): return x - lp(x, cut)
def put(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig)); sig = sig[:j - i] * gain
    L[i:j] += sig * np.sqrt((1 - pan) / 2) * 1.414; R[i:j] += sig * np.sqrt((1 + pan) / 2) * 1.414
def tt(d): return np.arange(int(d * SR)) / SR
def sweep(f0, f1, d, curve=2.0):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * curve * 6 / d) if curve else np.linspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

# room tone (warm air), except during "bad render" which goes dead/flat
room = lp(rng.standard_normal(N), 400) * .05 + lp(rng.standard_normal(N), 2500) * .006
mask = np.ones(N); a, b = int(10.6 * SR), int(12.0 * SR); mask[a:b] = .15
L += room * mask; R += np.roll(room, 777) * mask

def boom(d=2.2, f0=95, f1=34, g=1.0):
    t = tt(d); return (sweep(f0, f1, d, 1.2) * np.exp(-t * 2.4) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 5) * .5) * g
def whoosh(d=.42):
    n = int(d * SR); x = rng.standard_normal(n); t = np.arange(n) / SR; y = np.zeros(n); s = 0
    for i in range(n):
        c = 250 + 9000 * (t[i] / d) ** 2.2; a_ = np.exp(-2 * np.pi * c / SR); s = (1 - a_) * x[i] + a_ * s; y[i] = s
    return y * (t / d) ** 1.8
def thud(g=.8):
    t = tt(.35); return (sweep(140, 45, .35, 1.5) * np.exp(-t * 11) + hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 60) * .3) * g
def glitch(d=.25, seed=0):
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    f = np.repeat(r.choice([120, 260, 700, 1300, 2400, 4100], size=n // 350 + 1), 350)[:n]
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); gate = np.repeat(r.random(n // 260 + 1) > .3, 260)[:n]
    return (sq * gate * .5 + hp(r.standard_normal(n), 4000) * gate * .3) * np.exp(-t * 5)

# opening: deep hit + air swell
put(boom(2.6, 80, 30), 0.0, .9)
put(lp(rng.standard_normal(int(1.5 * SR)), 1200) * np.linspace(1, 0, int(1.5 * SR)) ** 2, 0.0, .25)
# lamp click on
put(hp(rng.standard_normal(int(.03 * SR)), 2000) * np.exp(-tt(.03) * 150), .32, .45, .5)
# rack focus / tilt: lens servo whirr + soft riser
t = tt(1.0); put(np.sin(2 * np.pi * (900 + 300 * t) * t) * .05 * np.sin(np.pi * t) + lp(rng.standard_normal(len(t)), 3000) * .08 * t, 1.95, 1)

# transitions
cuts = [3.2, 4.6, 6.4, 8.6, 10.6, 12.0, 13.6]
for i, c in enumerate(cuts):
    put(whoosh(.4), c - .4, .55, (-1) ** i * .5)
    if c not in (10.6, 13.6): put(thud(), c, .7)

# BLENDER: stinger + glitch + strike
put(glitch(.3, 1), 4.55, .3)
put(sweep(1200, 300, .25, 0) * np.exp(-tt(.25) * 8), 4.7, .18)
put(glitch(.32, 2), 5.3, .35)
put(hp(rng.standard_normal(int(.25 * SR)), 1500) * np.exp(-tt(.25) * 14) + sweep(800, 120, .25) * np.exp(-tt(.25) * 10) * .6, 5.35, .5)

# bubbles: notification pings (two-tone) + pops
for i in range(10):
    st = 6.45 + i * .19; t = tt(.35); f1, f2 = [(1318, 1760), (1175, 1568), (1397, 1865)][i % 3]
    ping = np.sin(2 * np.pi * f1 * t) * np.exp(-t * 14) * (t < .08) + np.sin(2 * np.pi * f2 * t) * np.exp(-np.maximum(t - .07, 0) * 9) * (t >= .07)
    put(ping, st, .22, ((i * 37) % 10) / 5 - 1)
    t2 = tt(.08); put(sweep(300, 900, .08, 0) * np.exp(-t2 * 40), st, .25)

# typing + button
tc = 8.85
while tc < 10.0:
    n = int(.03 * SR); put(hp(rng.standard_normal(n), 2500) * np.exp(-np.arange(n) / SR * 210), tc, .35 + rng.random() * .15, rng.uniform(-.3, .3))
    put(thud(.0)[:1], tc)
    tc += .06 + rng.random() * .06
put(hp(rng.standard_normal(int(.05 * SR)), 1500) * np.exp(-tt(.05) * 120), 10.25, .5)

# bad result: flat dull "fail" — vinyl-stop dropping tone + dead air
t = tt(.8); stop = np.sin(2 * np.pi * np.cumsum(np.linspace(330, 40, len(t))) / SR); stop = np.sign(stop) * .3 + stop * .7
put(lp(stop, 1400) * np.exp(-t * 2.5), 10.6, .5)
put(glitch(.2, 3), 10.55, .2)

# phone: vibrate x2 + retro message beeps
for v in (12.05, 12.3):
    t = tt(.2); buzz = np.sign(np.sin(2 * np.pi * 150 * t)) * (.5 + .5 * np.sin(2 * np.pi * 30 * t)); put(lp(buzz, 600) * np.minimum(1, t * 50) * np.minimum(1, (.2 - t) * 50), v, .45)
for k, f in enumerate((1760, 1760, 2093)):
    t = tt(.09); put(np.sign(np.sin(2 * np.pi * f * t)) * .5 * np.exp(-t * 10), 12.55 + k * .12, .16)

# riser into final reveal
t = tt(1.1); riser = lp(rng.standard_normal(len(t)), 5000) * (t / 1.1) ** 3 * .5 + np.sin(2 * np.pi * np.cumsum(150 + 1200 * (t / 1.1) ** 2) / SR) * (t / 1.1) ** 2 * .12
put(riser, 12.5, .7)
# duck slightly before impact
d = np.ones(N); a, b = int(13.45 * SR), int(13.6 * SR); d[a:b] = np.linspace(1, .2, b - a); L *= d; R *= d
# big impact
put(boom(3.2, 110, 30, 1.0), 13.6, 1.0)
put(hp(rng.standard_normal(int(1.2 * SR)), 800) * np.exp(-tt(1.2) * 4), 13.6, .35)
# shimmer tail (bright, not musical — air + chime-ish noise)
t = tt(2.6); put(hp(lp(rng.standard_normal(len(t)), 9000), 3000) * np.exp(-t * 1.3) * .12, 13.65, 1, .3)

# reverb
def verb(x, mix=1.0):
    y = x.copy()
    for dly, g in ((.029, .33), (.043, .3), (.067, .26), (.101, .22), (.149, .17), (.211, .12), (.293, .08)):
        k = int(dly * SR); z = np.zeros_like(x); z[k:] = x[:-k] * g * mix; y += z
    return y
L = verb(L); R = verb(np.roll(R, 3))
fade = np.minimum(1, T / .05) * np.minimum(1, np.maximum(0, (DUR - T) / .8)); L *= fade; R *= fade
m = max(np.abs(L).max(), np.abs(R).max()); L = np.tanh(L / m * 1.6) * .93; R = np.tanh(R / m * 1.6) * .93
with wave.open('audio2.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([L, R], 1) * 32767).astype(np.int16).tobytes())
print('ok')
