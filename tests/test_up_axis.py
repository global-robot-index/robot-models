import numpy as np
import pytest

from gri_models.processing.normalize import to_yup


@pytest.mark.parametrize('up,vec', [('y', (0, 1, 0)), ('z', (0, 0, 1)), ('-z', (0, 0, -1)), ('-y', (0, -1, 0)), ('x', (1, 0, 0)), ('-x', (-1, 0, 0))])
def test_named_axis_points_up_and_nothing_is_mirrored(up, vec):
    assert np.allclose(to_yup(np.array(vec, float), up), (0, 1, 0))
    assert np.isclose(np.linalg.det(to_yup(np.eye(3), up)), 1.0)
