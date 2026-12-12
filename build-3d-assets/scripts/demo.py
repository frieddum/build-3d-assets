"""Example of form construction. Run: python -B demo.py pitcher.glb"""
from pathlib import Path
import argparse
import numpy as np
from forms import lathe, sweep, skin, srgb, Model


def eased(path, steps=5):
    """Catmull-Rom interpolation for a short profile with reasonably even controls."""
    q = np.array(path, float)
    p = np.vstack((2*q[0]-q[1], q, 2*q[-1]-q[-2]))
    a, b, c, d = (p[i:i+len(q)-1, None, :] for i in range(4))
    t = np.linspace(0, 1, steps, endpoint=False)[None, :, None]
    res = b + .5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))
    return np.vstack((res.reshape(-1, q.shape[1]), q[-1]))


def make():
    # Construction in millimetres. GLB is in metres.
    pot = Model()
    sides = 160
    profile = eased([(43, 9), (50, 13), (59, 21), (67, 33), (73, 52),
                     (76, 73), (75, 96), (70, 116), (60, 137), (49, 157),
                     (43, 174), (42, 189), (44, 203), (48, 215)], 5)
    neck = [(48.5, 216.5), (48.5, 217.8), (47.9, 219), (46.7, 219.6),
            (45.3, 219.6), (44.1, 219), (43.5, 217.8), (43.45, 216.5)]
    # Travel from the underside up to the lip and back to the inner floor.
    outside = [(30, 3.8), (34, 3.7), (35, 3.2), (36, .7), (36.8, 0), (40, 0),
               (41, .5), (41.4, 1.6), (41.4, 6), (42, 8)]
    inside = profile[::-1] + np.array([-5, 0])
    path = np.vstack((outside, profile, neck, inside[:-4], [(41, 12.2), (35, 12), (26, 12)]))
    rings = lathe(path, sides)
    y = rings[:, :, 1]
    theta = np.arange(sides) * (2*np.pi / sides)
    # Fluting is modelled on the outer wall and fades cleanly into the foot and shoulder.
    phase = 20 * (theta - .0032*y)
    ribs = (1 + np.cos(phase))**2 / 4
    weight = np.sin(np.pi * np.clip((y-10)/165, 0, 1))**.72
    weight[len(outside)+len(profile):] = 0
    rings[:, :, 0] += 2.3*weight*ribs*np.cos(theta)
    rings[:, :, 2] -= 2.3*weight*ribs*np.sin(theta)
    # Deform both walls and the return around the rim, preserving the pouring edge.
    spout = np.clip((y-176)/44, 0, 1)**2 * np.exp(-6.8*(1+np.cos(theta)))
    rings[:, :, 0] -= 33*spout
    rings[:, :, 2] *= 1-.27*spout
    rings[:, :, 1] += 12*spout
    geom = skin(rings*.001)
    edge = len(outside)+len(profile)+4
    tint = np.ones_like(rings) * srgb("146064")
    pigment = .88 + .16*np.sin(theta*3+y*.023) + .27*ribs*weight
    tint *= pigment[..., None]
    tint[edge:] = srgb("a7c7b9")
    tint[edge-3:edge] = srgb("80b4a0")
    tint[:7] = srgb("b58157")
    colors = np.vstack((tint.reshape(-1, 3), tint[0, 0], tint[-1, 0]))
    pot.add("Pitcher", geom, rough=.23, tint=colors)
    # Cross section of the strap becomes wide at the thumb rest and narrow at the waist.
    controls = [(39,190,11.8,8.5), (45,190,12.7,8.4), (52,193,12.5,8), (65,199,13,7.8), (85,202,13.3,7),
                (101,197,13,6.6), (110,185,12,6.2), (113,168,11.3,6.1), (112,149,10.6,6),
                (106,130,10,5.9), (95,113,9.8,6.5), (84,102,10,7), (77,98,11,8), (72.8,97.3,11.5,9)]
    x, y, w, h = eased(controls, 6).T
    strap = sweep(np.column_stack((x, y, np.zeros(len(x)))), w, h, sides=32,
                  power=2.65, guide=[0, 0, 1])
    pot.add("Handle", skin(strap*.001), "#124e52", .22)
    return pot


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Build a fluted pitcher with a hollow neck and handle")
    cli.add_argument("out", type=Path)
    p = cli.parse_args().out
    make().save(p)
    print(p)
