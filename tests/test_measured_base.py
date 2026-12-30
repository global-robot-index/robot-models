"""Focused tests for the base footprint measurement in gri_models/review/evidence.py::measured.

Multi-root static STEP assemblies must not report the whole-robot width x depth as
base_footprint_m; only bodies explicitly designated as 'base' in m['parts'] count, and only
when some (but not all) roots are designated. A single static piece with no moving joints is
not a base either; articulated single-root models keep the existing measurement.
"""
from __future__ import annotations

import numpy as np
import pytest

from gri_models.review.evidence import measured


def _box(cx, cy, cz, wx, wy, wz):
    """8 corner vertices of a box centred at (cx, cy, cz)."""
    hx, hy, hz = wx / 2, wy / 2, wz / 2
    return np.array([
        [cx - hx, cy - hy, cz - hz],
        [cx + hx, cy - hy, cz - hz],
        [cx - hx, cy + hy, cz - hz],
        [cx + hx, cy + hy, cz - hz],
        [cx - hx, cy - hy, cz + hz],
        [cx + hx, cy - hy, cz + hz],
        [cx - hx, cy + hy, cz + hz],
        [cx + hx, cy + hy, cz + hz],
    ], dtype=float)


def _m(bodies, parts, joints, category='industrial-arm', height_m=0.5, size_m=(1.0, 0.2, 0.5)):
    return {'height_m': height_m, 'size_m': list(size_m), 'bodies': bodies, 'parts': parts,
            'joints': joints, 'category': category}


def test_labelled_base_static_arm_excludes_overhanging_arm():
    # static arm: a labelled base (0.19 m x 0.19 m) plus a long overhanging arm, both roots
    base = _box(0, 0.05, 0, 0.19, 0.1, 0.19)
    arm = _box(1.5, 0.2, 0, 1.0, 0.1, 0.1)  # sticks out to x = 2.0
    V = np.vstack([base, arm])
    pieces = [{'start': 0, 'count': len(base), 'node': 'b0'},
              {'start': len(base), 'count': len(arm), 'node': 'b1'}]
    m = _m(
        bodies=[{'node': 'b0', 'name': 'Base', 'part': 'base', 'parent': None},
                {'node': 'b1', 'name': 'Arm', 'part': 'arm', 'parent': None}],
        parts=[{'part': 'base', 'nodes': ['b0']}, {'part': 'arm', 'nodes': ['b1']}],
        joints=[],  # static, no moving joints
    )
    out = measured(V, m, pieces)
    assert out['base_footprint_m'] == pytest.approx([0.19, 0.19])
    assert 'labelled base component(s) only' in out['base_footprint_note']
    assert 'Base' in out['base_footprint_note']


@pytest.mark.parametrize('part', ['arm', 'base'])
def test_undifferentiated_static_model_omits_base_fields(part):
    b0 = _box(0, 0, 0, 0.2, 0.2, 0.2)
    b1 = _box(1, 0, 0, 0.2, 0.2, 0.2)
    V = np.vstack([b0, b1])
    pieces = [{'start': 0, 'count': len(b0), 'node': 'b0'},
              {'start': len(b0), 'count': len(b1), 'node': 'b1'}]
    m = _m(
        bodies=[{'node': 'b0', 'name': 'Part0', 'part': part, 'parent': None},
                {'node': 'b1', 'name': 'Part1', 'part': part, 'parent': None}],
        parts=[{'part': part, 'nodes': ['b0', 'b1']}],
        joints=[],
    )
    out = measured(V, m, pieces)
    assert 'base_footprint_m' not in out
    assert 'base_footprint_note' not in out


def test_articulated_single_root_keeps_base_measurement():
    # single root with moving joints: existing behaviour preserved
    base = _box(0, 0.1, 0, 0.4, 0.2, 0.3)  # footprint 0.4 m x 0.3 m
    V = base
    pieces = [{'start': 0, 'count': len(base), 'node': 'b0'}]
    m = _m(
        bodies=[{'node': 'b0', 'name': 'Base', 'part': 'base', 'parent': None}],
        parts=[{'part': 'base', 'nodes': ['b0']}],
        joints=[{'name': 'j1', 'type': 'revolute', 'origin': [0, 0.2, 0], 'axis': [0, 1, 0], 'depth': 2},
                {'name': 'j2', 'type': 'revolute', 'origin': [0, 0.5, 0], 'axis': [0, 1, 0], 'depth': 3}],
    )
    out = measured(V, m, pieces)
    assert out['base_footprint_m'] == pytest.approx([0.4, 0.3])
    assert 'root link only' in out['base_footprint_note']
    assert 'Base' in out['base_footprint_note']
