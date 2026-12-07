"""Walking, bobbing, squash-and-stretch and hopping for characters.

Sprites are drawn once (see avatars.py / animals.py) and then *posed* every frame
with `blit_posed`, which scales the picture around its feet so the feet stay planted.

    phase  : walk-cycle angle in radians (advance it with distance travelled)
    amp    : 0 = standing still, 1 = full stride (eased by the caller)
    face   : 1 = facing right, -1 = facing left (the picture is mirrored)
    lift   : pixels to raise the whole character (jumps, happy hops)
    stretch: >0 squashes (landing), <0 stretches (in the air)
"""
import math

import pygame


def step_phase(phase, dist, step=14.0):
    """Advance the walk cycle by `dist` pixels travelled (one full cycle per 2 steps)."""
    return phase + dist / step * math.pi


def blit_posed(surf, spr, ax, ay, x, y, phase=0.0, amp=0.0, face=1, lift=0.0, stretch=0.0, bob=4.0):
    """Draw `spr` so that its local anchor (ax, ay) lands on world point (x, y)."""
    w, h = spr.get_width(), spr.get_height()
    stride = math.cos(2 * phase) * amp
    sx = 1.0 + 0.05 * stride - stretch * 0.10
    sy = 1.0 - 0.05 * stride + stretch * 0.08
    if abs(sx - 1) > 1e-3 or abs(sy - 1) > 1e-3:
        nw, nh = max(1, int(round(w * sx))), max(1, int(round(h * sy)))
        spr = pygame.transform.smoothscale(spr, (nw, nh))
        ax, ay = ax * nw / w, ay * nh / h
        w, h = nw, nh
    if face < 0:
        spr = pygame.transform.flip(spr, True, False)
        ax = w - ax
    up = abs(math.sin(phase)) * bob * amp            # the body rises a little on every step
    side = math.sin(phase) * 1.6 * amp               # and sways from side to side
    surf.blit(spr, (int(round(x - ax + side)), int(round(y - ay - up - lift))))


def hop_height(t, dur=0.55, height=34.0):
    """Jump arc: returns (lift, stretch) for time t into the jump (None when done)."""
    if t < 0 or t >= dur:
        return None
    u = t / dur
    arc = math.sin(math.pi * u)
    return height * arc, -arc * 0.9              # stretched tall in the air
