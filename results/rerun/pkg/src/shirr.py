"""Spherical-harmonic irradiance (Ramamoorthi and Hanrahan, SIGGRAPH 2001, Eq. 3, 10 and 13) and a brute-force reference.

Reimplemented from the paper's equations; no code is copied from the author's unlicensed prefilter.c.
"""
import itertools

import numpy as np

K00, K1, K2, K20, K22 = 0.282095, 0.488603, 1.092548, 0.315392, 0.546274
C1, C2, C3, C4, C5 = 0.429043, 0.511664, 0.743125, 0.886227, 0.247708
NAMES = ["L00", "L1-1", "L10", "L11", "L2-2", "L2-1", "L20", "L21", "L22"]


def read_pfm(path):
    with open(path, "rb") as f:
        if f.readline().strip() != b"PF":
            raise ValueError(f"{path}: not a 3-channel PFM")
        w, h = (int(t) for t in f.readline().split())
        scale = float(f.readline())
        data = np.frombuffer(f.read(w * h * 12), dtype="<f4" if scale < 0 else ">f4")
    if data.size != w * h * 3:
        raise ValueError(f"{path}: truncated")
    # PFM stores rows bottom to top; row 0 of the result is the top of the image.
    return data.reshape(h, w, 3)[::-1].astype(np.float64)


def angular_map(w):
    """Unit directions (w, w, 3), solid angles (w, w) and validity mask of a w x w angular map."""
    i, j = np.meshgrid(np.arange(w, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
    v = (w / 2 - i) / (w / 2)
    u = (j - w / 2) / (w / 2)
    r = np.hypot(u, v)
    theta, phi = np.pi * r, np.arctan2(v, u)
    d = np.stack([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)], axis=-1)
    # np.sinc(r) is sin(pi r) / (pi r), which is sin(theta) / theta here.
    domega = (2 * np.pi / w) ** 2 * np.sinc(r)
    return d, domega, r <= 1.0


def sh9(d):
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    return np.stack([np.full_like(x, K00), K1 * y, K1 * z, K1 * x, K2 * x * y, K2 * y * z,
                     K20 * (3 * z * z - 1), K2 * x * z, K22 * (x * x - y * y)], axis=-1)


def prefilter(img):
    """Eq. 10: 9 lighting coefficients per channel, shape (9, channels)."""
    d, domega, mask = angular_map(img.shape[0])
    return sh9(d[mask]).T @ (img[mask] * domega[mask][:, None])


def irradiance9(L, n):
    """Eq. 13 at unit normals n (N, 3) from coefficients L (9, C); returns (N, C)."""
    x, y, z = n[:, 0:1], n[:, 1:2], n[:, 2:3]
    L00, L1m1, L10, L11, L2m2, L2m1, L20, L21, L22 = L
    return (C1 * L22 * (x * x - y * y) + C3 * L20 * z * z + C4 * L00 - C5 * L20
            + 2 * C1 * (L2m2 * x * y + L21 * x * z + L2m1 * y * z)
            + 2 * C2 * (L11 * x + L1m1 * y + L10 * z))


def aggregate(img, k):
    """k x k pixel blocks: summed L dOmega (B, C) and the solid-angle-weighted mean direction (B, 3)."""
    w = img.shape[0]
    d, domega, mask = angular_map(w)
    wt = np.where(mask, domega, 0.0)
    pad = (-w) % k

    def blocks(a):
        a = np.pad(a, [(0, pad), (0, pad)] + [(0, 0)] * (a.ndim - 2))
        m = a.shape[0] // k
        return a.reshape(m, k, m, k, *a.shape[2:]).sum(axis=(1, 3))

    power = blocks(img * wt[..., None])
    dirs = blocks(d * wt[..., None])
    keep = blocks(wt) > 0
    dirs = dirs[keep]
    return dirs / np.linalg.norm(dirs, axis=1, keepdims=True), power[keep]


def reference_irradiance(dirs, power, normals):
    """Brute-force E(n) = sum over blocks of (L dOmega) max(n.w, 0)."""
    out = np.empty((normals.shape[0], power.shape[1]))
    chunk = max(1, int(2e7 // dirs.shape[0]))
    for s in range(0, normals.shape[0], chunk):
        out[s:s + chunk] = np.maximum(normals[s:s + chunk] @ dirs.T, 0.0) @ power
    return out


def normals_grid(res):
    d, domega, mask = angular_map(res)
    return d[mask], domega[mask]


def total_intensity(img):
    _, domega, mask = angular_map(img.shape[0])
    return (img[mask] * domega[mask][:, None]).sum(axis=0)


def error_stats(img, normal_res=128, block=4):
    """Average and maximum |E9 - Eref| / T over orientations, for the channel mean and for each channel."""
    signals = {"mean": img.mean(axis=2, keepdims=True), "rgb": img}
    n, wn = normals_grid(normal_res)
    out = {}
    for name, sig in signals.items():
        e9 = irradiance9(prefilter(sig), n)
        eref = reference_irradiance(*aggregate(sig, block), n)
        err = np.abs(e9 - eref) / total_intensity(sig)
        out[name] = {"average": ((err * wn[:, None]).sum(axis=0) / wn.sum()).tolist(),
                     "maximum": err.max(axis=0).tolist(),
                     "min_e9_over_T": (e9 / total_intensity(sig)).min(axis=0).tolist()}
    return out


def brightest_set(img, frac=0.01):
    """Indices (into the masked pixel list) of the brightest pixels covering frac of the solid angle, by channel mean."""
    _, domega, mask = angular_map(img.shape[0])
    inten, w = img[mask].mean(axis=1), domega[mask]
    order = np.argsort(-inten, kind="stable")
    cut = int(np.searchsorted(np.cumsum(w[order]), frac * w.sum())) + 1
    return order[:cut], inten, w


def concentration(img, frac=0.01):
    """Share of total intensity (channel mean) inside the brightest frac of solid angle."""
    top, inten, w = brightest_set(img, frac)
    return float((inten[top] * w[top]).sum() / (inten * w).sum())


def peak_to_mean(img):
    _, domega, mask = angular_map(img.shape[0])
    inten, w = img[mask].mean(axis=1), domega[mask]
    return float(inten.max() / ((inten * w).sum() / w.sum()))


def remove_brightest(img, frac=0.01):
    """Copy of img with the brightest frac of solid angle set to the solid-angle-weighted mean of the other pixels."""
    top, _, w = brightest_set(img, frac)
    _, _, mask = angular_map(img.shape[0])
    px = img[mask].copy()
    rest = np.ones(px.shape[0], bool)
    rest[top] = False
    px[top] = (px[rest] * w[rest][:, None]).sum(axis=0) / w[rest].sum()
    out = img.copy()
    out[mask] = px
    return out


def ranks(a):
    a = np.asarray(a, dtype=float)
    order = np.argsort(a, kind="stable")
    r = np.empty(len(a))
    r[order] = np.arange(1, len(a) + 1)
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    n = len(ra)
    return float(1 - 6 * ((ra - rb) ** 2).sum() / (n * (n * n - 1)))


def spearman_exact_p(rho, n):
    """One-sided exact p: share of the n! rank orders with rho at least as large (no ties)."""
    base = np.arange(1, n + 1)
    hits = total = 0
    for perm in itertools.permutations(base):
        total += 1
        r = 1 - 6 * ((base - np.array(perm)) ** 2).sum() / (n * (n * n - 1))
        hits += r >= rho - 1e-12
    return hits / total


def critical_rho(n, alpha=0.05):
    """Smallest attainable rho whose exact one-sided p is at most alpha, or None."""
    base = np.arange(1, n + 1)
    values = sorted({round(1 - 6 * ((base - np.array(p)) ** 2).sum() / (n * (n * n - 1)), 12)
                     for p in itertools.permutations(base)})
    ok = [v for v in values if spearman_exact_p(v, n) <= alpha]
    return min(ok) if ok else None
