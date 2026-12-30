"""Identical geometry on two successive links (Epson SCARA j3_link / j4_link) renders once."""
from types import SimpleNamespace

import numpy as np
import pytest

from gri_models.ir import Body, Joint, Piece, RobotIR
from gri_models.processing import split


def _v(z: float) -> np.ndarray:
    return np.array([[0, 0, z], [0.1, 0, z], [0, 0.1, z], [0, 0, z + 0.1]], dtype=float)


def _f() -> np.ndarray:
    return np.array([[0, 1, 2], [0, 2, 3], [1, 2, 3], [0, 1, 3]], dtype=np.int64)


def _piece(z: float, rgba=(0.4, 0.5, 0.6, 1.0)) -> Piece:
    return Piece(_v(z), _f(), np.asarray(rgba, dtype=float))


def make_ir(parent: list[Piece], child: list[Piece], downstream: bool = True) -> RobotIR:
    """base -> j3_link -> j4_link -> j5_link, each pair joined, j3/j4 geometry as given."""
    bodies = [
        Body(key='b0', name='base_link', parent=None, origin=np.zeros(3), pieces=[_piece(0.0, (0.1, 0.1, 0.1, 1.0))]),
        Body(key='b1', name='j3_link', parent='b0', origin=np.array([0.0, 0, 0.2]), pieces=parent),
        Body(key='b2', name='j4_link', parent='b1', origin=np.array([0.0, 0, 0.3]), pieces=child),
    ]
    joints = [
        Joint(name='j3', type='revolute', parent='b0', child='b1', origin=np.array([0.0, 0, 0.2]), axis=np.array([0.0, 0, 1.0])),
        Joint(name='j4', type='revolute', parent='b1', child='b2', origin=np.array([0.0, 0, 0.3]), axis=np.array([0.0, 0, 1.0])),
    ]
    if downstream:
        bodies.append(Body(key='b3', name='j5_link', parent='b2', origin=np.array([0.0, 0, 0.4]),
                           pieces=[_piece(0.5, (0.9, 0.2, 0.2, 1.0))]))
        joints.append(Joint(name='j5', type='prismatic', parent='b2', child='b3',
                            origin=np.array([0.0, 0, 0.4]), axis=np.array([0.0, 0, 1.0])))
    return RobotIR(bodies=bodies, joints=joints, up='z')


PAIR = {'parent': 'j3_link', 'child': 'j4_link'}


def identical() -> RobotIR:
    p, c = _piece(0.2), _piece(0.2)
    return make_ir([p], [Piece(c.v.copy(), c.f.copy(), c.rgba.copy())])


def test_success_clears_parent_and_keeps_both_links_and_joints():
    ir = identical()
    child_before = [Piece(p.v.copy(), p.f.copy(), p.rgba.copy()) for p in ir.body('b2').pieces]
    joints_before = [(j.name, j.type, j.parent, j.child, j.origin.copy(), j.axis.copy()) for j in ir.joints]
    keys_before = [b.key for b in ir.bodies]

    split.shared_visual(ir, PAIR)

    assert ir.body('b1').pieces == []
    got = [Piece(p.v, p.f, p.rgba) for p in ir.body('b2').pieces]
    assert len(got) == len(child_before)
    for a, b in zip(got, child_before):
        np.testing.assert_array_equal(a.v, b.v)
        np.testing.assert_array_equal(a.f, b.f)
        np.testing.assert_array_equal(a.rgba, b.rgba)
    assert len(ir.body('b3').pieces) == 1  # downstream link untouched
    assert [b.key for b in ir.bodies] == keys_before  # both links stay in the model
    assert [(j.name, j.type, j.parent, j.child) for j in ir.joints] == \
           [(n, t, p, c) for n, t, p, c, _, _ in joints_before]
    for j, (n, t, p, c, o, ax) in zip(ir.joints, joints_before):
        np.testing.assert_array_equal(j.origin, o)
        np.testing.assert_array_equal(j.axis, ax)
    assert len(ir.notes) == 1
    assert 'j3_link' in ir.notes[0] and 'j4_link' in ir.notes[0]
    assert 'kept' in ir.notes[0]


@pytest.mark.parametrize('corrupt, match', [
    # not a direct kinematic parent/child
    (lambda ir, pair: (ir, {'parent': 'base_link', 'child': 'j4_link'}), 'not a direct child'),
    (lambda ir, pair: (ir, {'parent': 'j4_link', 'child': 'j3_link'}), 'not a direct child'),
    # unknown names and malformed opt
    (lambda ir, pair: (ir, {'parent': 'missing', 'child': 'j4_link'}), 'no body named'),
    (lambda ir, pair: (ir, {'child': 'j4_link'}), 'requires exactly'),
    (lambda ir, pair: (ir, {**PAIR, 'why': 'x'}), 'requires exactly'),
    (lambda ir, pair: (ir, None), 'requires exactly'),
    # empty geometry on either side
    (lambda ir, pair: (make_ir([], [ir.body('b2').pieces[0]]), pair), 'nonempty geometry'),
    (lambda ir, pair: (make_ir([ir.body('b1').pieces[0]], []), pair), 'nonempty geometry'),
    # different piece count
    (lambda ir, pair: (make_ir([ir.body('b1').pieces[0]], [ir.body('b2').pieces[0]] * 2), pair), 'has 1 piece'),
    # identical faces but moved in world space
    (lambda ir, pair: (make_ir([ir.body('b1').pieces[0]], [_piece(0.25)]), pair), 'does not exactly match'),
    # same vertices, faces in another order
    (lambda ir, pair: (make_ir([ir.body('b1').pieces[0]],
                               [Piece(_piece(0.2).v.copy(), _f()[::-1].copy(), _piece(0.2).rgba.copy())]), pair),
     'does not exactly match'),
    # same geometry, different colour
    (lambda ir, pair: (make_ir([ir.body('b1').pieces[0]], [_piece(0.2, (0.7, 0.5, 0.6, 1.0))]), pair), 'does not exactly match'),
])
def test_mismatch_fails_without_changing_the_ir(corrupt, match):
    ir = identical()
    before = [(b.key, b.name, [Piece(p.v.copy(), p.f.copy(), p.rgba.copy()) for p in b.pieces]) for b in ir.bodies]
    got, pair = corrupt(ir, dict(PAIR))
    with pytest.raises(ValueError, match=match):
        split.shared_visual(got, pair)
    # a failed check must leave the model exactly as it was
    if got is ir:
        after = [(b.key, b.name, b.pieces) for b in ir.bodies]
        assert [a[0] for a in after] == [a[0] for a in before]
        for (k, n, p), (_, _, b) in zip(before, [(x[0], x[1], x[2]) for x in after]):
            np.testing.assert_array_equal(p[0].v, b[0].v)


def test_build_hooks_the_check_right_after_load_ir(monkeypatch):
    from gri_models import build
    from gri_models.processing import split as split_mod

    pair = dict(PAIR)
    ir = identical()
    calls = []

    class Sentinel(Exception):
        pass

    monkeypatch.setattr(build, 'resolve', lambda src: SimpleNamespace())
    monkeypatch.setattr(build, 'load_ir', lambda res, opts: ir)
    monkeypatch.setattr(build, 'normalize', SimpleNamespace(normalize=lambda *a, **k: (_ for _ in ()).throw(Sentinel())))
    monkeypatch.setattr(split_mod, 'shared_visual', lambda g, p: calls.append((g, p)))

    entry = {'gri': 't', 'cat': 'arm', 'src': 'file:x', 'opts': {'shared_visual': pair}}
    with pytest.raises(Sentinel):
        build.build(entry, render=False)
    assert calls == [(ir, pair)]


def test_build_without_the_opt_never_calls_it(monkeypatch):
    from gri_models import build
    from gri_models.processing import split as split_mod

    ir = identical()
    called = []

    class Sentinel(Exception):
        pass

    monkeypatch.setattr(build, 'resolve', lambda src: SimpleNamespace())
    monkeypatch.setattr(build, 'load_ir', lambda res, opts: ir)
    monkeypatch.setattr(build, 'normalize', SimpleNamespace(normalize=lambda *a, **k: (_ for _ in ()).throw(Sentinel())))
    monkeypatch.setattr(split_mod, 'shared_visual', lambda g, p: called.append(1))

    with pytest.raises(Sentinel):
        build.build({'gri': 't', 'cat': 'arm', 'src': 'file:x', 'opts': {}}, render=False)
    assert called == []
