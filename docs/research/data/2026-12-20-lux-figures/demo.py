"""Recalculate the public teaching examples separately from the benchmark aggregates."""

import csv
from math import cos, sin, pi


def loss_filter(q):
    def power(f, phase, r):
        return (1 - r) ** 2 / ((1 - r) ** 2 + 4 * r * sin((f + phase) / 2) ** 2)

    fs = (-0.8 + 1.6 * i / 120 for i in range(121))
    return sum((power(f, 1.3 * q[0] - 0.65, 0.70 + 0.27 * q[1]) - power(f, 0, 0.9)) ** 2 for f in fs) / 121


def loss_router(q):
    r = 0.1 + 0.8 * q[1]
    return 1 - 4 * r * (1 - r) * sin(2 * pi * q[0] - pi) ** 2


def loss_sensor(q):
    d = 2.6 * (q[0] - q[1])
    return (0.1 + 0.9 * (0.1 * cos(d) ** 2 + 10 * sin(d) ** 2)) / max(0.025, cos(2.6 * q[1] - 1.3) ** 2)


def gradient(q, fn):
    result = []
    for j in range(len(q)):
        u, v = q.copy(), q.copy()
        u[j] += 1e-5
        v[j] -= 1e-5
        result.append((fn(u) - fn(v)) / 2e-5)
    return result


def move(q, g, h):
    return [max(0, min(1, x - h * d)) for x, d in zip(q, g, strict=True)]


def descend(q, fn, h, n):
    path = [q]
    for _ in range(n):
        g = gradient(q, fn)
        for k in range(27):
            b = move(q, g, h / 2**k)
            if fn(b) < fn(q) - 1e-13:
                path.append(b)
                q = b
                break
        else:
            break
        if fn(q) < 1e-11:
            break
    return path


def valley(q):
    c, s = cos(0.62), sin(0.62)
    x, y = q[0] - 0.52, q[1] - 0.5
    u, v = x * c + y * s, y * c - x * s
    return 0.03 + 0.5 * ((v - 0.03 * sin(4 * u)) / 0.05) ** 2 + 0.5 * ((u - 0.24) / 0.34) ** 2


def coordinates(coupled):
    c, s = cos(0.52), sin(0.52)
    a, b, d = 0.3 * c * c + 0.05 * s * s, 0.25 * s * c, 0.3 * s * s + 0.05 * c * c
    off = b * (a + d) if coupled else 0
    q = [0.52 - 0.33 * cos(0.62) - 0.14 * sin(0.62), 0.5 - 0.33 * sin(0.62) + 0.14 * cos(0.62)]
    path = [q]
    for _ in range(22):
        x, y = gradient(q, valley)
        q = move(q, [(a * a + b * b) * x + off * y, off * x + (b * b + d * d) * y], 0.07 if coupled else 0.1)
        path.append(q)
    return path


if __name__ == "__main__":
    f = descend([1.1 / 1.3, 0.04 / 0.27], loss_filter, 0.8, 180)
    r = descend([f[-1][0] + 0.1, 0.82, 0.45, 0.38], loss_router, 0.02, 230)
    t = descend([2.3 / 2.6, 1.75 / 2.6], loss_sensor, 0.022, 240)
    with open("demos.csv", "w") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["illustration", "step", "q1", "q2", "q3", "q4", "loss"])
        for name, path, fn in [
            ("filter", f, loss_filter),
            ("router", r, loss_router),
            ("sensor", t, loss_sensor),
            ("diagonal", coordinates(False), valley),
            ("coupled", coordinates(True), valley),
        ]:
            for i, q in enumerate(path):
                w.writerow([name, i, *q, *([""] * (4 - len(q))), fn(q)])
            print(name, len(path) - 1, fn(path[-1]))
