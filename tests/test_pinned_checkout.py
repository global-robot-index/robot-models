import subprocess

from gri_models.sources import resolve


def test_same_pin_can_be_read_while_index_is_locked(tmp_path, monkeypatch):
    monkeypatch.setattr(resolve, 'CACHE', tmp_path)
    repo = tmp_path / 'git' / 'https-example-org-robots'
    repo.mkdir(parents=True)

    def git(*args):
        return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()

    git('init', '-q')
    pins = []
    for name in ('first', 'second'):
        (repo / 'model.urdf').write_text(name)
        git('add', 'model.urdf')
        git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
            '-c', 'commit.gpgsign=false', 'commit', '-qm', name)
        pins.append(git('rev-parse', 'HEAD'))

    def source(pin):
        return resolve.resolve(f'git:https://example.org/robots@{pin}:model.urdf')

    assert source(pins[0]).path.read_text() == 'first'
    (repo / '.git' / 'index.lock').touch()
    assert source(pins[0]).commit == pins[0]
