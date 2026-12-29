import numpy as np
import trimesh

from gri_models.importers.step import drop_stray


def test_lone_long_triangle_goes_and_a_long_plate_stays():
    ball = trimesh.creation.icosphere(subdivisions=2)
    v = np.vstack([ball.vertices, [[0, 0, 30.0]]])
    f = np.vstack([ball.faces, [[0, 1, len(v) - 1]]])
    out, n = drop_stray(f, v)
    assert n == 1 and len(out) == len(ball.faces)
    box = trimesh.creation.box((10, 1, 1))
    both = trimesh.util.concatenate([ball, box])
    assert drop_stray(both.faces, both.vertices)[1] == 0
