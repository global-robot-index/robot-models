"""Small CPU z-buffer rasteriser (numpy only) for review renders.

The painter's algorithm drew long thin triangles in the wrong order (slivers across a camera face,
fingers cut by the body behind them) and reviewers rightly took that for broken meshes. Here every
pixel keeps the nearest surface. Small triangles are sampled on a barycentric grid finer than a
pixel; large ones are filled pixel by pixel inside their bounding box.

raster_fast.c does the same in compiled code (seconds instead of minutes for one review packet). It is
built once with the system compiler into the user cache; GRI_RASTER=numpy or a missing compiler falls
back to numpy. tests/test_raster.py compares the two.
"""
from __future__ import annotations

import ctypes
import hashlib
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np

STEP = 0.6          # max sample spacing along an edge, pixels
BIG = 24.0          # triangles with a longer edge (px) are filled per pixel
CHUNK = 6_000_000   # samples per batch


@lru_cache(maxsize=1)
def _compiled():
    """The compiled rasteriser, or None. The file name carries the source hash, so an edit rebuilds it."""
    if os.environ.get('GRI_RASTER') == 'numpy':
        return None
    src = Path(__file__).with_name('raster_fast.c')
    try:
        lib = Path.home() / '.cache' / 'gri-models' / f'raster-{hashlib.sha256(src.read_bytes()).hexdigest()[:16]}.so'
        if not lib.exists():
            lib.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=lib.parent) as d:
                tmp = Path(d) / 'raster.so'
                subprocess.run(['cc', '-O3', '-ffp-contract=off', '-shared', '-fPIC', '-o', str(tmp), str(src), '-lm'],
                               check=True, capture_output=True, timeout=300)
                os.replace(tmp, lib)
        fn = ctypes.CDLL(str(lib)).gri_zbuffer
    except (OSError, subprocess.SubprocessError, AttributeError):
        return None
    f8 = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS')
    fn.argtypes = [f8, f8, f8, ctypes.c_int64, ctypes.c_int64, ctypes.c_int64, ctypes.c_double, ctypes.c_double, f8,
                   np.ctypeslib.ndpointer(np.int64, flags='C_CONTIGUOUS')]
    fn.restype = None
    return fn


def _grid(k: int) -> np.ndarray:
    i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij')
    keep = (i + j) <= k
    a, b = i[keep] / k, j[keep] / k
    return np.stack([a, b, 1 - a - b], 1)


def zbuffer(px: np.ndarray, py: np.ndarray, pz: np.ndarray, rgb: np.ndarray, W: int, H: int,
            bg: np.ndarray, with_mask: bool = False):
    """px, py, pz: (n, 3) pixel x, pixel y (row, top = 0) and depth (larger = nearer) per vertex;
    rgb: (n, 3) float colour per triangle. Returns an (H, W, 3) float image, plus an (H, W) bool
    mask of covered pixels when with_mask is set."""
    fn = _compiled()
    if fn:
        zb, tb = np.empty(H * W), np.full(H * W, -1, np.int64)
        fn(*(np.ascontiguousarray(a, np.float64) for a in (px, py, pz)), len(px), W, H, STEP, BIG, zb, tb)
        img, hit = np.empty((H * W, 3)), tb >= 0
        img[:] = bg
        img[hit] = rgb[tb[hit]]
        return (img.reshape(H, W, 3), hit.reshape(H, W)) if with_mask else img.reshape(H, W, 3)
    flat_all, z_all, t_all = [], [], []
    inside = (px.max(1) >= 0) & (px.min(1) < W) & (py.max(1) >= 0) & (py.min(1) < H)
    e = np.stack([np.hypot(px[:, 1] - px[:, 0], py[:, 1] - py[:, 0]),
                  np.hypot(px[:, 2] - px[:, 1], py[:, 2] - py[:, 1]),
                  np.hypot(px[:, 0] - px[:, 2], py[:, 0] - py[:, 2])], 1).max(1)
    small = inside & (e <= BIG)
    ks = np.maximum(1, np.ceil(e / STEP)).astype(int)
    for k in np.unique(ks[small]):
        B = _grid(int(k))
        ids = np.nonzero(small & (ks == k))[0]
        per = max(1, CHUNK // len(B))
        for s in range(0, len(ids), per):
            t = ids[s:s + per]
            X = B @ px[t].T          # (m, nt)
            Y = B @ py[t].T
            Z = B @ pz[t].T
            c, r = np.rint(X).astype(np.int64), np.rint(Y).astype(np.int64)
            ok = (c >= 0) & (c < W) & (r >= 0) & (r < H)
            flat_all.append((r * W + c)[ok])
            z_all.append(Z[ok])
            t_all.append(np.broadcast_to(t, X.shape)[ok])
    for t in np.nonzero(inside & (e > BIG))[0]:
        x, y, z = px[t], py[t], pz[t]
        c0, c1 = max(int(np.floor(x.min())), 0), min(int(np.ceil(x.max())), W - 1)
        r0, r1 = max(int(np.floor(y.min())), 0), min(int(np.ceil(y.max())), H - 1)
        if c1 < c0 or r1 < r0:
            continue
        gx, gy = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
        gx, gy = gx.ravel().astype(float), gy.ravel().astype(float)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-12:
            continue
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        g = 1 - a - b
        ok = (a >= -1e-6) & (b >= -1e-6) & (g >= -1e-6)
        if not ok.any():
            continue
        flat_all.append(gy[ok].astype(np.int64) * W + gx[ok].astype(np.int64))
        z_all.append((a * z[0] + b * z[1] + g * z[2])[ok])
        t_all.append(np.full(int(ok.sum()), t))
    img = np.empty((H * W, 3))
    img[:] = bg
    hit = np.zeros(H * W, bool)
    if flat_all:
        flat, z, tid = np.concatenate(flat_all), np.concatenate(z_all), np.concatenate(t_all)
        o = np.lexsort((-z, flat))   # per pixel, nearest first
        flat, tid = flat[o], tid[o]
        first = np.ones(len(flat), bool)
        first[1:] = flat[1:] != flat[:-1]
        img[flat[first]] = rgb[tid[first]]
        hit[flat[first]] = True
    if with_mask:
        return img.reshape(H, W, 3), hit.reshape(H, W)
    return img.reshape(H, W, 3)
