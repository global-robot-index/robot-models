from gri_models.review.references import upstream_renders


def test_download_directory_does_not_imply_maker_attribution(tmp_path):
    source = tmp_path / 'arm.zip'
    source.touch()
    entry = {'src': f'file:{source}', 'access': 'maker-cad'}
    (tmp_path / 'another-series.png').write_bytes(b'x' * 30_000)
    assert upstream_renders(entry) == []
    (tmp_path / 'arm.png').write_bytes(b'y' * 30_000)
    assert upstream_renders(entry) == []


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
