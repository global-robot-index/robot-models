"""A coloured insert can share a point with the housing but must not tint it."""
import numpy as np
import pytest

from gri_models.ir import Body, Piece, RobotIR
from gri_models.processing.split import colour_component


def test_finish_preserves_the_complete_surface_and_rejects_a_different_insert():
    # Two triangular panels, sharing vertex zero but no edges.
    p = Piece(np.array([[0., 0, 0], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]]),
              np.array([[0, 1, 2], [0, 3, 4]]), np.ones(4))
    b = Body('case', 'case', None, np.zeros(3), [p])
    ir = RobotIR([b], [])
    rule = dict(body='case', faces=1, bounds_m=[[0, 0, 0], [1, 1, 0]],
                rgba=[.15, .15, .15, 1], why='Blank display insert')
    with pytest.raises(ValueError):
        colour_component(ir, dict(rule, bounds_m=[[0, 0, 0], [1, 1.0001, 0]]))
    assert b.pieces == [p]
    colour_component(ir, rule)
    case, panel = b.pieces
    np.testing.assert_array_equal(case.rgba, p.rgba)
    np.testing.assert_array_equal(panel.rgba, rule['rgba'])
    np.testing.assert_array_equal(np.vstack([panel.v[panel.f], case.v[case.f]]), p.v[p.f])
