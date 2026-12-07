"""Cozy cafe sound for Little Whisk, synthesized in pure Python (no audio files needed).

  build_sfx()   -> {name: bytes}   soft wooden clicks, shop bell, coin tinkle, sizzle / bubbles ...
  build_music() -> bytes           a ~25 s lo-fi music-box loop (warm chords, gentle arpeggio,
                                   sparkly melody, soft bass and a brushed shaker)

Everything is mono 16-bit at 22050 Hz, like the old beeps, so main.py just wraps the
bytes in pygame.mixer.Sound.
"""
import math
import random
from array import array

RATE = 22050
TAU = 2 * math.pi


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def _pcm(buf, peak=0.85):
    top = max(1e-9, max(abs(v) for v in buf))
    k = 32767 * peak / top if top > 1 else 32767 * peak
    return array("h", [int(max(-32767, min(32767, v * k))) for v in buf]).tobytes()


def _wave(freq, dur, partials, decay, attack=0.004):
    """One note: sum of (ratio, amp) partials with an exponential decay."""
    n = int(RATE * dur)
    out = [0.0] * n
    att = max(1, int(RATE * attack))
    for ratio, amp in partials:
        w = TAU * freq * ratio / RATE
        d = decay * (1 + 0.5 * (ratio - 1) * 0.3)
        for i in range(n):
            e = (i / att if i < att else 1.0) * math.exp(-d * i / RATE)
            out[i] += amp * e * math.sin(w * i)
    return out


# ============================================================ sound effects
def _click():
    rng = random.Random(1)
    n = int(RATE * 0.07)
    out = []
    for i in range(n):
        t = i / RATE
        f = 520 - 2200 * t                                   # little downward "tok"
        out.append(math.sin(TAU * f * t) * math.exp(-60 * t) * 0.8 + (rng.random() - 0.5) * math.exp(-300 * t) * 0.5)
    return _pcm(out, 0.55)


def _bell():
    # shop door bell: bright two-ding with a long soft tail
    a = _wave(hz(88), 0.9, [(1, 1.0), (2.76, 0.45), (5.4, 0.2)], 4.2)
    b = _wave(hz(93), 0.9, [(1, 1.0), (2.76, 0.45), (5.4, 0.2)], 4.2)
    n = len(a) + int(RATE * 0.16)
    out = [0.0] * n
    for i, v in enumerate(a):
        out[i] += v
    off = int(RATE * 0.16)
    for i, v in enumerate(b):
        out[i + off] += v * 0.9
    return _pcm(out, 0.6)


def _coin():
    a = _wave(hz(88), 0.35, [(1, 1.0), (2.0, 0.35), (3.01, 0.15)], 9.0)
    b = _wave(hz(95), 0.5, [(1, 1.0), (2.0, 0.35), (3.01, 0.15)], 7.0)
    n = len(b) + int(RATE * 0.07)
    out = [0.0] * n
    for i, v in enumerate(a):
        out[i] += v * 0.8
    off = int(RATE * 0.07)
    for i, v in enumerate(b):
        out[i + off] += v
    return _pcm(out, 0.55)


def _cook():
    """A pan sizzle with a couple of bubbles popping."""
    rng = random.Random(5)
    n = int(RATE * 0.55)
    out = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / RATE
        r = rng.random() - 0.5
        hp = r - prev * 0.85                                 # crude high-pass = sizzle hiss
        prev = r
        crackle = 1.0 if rng.random() < 0.012 else 0.25
        out[i] = hp * crackle * 0.7 * min(1.0, t * 40) * math.exp(-3.2 * t)
    for off, f in ((0.06, 520), (0.17, 640), (0.29, 450)):
        s = int(off * RATE)
        for j in range(int(RATE * 0.08)):
            t = j / RATE
            if s + j < n:
                out[s + j] += math.sin(TAU * (f + 900 * t) * t) * math.exp(-45 * t) * 0.5
    return _pcm(out, 0.55)


def _bad():
    # a gentle wooden "bonk" going down; friendly, not harsh
    n = int(RATE * 0.28)
    out = []
    for i in range(n):
        t = i / RATE
        f = 240 - 380 * t
        out.append(math.sin(TAU * f * t) * math.exp(-11 * t) + 0.25 * math.sin(TAU * f * 2.1 * t) * math.exp(-20 * t))
    return _pcm(out, 0.5)


def _whisk():
    """Quick brushy whisk swish (extra sound; used by the cooking mini-games)."""
    rng = random.Random(9)
    n = int(RATE * 0.22)
    out, prev = [], 0.0
    for i in range(n):
        t = i / RATE
        r = rng.random() - 0.5
        lp = prev * 0.6 + r * 0.4
        prev = lp
        out.append(lp * math.sin(math.pi * i / n) ** 1.5 * (1 + 0.5 * math.sin(TAU * 38 * t)))
    return _pcm(out, 0.5)


def _pop():
    n = int(RATE * 0.12)
    out = [math.sin(TAU * (300 + 900 * (i / RATE)) * (i / RATE)) * math.exp(-38 * i / RATE) for i in range(n)]
    return _pcm(out, 0.5)


def build_sfx():
    return {
        "click": _click(), "bell": _bell(), "coin": _coin(), "cook": _cook(), "bad": _bad(),
        "whisk": _whisk(), "pop": _pop(),
    }


# ================================================================== music
BPM = 76.0
BEAT = 60.0 / BPM
# chord tones (midi) for each bar of the 4-bar progression  Cmaj7 - Am7 - Fmaj7 - G6
CHORDS = [
    (48, [60, 64, 67, 71]),
    (45, [57, 60, 64, 67]),
    (41, [60, 64, 65, 69]),
    (43, [55, 59, 62, 64]),
]
# melody for 8 bars: (beat in bar, midi, length in beats)
MELODY = [
    [(0, 76, 1.5), (1.5, 79, 0.5), (2, 76, 1.0), (3, 72, 1.0)],
    [(0, 74, 1.0), (1, 72, 1.5), (2.5, 69, 0.5), (3, 72, 1.0)],
    [(0, 72, 1.5), (1.5, 77, 0.5), (2, 76, 1.0), (3, 72, 1.0)],
    [(0, 74, 1.0), (1, 76, 1.0), (2, 79, 1.5), (3.5, 76, 0.5)],
    [(0, 79, 1.0), (1, 76, 1.0), (2, 72, 1.0), (3, 76, 1.0)],
    [(0, 81, 1.5), (1.5, 79, 0.5), (2, 76, 1.0), (3, 74, 1.0)],
    [(0, 77, 1.0), (1, 76, 1.0), (2, 72, 1.0), (3, 69, 1.0)],
    [(0, 74, 1.0), (1, 79, 1.0), (2, 76, 1.0), (3, 72, 1.0)],
]
ARP = [0, 1, 2, 3, 2, 1, 2, 3]


def build_music():
    bar = BEAT * 4
    chord_n = int(RATE * bar * 4)
    total = chord_n * 2
    layer = [0.0] * chord_n

    def add(dst, start, wave, gain, wrap=True):
        n = len(dst)
        for i, v in enumerate(wave):
            j = start + i
            if j >= n:
                if not wrap:
                    break
                j -= n
            dst[j] += v * gain

    cache = {}

    def tone(kind, midi, dur):
        key = (kind, midi, round(dur, 3))
        if key not in cache:
            if kind == "arp":        # soft electric-piano tine
                cache[key] = _wave(hz(midi), dur, [(1, 1.0), (2, 0.28), (4, 0.06)], 3.2, 0.006)
            elif kind == "box":      # music box
                cache[key] = _wave(hz(midi), dur, [(1, 1.0), (2.0, 0.22), (4.1, 0.14)], 2.6, 0.002)
            elif kind == "bass":
                cache[key] = _wave(hz(midi), dur, [(1, 1.0), (2, 0.12)], 1.6, 0.02)
        return cache[key]

    # --- 4 bars of chords, arpeggio, pad and bass (repeated twice)
    for b, (root, notes) in enumerate(CHORDS):
        t0 = int(RATE * bar * b)
        for k, idx in enumerate(ARP):                          # eighth-note arpeggio
            start = t0 + int(RATE * BEAT * 0.5 * k)
            add(layer, start, tone("arp", notes[idx], 0.9), 0.20 if k % 2 == 0 else 0.15)
        for m in notes:                                        # warm pad underneath
            w = tone("arp", m - 12, bar * 1.15)
            env_n = len(w)
            pad = [w[i] * (math.sin(math.pi * i / env_n) ** 1.2) * 0.5 for i in range(env_n)]
            add(layer, t0, pad, 0.09)
        add(layer, t0, tone("bass", root, 1.6), 0.5)
        add(layer, t0 + int(RATE * BEAT * 2.5), tone("bass", root + (7 if b % 2 else 0), 1.2), 0.32)

    out = layer + layer

    # --- music-box melody (8 bars), a light echo is added below
    for b, notes in enumerate(MELODY):
        t0 = int(RATE * bar * b)
        for beat, m, ln in notes:
            add(out, t0 + int(RATE * BEAT * beat), tone("box", m, 1.1 + ln * 0.3), 0.20)

    # --- brushed shaker on the off-beats (kitchen-y)
    rng = random.Random(3)
    for b in range(8):
        for beat in (1.0, 2.0, 3.0, 3.5):
            start = int(RATE * (bar * b + BEAT * beat))
            prev = 0.0
            for i in range(int(RATE * 0.07)):
                r = rng.random() - 0.5
                v = (r - prev * 0.9) * math.exp(-45 * i / RATE) * 0.05
                prev = r
                out[(start + i) % total] += v

    # --- echo (wraps around, so the loop is seamless)
    dry = out[:]
    for delay, gain in ((int(RATE * BEAT * 0.75), 0.32), (int(RATE * BEAT * 1.5), 0.16)):
        for i in range(total):
            out[i] += dry[i - delay] * gain
    return _pcm(out, 0.8)
