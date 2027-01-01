from gri_models.review.references import upstream_renders


def test_ros_mesh_textures_are_not_robot_renders(tmp_path):
    source = tmp_path / 'arm.urdf'
    source.touch()
    entry = {'src': f'file:{source}'}
    (tmp_path / 'Joint1.DAE').touch()
    (tmp_path / 'joint1.png').write_bytes(b'a' * 30_000)
    assert upstream_renders(entry) == []
    render = tmp_path / 'robot.png'
    render.write_bytes(b'b' * 30_000)
    assert upstream_renders(entry) == [render]
