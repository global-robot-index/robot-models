"""OpenUSD assembly checks on tiny local layers, without downloading a robot."""
import numpy as np
import pytest
from pxr import Usd, UsdGeom, UsdPhysics, UsdShade

from gri_models.importers.simready import load


def _stage(folder, pivot):
    path = folder / 'arm.usda'
    stage = Usd.Stage.CreateNew(str(path))
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, '/arm').GetPrim())
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.)
    mat = UsdShade.Material.Define(stage, '/arm/material')
    shader = UsdShade.Shader.Define(stage, '/arm/material/diffuse')
    shader.CreateIdAttr('UsdPreviewSurface')
    from pxr import Sdf
    shader.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set((.2, .4, .6))
    UsdGeom.Xform.Define(stage, '/arm/tool0/visuals')  # fixed empty frame
    for body in ('base', 'head'):
        link = UsdGeom.Xform.Define(stage, f'/arm/{body}')
        if body == 'head':
            link.AddTranslateOp().Set((0., 0., .2))
        mesh = UsdGeom.Mesh.Define(stage, f'/arm/{body}/visuals/cover')
        mesh.AddScaleOp().Set((.001, .001, .001))
        mesh.CreatePointsAttr([(0., 0., 0.), (10., 0., 0.), (0., 5., 0.)])
        mesh.CreateFaceVertexCountsAttr([3])
        mesh.CreateFaceVertexIndicesAttr([0, 1, 2])
        UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
        guide = UsdGeom.Mesh.Define(stage, f'/arm/{body}/collision')
        guide.CreatePurposeAttr('guide')
    joint = UsdPhysics.RevoluteJoint.Define(stage, '/arm/joint')
    joint.CreateBody0Rel().SetTargets(['/arm/base'])
    joint.CreateBody1Rel().SetTargets(['/arm/head'])
    joint.CreateLocalPos0Attr((0., 0., pivot))
    joint.CreateAxisAttr('Y')
    joint.CreateLowerLimitAttr(-90.)
    joint.CreateUpperLimitAttr(90.)
    stage.GetRootLayer().Save()
    return path


def test_assembled_pose_and_visual_units(tmp_path):
    robot = load(_stage(tmp_path, .2))
    assert len(robot.bodies) == 2
    head = robot.body('head')
    assert head.parent == 'base'
    cover, = head.pieces
    np.testing.assert_allclose(cover.v[1], [.01, 0., .2])
    np.testing.assert_allclose(cover.rgba, [.2, .4, .6, 1.])
    joint, = robot.joints
    np.testing.assert_allclose(joint.axis, [0., 1., 0.])
    np.testing.assert_allclose(joint.limit, [-np.pi / 2, np.pi / 2])


def test_misaligned_joint_frames_are_not_silently_combined(tmp_path):
    with pytest.raises(ValueError, match='pivot'):
        load(_stage(tmp_path, .19))
