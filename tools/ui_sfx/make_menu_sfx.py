"""Builds the main menu's sounds into courtroomsim/assets/menu/.

    pip install numpy
    python make_menu_sfx.py                 # writes the WAVs
    python make_menu_sfx.py some/folder     # writes them somewhere else

Every sound is stacked from layers (a thump, a knock, a bit of noise), the way
a real object makes one. Fixed seeds: running it again gives the same files.
All of it is temporary, see courtroomsim/assets/menu/README.txt.
"""
import os
import sys
import wave

import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "courtroomsim", "assets", "menu")
SR = 44100


# --------------------------------------------------
# layers
# --------------------------------------------------

def silence(sec):
    return np.zeros(int(sec * SR))


def band(rng, n, lo, hi, slope=0.35):
    """Noise between lo and hi Hz with soft edges (slope in octaves). Its end
    joins its start, so a full-length piece loops."""
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1e-6)
    gain = 1 / (1 + (lo / f) ** (2 / slope)) / (1 + (f / hi) ** (2 / slope))
    x = np.fft.irfft(spec * gain, n)
    return x / np.max(np.abs(x))


def decay(n, sec, attack=0.0008):
    t = np.arange(n) / SR
    return np.exp(-t / sec) * np.minimum(1, t / attack)


def thump(n, f0, f1, sec, drop=0.03):
    """A low hit whose pitch falls as it lands: weight."""
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / drop)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(n, sec, 0.002)


def knock(rng, n, modes, stretch=1.0):
    """A struck object: each (Hz, loudness, seconds) mode rings and dies by itself."""
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, amp, sec in modes:
        out += amp * np.sin(2 * np.pi * f * stretch * t + rng.uniform(0, 0.6)) * decay(n, sec)
    return out


def crackle(rng, n, grains, lo, hi, length):
    """Paper: a flurry of tiny creases rather than a steady hiss."""
    out = np.zeros(n)
    for _ in range(grains):
        m = int(rng.uniform(0.3, 1.0) * length * SR)
        at = int(rng.uniform(0, max(1, n - m)))
        out[at:at + m] += band(rng, m, lo * rng.uniform(0.8, 1.3), hi) * np.hanning(m) * rng.uniform(0.2, 1.0) ** 2
    return out


def swell(n, peak=0.35, power=1.6):
    """Rise and fall of one hand movement."""
    t = np.linspace(0, 1, n)
    up, fall = np.clip(t / peak, 0, 1), np.clip((1 - t) / (1 - peak), 0, 1)
    return (up ** power) * (fall ** power)


def room(x, rng, sec, wet, cutoff=2600, loop=False):
    """The courtroom around the sound. loop=True wraps the tail to the start."""
    m = int(sec * 2.2 * SR)
    ir = band(rng, m, 120, cutoff) * np.exp(-np.arange(m) / SR / (sec / 3))
    ir[:int(0.004 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) if loop else len(x) + m
    k = np.zeros(n)
    if loop:
        for i in range(0, m, n):
            k[:len(ir[i:i + n])] += ir[i:i + n]
    else:
        k[:m] = ir
    tail = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k), n)
    dry = np.zeros(n)
    dry[:len(x)] = x
    return dry + wet * tail


def add(x, y, at=0.0, gain=1.0):
    i = int(at * SR)
    m = min(len(y), len(x) - i)
    x[i:i + m] += y[:m] * gain
    return x


def save(name, x, peak_db, rate=SR, loop=False):
    x = np.asarray(x, dtype=np.float64)
    x = x - (np.mean(x) if loop else 0)
    if not loop:
        live = np.nonzero(np.abs(x) > np.max(np.abs(x)) * 0.0008)[0]   # drop dead air at the end
        x = x[:min(len(x), live[-1] + int(0.01 * SR))]
        f = int(0.006 * SR)
        x[-f:] *= np.linspace(1, 0, f)
    x = x / np.max(np.abs(x)) * 10 ** (peak_db / 20)
    if rate != SR:
        spec = np.fft.rfft(x)
        n = int(round(len(x) * rate / SR))
        x = np.fft.irfft(spec[:n // 2 + 1], n) * n / len(x)
    data = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data.tobytes())
    print(f"{name}.wav  {len(data) / rate:.3f} s  peak {20 * np.log10(np.max(np.abs(data)) / 32768):.1f} dB")


# --------------------------------------------------
# sounds
# --------------------------------------------------

WOOD = [(182, 0.9, 0.050), (415, 0.8, 0.034), (742, 0.5, 0.022), (1180, 0.32, 0.013), (1910, 0.16, 0.007)]


def hover(i):
    """A folder sliding out of the pile."""
    rng = np.random.RandomState(100 + i)
    n = int((0.12, 0.14, 0.11, 0.13)[i] * SR)
    x = band(rng, n, 900, 4200) * swell(n, (0.3, 0.42, 0.25, 0.5)[i]) * 0.55
    x += crackle(rng, n, 9 + i * 2, 1800, 7000, 0.016) * swell(n, 0.4, 0.8) * 0.6
    x += band(rng, n, 180, 520) * swell(n, 0.3) * 0.35
    return x


def press(i):
    """A finger pushing a stack of card down."""
    rng = np.random.RandomState(200 + i)
    n = int(0.10 * SR)
    k = (1.0, 0.93, 1.08, 1.02)[i]
    x = thump(n, 190 * k, 95 * k, 0.020) * 0.9
    x += band(rng, n, 300, 1700) * decay(n, 0.012) * 0.55
    add(x, crackle(rng, int(0.05 * SR), 5, 1500, 5200, 0.010), 0.008, 0.30)
    return x


def deal(i):
    """A file landing on the bench: a slide that ends in a slap."""
    rng = np.random.RandomState(300 + i)
    x = silence(0.20)
    m = int(0.06 * SR)
    add(x, band(rng, m, 1200, 5000) * np.linspace(0, 1, m) ** 2, 0, 0.35)
    m = int(0.14 * SR)
    add(x, thump(m, 170 + 14 * i, 82, 0.026), 0.055, 0.8)
    add(x, band(rng, m, 500, 3200) * decay(m, 0.014), 0.055, 0.8)
    add(x, crackle(rng, int(0.08 * SR), 6, 1500, 6000, 0.012), 0.065, 0.3)
    return x


def stamp(i):
    """Rubber on paper on wood: slap, knock, and the bench underneath."""
    rng = np.random.RandomState(400 + i)
    k = (1.0, 0.94, 1.06, 0.97)[i]
    n = int(0.34 * SR)
    x = thump(n, 150 * k, 58 * k, 0.060, 0.018) * 1.0
    x += knock(rng, n, WOOD, k) * 0.50
    x += band(rng, n, 700, 3600) * decay(n, 0.009, 0.0003) * 0.75
    x += band(rng, n, 200, 900) * decay(n, 0.030) * 0.30
    # the handle settles, and the rubber peels off
    m = int(0.10 * SR)
    add(x, knock(rng, m, [(980 * k, 0.6, 0.006), (1540, 0.4, 0.004)]), 0.030 + 0.004 * i, 0.16)
    add(x, crackle(rng, m, 7, 1400, 5200, 0.009), 0.085, 0.12)
    return room(np.tanh(x * 1.5), rng, 0.35, 0.10)


def gavel():
    """Hardwood on a sound block in a big quiet room, with one small bounce."""
    rng = np.random.RandomState(500)
    n = int(0.55 * SR)

    def hit(k, seed):
        r = np.random.RandomState(seed)
        y = thump(n, 185 * k, 62 * k, 0.095, 0.014) * 1.15
        y += knock(r, n, [(236, 1.0, 0.085), (548, 0.95, 0.055), (902, 0.6, 0.034), (1405, 0.45, 0.021),
                          (2230, 0.28, 0.012), (3350, 0.14, 0.006)], k) * 0.62
        y += band(r, n, 900, 5200) * decay(n, 0.006, 0.0002) * 0.9
        return y

    x = silence(0.8)
    add(x, np.tanh(hit(1.0, 501) * 1.7), 0.0, 1.0)
    add(x, hit(1.09, 502), 0.145, 0.16)
    add(x, hit(1.12, 503), 0.215, 0.05)
    return room(x, rng, 1.5, 0.20, 2200)


def form(opening):
    """The name form slid onto the bench, or swept away."""
    rng = np.random.RandomState(600 + opening)
    x = silence(0.32)
    m = int(0.22 * SR)
    add(x, band(rng, m, 700, 3800) * swell(m, 0.6 if opening else 0.25, 1.3), 0, 0.5)
    add(x, crackle(rng, m, 16, 1600, 7000, 0.018) * swell(m, 0.5, 0.7), 0, 0.5)
    if opening:
        m = int(0.12 * SR)
        add(x, thump(m, 150, 80, 0.022), 0.185, 0.55)
        add(x, band(rng, m, 400, 2400) * decay(m, 0.012), 0.185, 0.45)
    return x


def typing(i):
    """One typewriter key: arm, slug, carriage."""
    rng = np.random.RandomState(700 + i)
    k = (1.0, 1.07, 0.94, 1.03)[i]
    n = int(0.075 * SR)
    x = knock(rng, n, [(310, 0.7, 0.012), (1240, 0.5, 0.007), (2480, 0.45, 0.005), (3900, 0.25, 0.003)], k)
    x += band(rng, n, 1500, 6500) * decay(n, 0.003, 0.0002) * 0.8
    add(x, knock(rng, int(0.03 * SR), [(1850 * k, 0.6, 0.004), (3100, 0.4, 0.003)]), 0.026, 0.28)
    return x


def plaque():
    """A brass plate caught by its chains."""
    rng = np.random.RandomState(800)
    n = int(0.9 * SR)
    x = knock(rng, n, [(318, 0.8, 0.16), (847, 0.55, 0.20), (1486, 0.42, 0.15), (2210, 0.30, 0.10), (3147, 0.18, 0.06), (4390, 0.10, 0.03)]) * 0.5
    x += thump(n, 160, 70, 0.05) * 0.7
    x += band(rng, n, 1200, 5000) * decay(n, 0.006) * 0.4
    for j in range(9):   # loose links
        m = int(0.05 * SR)
        f = rng.uniform(2300, 4700)
        add(x, knock(rng, m, [(f, 0.6, 0.008), (f * 1.53, 0.4, 0.005)]), 0.03 + 0.045 * j * rng.uniform(0.7, 1.2), 0.20 * 0.8 ** j)
    return room(x, rng, 0.6, 0.12)


def page(i):
    """A handbook page: lifted, swung over, and flat again."""
    rng = np.random.RandomState(1000 + i)
    x = silence(0.30)
    m = int((0.19, 0.21, 0.18)[i] * SR)
    add(x, band(rng, m, 600, 3400) * swell(m, (0.55, 0.45, 0.6)[i], 1.5), 0, 0.55)
    add(x, crackle(rng, m, 12 + 2 * i, 1800, 7500, 0.014) * swell(m, 0.6, 0.8), 0, 0.55)
    m = int(0.08 * SR)
    add(x, thump(m, 210, 120, 0.012), 0.175, 0.30)
    add(x, band(rng, m, 600, 3000) * decay(m, 0.010), 0.175, 0.40)
    return x


def pen(i):
    """A tick in a box: two quick strokes of a ballpoint."""
    rng = np.random.RandomState(1100 + i)
    x = silence(0.17)
    for at, sec, lo in ((0.0, 0.040, 1500), (0.055, (0.075, 0.065)[i], 1900)):
        m = int(sec * SR)
        add(x, band(rng, m, lo, 6200) * swell(m, 0.3, 0.9), at, 0.6)
        add(x, knock(rng, m, [(520, 0.5, 0.008), (1350, 0.3, 0.004)]), at, 0.45)
    return x


def notch(i):
    """The brass weight clicks over a notch of the beam."""
    rng = np.random.RandomState(1200 + i)
    k = (1.0, 1.06, 0.95)[i]
    n = int(0.06 * SR)
    x = knock(rng, n, [(690, 0.7, 0.009), (1730, 0.5, 0.010), (2890, 0.35, 0.007), (4300, 0.15, 0.004)], k)
    x += band(rng, n, 1500, 6000) * decay(n, 0.002, 0.0002) * 0.5
    return x


def door():
    """Three knocks on the door of a closed courthouse."""
    rng = np.random.RandomState(1300)
    x = silence(0.75)
    for at, g, k in ((0.0, 0.8, 1.0), (0.17, 0.7, 1.03), (0.34, 1.0, 0.98)):
        m = int(0.25 * SR)
        y = thump(m, 170 * k, 92 * k, 0.040, 0.012) + knock(rng, m, WOOD, k * 0.8) * 0.6
        add(x, y + band(rng, m, 400, 2200) * decay(m, 0.007, 0.0003) * 0.5, at, g)
    return room(np.tanh(x * 1.3), rng, 0.8, 0.14)


# --- the lobby and the role reveal ---

BRASS = [(1240, 0.8, 0.050), (2310, 0.6, 0.040), (3480, 0.4, 0.026), (5150, 0.2, 0.014)]


def sit(i):
    """Somebody drops into a big wooden chair: a thud, the joints, the leather."""
    rng = np.random.RandomState(1400 + i)
    k = (1.0, 0.92)[i]
    x = silence(0.42)
    m = int(0.30 * SR)
    add(x, thump(m, 140 * k, 62 * k, 0.050, 0.016), 0, 1.0)
    add(x, knock(rng, m, WOOD, k * 0.85) * 0.5, 0)
    add(x, band(rng, m, 250, 1300) * decay(m, 0.022), 0, 0.5)
    n = int(0.16 * SR)                                       # creak: a slow, rough buzz
    f = np.linspace(46, 70, n) * k
    grit = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 8
    add(x, grit * band(rng, n, 500, 1700) * swell(n, 0.4), 0.10, 0.5)
    return room(x, rng, 0.35, 0.08)


def plate(i):
    """A brass nameplate slapped onto its screws."""
    rng = np.random.RandomState(1500 + i)
    k = (1.0, 1.07)[i]
    n = int(0.26 * SR)
    x = knock(rng, n, BRASS, k) * 0.7 + thump(n, 260 * k, 170 * k, 0.018) * 0.7
    x += band(rng, n, 1500, 6000) * decay(n, 0.004, 0.0002) * 0.6
    add(x, knock(rng, int(0.12 * SR), BRASS, k * 1.12), 0.055, 0.22)
    return x


def lamp():
    """A heavy switch, then the lamp flickers and hums for a moment."""
    rng = np.random.RandomState(1600)
    x = silence(0.55)
    m = int(0.08 * SR)
    for at, g, k in ((0.0, 1.0, 1.0), (0.045, 0.55, 1.2)):
        add(x, knock(rng, m, [(620, 0.8, 0.010), (1480, 0.6, 0.007), (2900, 0.4, 0.004)], k), at, g)
        add(x, band(rng, m, 900, 5000) * decay(m, 0.003, 0.0002), at, 0.5 * g)
    n = int(0.48 * SR)
    t = np.arange(n) / SR
    hum = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((100, 0.6), (200, 1.0), (300, 0.5), (400, 0.45), (700, 0.2)))
    gate = np.where((t < 0.03) | (t > 0.055), 1.0, 0.1)       # the flicker
    add(x, hum * gate * np.exp(-t / 0.16) * np.minimum(1, t / 0.004), 0.05, 0.16)
    return x


def hinge(opening):
    """The big courtroom door: latch and creak, or creak and thud."""
    rng = np.random.RandomState(1700 + opening)
    x = silence(0.75)
    n = int((0.36 if opening else 0.24) * SR)
    f = np.linspace(58, 96, n) if opening else np.linspace(88, 60, n)
    f = f * (1 + 0.08 * np.sin(2 * np.pi * 5.5 * np.arange(n) / SR))
    grit = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 6
    creak = grit * (band(rng, n, 380, 900) + 0.6 * band(rng, n, 1100, 2100)) * swell(n, 0.45, 1.2)
    m = int(0.28 * SR)
    if opening:
        add(x, knock(rng, m, [(480, 0.8, 0.016), (1130, 0.6, 0.010), (2350, 0.4, 0.006)]), 0, 0.55)
        add(x, thump(m, 150, 90, 0.030), 0.01, 0.4)
        add(x, creak, 0.05, 0.85)
    else:
        add(x, creak, 0, 0.55)
        add(x, thump(m, 130, 55, 0.060, 0.014) + knock(rng, m, WOOD, 0.75) * 0.45, 0.22, 1.0)
        add(x, knock(rng, m, [(520, 0.8, 0.012), (1240, 0.6, 0.008)]), 0.26, 0.35)
    return room(x, rng, 0.8, 0.12)


def steps(i):
    """Two steps on a wooden floor."""
    rng = np.random.RandomState(1800 + i)
    x = silence(0.34)
    for at, g, k in ((0.0, 1.0, 1.0), (0.16 + 0.01 * i, 0.8, 0.94)):
        m = int(0.12 * SR)
        add(x, thump(m, 165 * k, 88 * k, 0.020) + knock(rng, m, WOOD, k * 1.1) * 0.35 + band(rng, m, 400, 2000) * decay(m, 0.008) * 0.4, at, g)
    return room(x, rng, 0.4, 0.10)


def seal():
    """A wax seal snapping: one hard crack and the crumbs."""
    rng = np.random.RandomState(1900)
    x = silence(0.36)
    m = int(0.10 * SR)
    add(x, knock(rng, m, [(880, 0.9, 0.010), (2050, 0.8, 0.007), (3900, 0.6, 0.004)]), 0, 0.9)
    add(x, band(rng, m, 1200, 7500) * decay(m, 0.005, 0.0002), 0, 1.0)
    add(x, thump(m, 240, 130, 0.014), 0, 0.6)
    add(x, crackle(rng, int(0.26 * SR), 16, 2000, 8000, 0.007) * np.linspace(1, 0, int(0.26 * SR)) ** 1.5, 0.03, 0.7)
    return room(x, rng, 0.5, 0.10)


def reveal():
    """The role is out: a deep drum, and a low chord that hangs in the hall."""
    rng = np.random.RandomState(2000)
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    x = thump(n, 128, 55, 0.30, 0.035) * 1.2
    x += knock(rng, n, [(82, 0.8, 0.42), (123, 0.5, 0.30), (164, 0.35, 0.22), (201, 0.2, 0.15)]) * 0.6
    x += band(rng, n, 300, 2400) * decay(n, 0.012, 0.0003) * 0.6
    chord = np.zeros(n)
    for f, a in ((73.4, 1.0), (110.0, 0.8), (146.8, 0.7), (174.6, 0.5), (220.0, 0.35)):
        for d in (-0.4, 0.5):                                 # two slightly different players per note
            ph = 2 * np.pi * (f + d) * t
            chord += a * (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph) + 0.10 * np.sin(4 * ph))
    x += chord * np.minimum(1, t / 0.035) * np.exp(-t / 0.55) * 0.17
    return room(np.tanh(x * 1.2), rng, 1.8, 0.22, 1800)


VOWELS = [(300, 870), (400, 1700), (530, 1850), (640, 1190), (570, 840), (440, 1020), (490, 1350), (690, 1660)]


def murmur():
    """A full public gallery heard from the bench: many people talking low, none
    of them clearly. Every layer wraps around, so the loop has no seam."""
    sec = 18.0
    n = int(sec * SR)
    rng = np.random.RandomState(900)
    out = np.zeros(n)
    for who in range(20):
        base = rng.choice([rng.uniform(88, 125), rng.uniform(165, 215)])
        loud = rng.uniform(0.25, 1.0) ** 1.4
        t = rng.uniform(0, sec)
        end = t + sec - 0.5
        while t < end:
            for _ in range(rng.randint(4, 13)):               # a phrase
                m = int(rng.uniform(0.09, 0.24) * SR)
                f1, f2 = VOWELS[rng.randint(len(VOWELS))]
                f0 = base * rng.uniform(0.86, 1.2) * np.linspace(1.04, rng.uniform(0.88, 1.02), m)
                ph = 2 * np.pi * np.cumsum(f0) / SR
                y = np.zeros(m)
                for h in range(1, int(2300 / base)):
                    f = h * base
                    a = 1 / (1 + ((f - f1) / 90) ** 2) + 0.42 / (1 + ((f - f2) / 130) ** 2) + 0.02
                    y += a / h ** 0.35 * np.sin(h * ph)
                y *= np.hanning(m) ** 0.7 * loud * rng.uniform(0.5, 1.0)
                idx = (int(t * SR) + np.arange(m)) % n
                out[idx] += y
                if rng.uniform() < 0.3:                       # consonants, softly
                    c = int(0.035 * SR)
                    idx = (int(t * SR) + np.arange(c)) % n
                    out[idx] += band(rng, c, 1500, 3400) * np.hanning(c) * loud * 0.22
                t += m / SR * rng.uniform(0.75, 1.05)
            t += rng.uniform(0.3, 1.8)
    out /= np.sqrt(np.mean(out ** 2))
    # people shifting on benches, one cough, one chair
    extra = np.zeros(n)
    for at in (2.6, 6.9, 9.3, 13.8, 16.2):
        m = int(rng.uniform(0.2, 0.45) * SR)
        extra[(int(at * SR) + np.arange(m)) % n] += band(rng, m, 250, 1500) * swell(m, 0.4) * rng.uniform(0.6, 1.1)
    for at, g in ((11.2, 1.0), (11.48, 0.6)):
        m = int(0.16 * SR)
        extra[(int(at * SR) + np.arange(m)) % n] += band(rng, m, 350, 1500) * decay(m, 0.045, 0.012) * 2.6 * g
    m = int(0.30 * SR)
    t = np.arange(m) / SR
    extra[int(4.7 * SR):int(4.7 * SR) + m] += np.sin(2 * np.pi * np.cumsum(230 + 60 * np.sin(2 * np.pi * 5 * t)) / SR) * swell(m) * 0.35
    out = out + extra
    out = 0.35 * out + room(out, rng, 1.8, 1.0, 1500, loop=True) - out
    # air in the hall
    out = out / np.sqrt(np.mean(out ** 2)) + band(rng, n, 60, 420) * 0.5
    return np.tanh(out * 0.35)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i in range(4):
        save(f"hover_{i + 1}", hover(i), -10)
        save(f"press_{i + 1}", press(i), -8)
        save(f"stamp_{i + 1}", stamp(i), -2.5)
        save(f"type_{i + 1}", typing(i), -12)
    for i in range(3):
        save(f"deal_{i + 1}", deal(i), -8)
        save(f"page_{i + 1}", page(i), -9)
        save(f"notch_{i + 1}", notch(i), -14)
    for i in range(2):
        save(f"pen_{i + 1}", pen(i), -12)
        save(f"sit_{i + 1}", sit(i), -6)
        save(f"plate_{i + 1}", plate(i), -9)
        save(f"steps_{i + 1}", steps(i), -10)
    save("gavel", gavel(), -1)
    save("form_open", form(True), -9)
    save("form_close", form(False), -10)
    save("knock", door(), -5)
    save("plaque_drop", plaque(), -6)
    save("lamp", lamp(), -9)
    save("door_open", hinge(True), -8)
    save("door_close", hinge(False), -6)
    save("seal", seal(), -5)
    save("reveal", reveal(), -2)
    save("murmur_loop", murmur(), -9, 22050, loop=True)
