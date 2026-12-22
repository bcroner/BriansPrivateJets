"""1976 standard atmosphere to 65,617 ft."""
import math
G, RHO0, P0, T0, R, GAM = 32.174, 0.0023769, 2116.22, 518.67, 1716.49, 1.4

def isa(h):
    """Return (rho slug/ft3, p psf, T degR, a ft/s, mu slug/ft-s) at altitude h ft."""
    if h <= 36089:
        t = 1 - h / 145442.0
        T, p = T0 * t, P0 * t ** 5.25588
    else:
        T = 389.97
        p = P0 * 0.223361 * math.exp(-(h - 36089) / 20806.0)
    rho = p / (R * T)
    mu = 3.62e-7 * (T / T0) ** 1.5 * (T0 + 198.72) / (T + 198.72)
    return rho, p, T, math.sqrt(GAM * R * T), mu
