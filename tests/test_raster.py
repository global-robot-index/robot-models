"""The compiled rasteriser must draw what the numpy one draws."""
import numpy as np
import pytest

from gri_models.review import raster


def scene(n=4000, seed=3):
    rng = np.random.default_rng(seed)
    centre = rng.uniform(-20, 320, (n, 1, 2))
    size = rng.choice([1.0, 6.0, 20.0, 90.0], (n, 1, 1), p=[0.5, 0.3, 0.15, 0.05])
    xy = centre + rng.uniform(-1, 1, (n, 3, 2)) * size
    z = rng.uniform(0, 100, (n, 1)) + rng.uniform(-1, 1, (n, 3))
    return xy[:, :, 0], xy[:, :, 1], z, rng.uniform(0, 1, (n, 3))


def test_same_picture_as_numpy(monkeypatch):
    if raster._compiled() is None:
        pytest.skip('no C compiler on this machine')
    px, py, pz, rgb = scene()
    a, am = raster.zbuffer(px, py, pz, rgb, 300, 280, np.zeros(3), with_mask=True)
    monkeypatch.setattr(raster, '_compiled', lambda: None)
    b, bm = raster.zbuffer(px, py, pz, rgb, 300, 280, np.zeros(3), with_mask=True)
    assert (am != bm).sum() <= 2
    assert (np.abs(a - b).max(2) > 0).mean() < 0.005


def test_nearest_surface_wins_and_empty_scene():
    tri = np.array([[10.0, 90.0, 10.0]]), np.array([[10.0, 10.0, 90.0]])
    px, py = np.repeat(tri[0], 2, 0), np.repeat(tri[1], 2, 0)
    pz = np.array([[1.0, 1, 1], [5.0, 5, 5]])
    img = raster.zbuffer(px, py, pz, np.array([[1.0, 0, 0], [0, 1.0, 0]]), 100, 100, np.zeros(3))
    assert img[20, 20].tolist() == [0, 1, 0] and img[95, 95].tolist() == [0, 0, 0]
    none = raster.zbuffer(np.empty((0, 3)), np.empty((0, 3)), np.empty((0, 3)), np.empty((0, 3)), 10, 10, np.ones(3))
    assert none.min() == 1


def test_numpy_fallback(monkeypatch):
    monkeypatch.setenv('GRI_RASTER', 'numpy')
    raster._compiled.cache_clear()
    try:
        assert raster._compiled() is None
    finally:
        raster._compiled.cache_clear()
