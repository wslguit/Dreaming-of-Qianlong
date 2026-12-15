def match(t):
    p, a, m, h, d, z = shot8(t)
    k = 1 - ease(t, 0.02, 0.53)
    a.z += 1.3 * t + 10.1 * k
    return p, a, m * (0.96 - 0.107 * sin(pi * t) - 0.105 * t + 0.082 * k), h, (p - a).length, z


reframe(18, match)
