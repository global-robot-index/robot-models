import copy
import hashlib
import io
import json
import tarfile

import pytest

from gri_models import copyleft
from gri_models.policy import license_status
from gri_models.publish import gate
from gri_models.readmes import page


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
        content = b'Content coverage is independently reviewed.'
        member = tarfile.TarInfo('BUILD.md')
        member.size = len(content)
        archive.addfile(member, io.BytesIO(content))
    data = buffer.getvalue()
    (tmp_path / 'source.tar.gz').write_bytes(data)
    source = {
        'url': copyleft.SOURCE_BASE + 'sources/robot/source.tar.gz',
        'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data),
        'upstream_commit': 'a' * 40, 'upstream_file': 'robot/robot.urdf',
        'local_file': 'source.tar.gz',
    }
    class Opener:
        def open(self, url, timeout):
            return io.BytesIO(data)
    monkeypatch.setattr(copyleft.urllib.request, 'build_opener', lambda *args: Opener())
    provenance = {'commit': source['upstream_commit'], 'file': source['upstream_file']}
    return source, provenance, tmp_path


def manifest(bundle):
    source, provenance, cache = bundle
    public, receipt = copyleft.prepare(source, provenance, cache)
    return {
        'license_info': {'spdx': 'GPL-3.0', 'status': 'share-alike', 'file': 'LICENSE'},
        'provenance': provenance, 'corresponding_source': public,
        'corresponding_source_verification': receipt,
        'verification': {'status': 'auto-checked', 'checks': []},
        'fidelity': {'level': 3}, 'modes': [],
    }


def test_valid_and_global_policy_unchanged(bundle):
    m = manifest(bundle)
    assert license_status('GPL-3.0') == 'review'
    assert 'local_file' not in m['corresponding_source']
    assert copyleft.source_error(m) is None
    assert gate(m) is None
    text = page('robot', m, 'Robot', 'v1')
    assert 'Converted geometry is GPL-3.0' in text
    assert m['corresponding_source']['url'] in text


@pytest.mark.parametrize('field,value', [
    ('url', 'http://example.com/source.tar.gz'),
    ('url', 'https://example.com/source.tar.gz'),
    ('url', copyleft.SOURCE_BASE + '../source.tar.gz'),
    ('url', copyleft.SOURCE_BASE + 'source.tar.gz?token=secret'),
    ('sha256', 'A' * 64), ('sha256', 'a' * 63),
    ('sha256', 'b' * 64), ('bytes', 1), ('bytes', 10000),
    ('bytes', True), ('bytes', 0), ('bytes', '10'),
    ('upstream_commit', 'b' * 40), ('upstream_file', 'wrong.urdf'),
    ('local_file', '../source.tar.gz'), ('local_file', '/tmp/source.tar.gz'),
])
def test_bad_catalog_rejected(bundle, field, value):
    source, provenance, cache = bundle
    source[field] = value
    with pytest.raises(ValueError):
        copyleft.prepare(source, provenance, cache)


@pytest.mark.parametrize('field', copyleft.FIELDS + ('local_file',))
def test_missing_catalog_field(bundle, field):
    source, provenance, cache = bundle
    del source[field]
    with pytest.raises(ValueError):
        copyleft.prepare(source, provenance, cache)


def test_symlink_cannot_escape_cache(bundle, tmp_path):
    source, provenance, cache = bundle
    link = cache / 'escape.tar.gz'
    link.symlink_to(cache.parent / 'outside.tar.gz')
    source['local_file'] = link.name
    with pytest.raises(ValueError, match='escapes'):
        copyleft.prepare(source, provenance, cache)


def test_manifest_missing_tampered_or_stale(bundle):
    m = manifest(bundle)
    for field in ('corresponding_source', 'corresponding_source_verification'):
        bad = copy.deepcopy(m)
        del bad[field]
        assert gate(bad)
    for field, value in [('upstream_commit', 'b' * 40), ('upstream_file', 'other.urdf'),
                         ('sha256', 'b' * 64), ('bytes', 1000), ('local_file', '/private/secret')]:
        bad = copy.deepcopy(m)
        bad['corresponding_source'][field] = value
        assert gate(bad)
    m['license_info']['status'] = 'review'
    assert gate(m)


@pytest.mark.parametrize('remote', [b'x', b'x' * 1000, None])
def test_publish_rechecks_remote_even_with_receipt(bundle, monkeypatch, remote):
    m = manifest(bundle)
    class Opener:
        def open(self, url, timeout):
            if remote is None:
                raise OSError('offline')
            return io.BytesIO(remote)
    monkeypatch.setattr(copyleft.urllib.request, 'build_opener', lambda *args: Opener())
    assert copyleft.source_error(m) is None
    assert gate(m)


def test_same_size_bad_remote_hash(bundle, monkeypatch):
    m = manifest(bundle)
    class Opener:
        def open(self, url, timeout):
            return io.BytesIO(b'x' * m['corresponding_source']['bytes'])
    monkeypatch.setattr(copyleft.urllib.request, 'build_opener', lambda *args: Opener())
    assert 'SHA256' in gate(m)


def test_other_licences_unchanged():
    assert copyleft.source_error({'license_info': {'spdx': 'MIT'}}, remote=True) is None


def test_gates_require_explicit_source_coverage_review(bundle, monkeypatch):
    from gri_models.review import gates
    m = manifest(bundle)
    m.update(source='upstream', source_url='https://example.com', license='GPL-3.0', bytes=100)
    m['provenance']['ai'] = {'used': False}
    m['fidelity']['label'] = 'Engineering description'
    root = bundle[2]
    robot = root / 'robots' / 'robot'
    robot.mkdir(parents=True)
    (robot / 'manifest.json').write_text(json.dumps(m))
    (robot / 'LICENSE').write_text('GNU GENERAL PUBLIC LICENSE Version 3')
    review = root / 'review' / 'robot'
    review.mkdir(parents=True)
    (review / 'facts.json').write_text(json.dumps({
        'corresponding_source': {'metadata': m['corresponding_source'], 'inspection': 'ready'}}))
    (review / 'viewer-check.json').write_text('{"checks":[]}')
    notice = root / 'notice'
    notice.write_text('Used for: robot\n')
    monkeypatch.setattr(gates, 'ROOT', root)
    monkeypatch.setattr(gates, 'LICENCE_FILE', notice)
    monkeypatch.setattr(gates, 'basis_of', lambda key: None)
    criteria = {k: {'result': 'pass'} for k in ('licence_covers_asset', 'licence_permits_use')}
    evidence = {'model': 'reviewer', 'family': 'other', 'result': {'criteria': criteria, 'verdict': 'pass'}}
    monkeypatch.setattr(gates, 'latest', lambda key, role, *args: evidence if role == 'evidence' else None)
    result, _, _ = gates.evaluate('robot', 'v1')
    assert result['B']['pass'] is None
    assert result['H']['pass'] is True
    criteria['corresponding_source_complete'] = {'result': 'pass'}
    assert gates.evaluate('robot', 'v1')[0]['B']['pass'] is True
    (robot / 'LICENSE').unlink()
    result, stage, _ = gates.evaluate('robot', 'v1')
    assert result['B']['pass'] is False
    assert result['H']['pass'] is False
    assert stage == 'licensing_blocked'


def test_replaced_source_cannot_reuse_stale_packet_completeness_pass(bundle, monkeypatch):
    from gri_models import publish
    from gri_models.review import evidence, gates, reviewers, state
    root = bundle[2]
    monkeypatch.setattr(gates, 'ROOT', root)
    monkeypatch.setattr(state, 'ROOT', root)
    monkeypatch.setattr(publish, 'db_meta', lambda m: {})
    robot = root / 'robots' / 'robot'
    robot.mkdir(parents=True)
    (robot / 'model.glb').write_bytes(b'unchanged GLB')
    (robot / 'LICENSE').write_text('GNU GENERAL PUBLIC LICENSE Version 3')
    m = manifest(bundle)
    m.update(source='upstream', source_url='https://example.com', license='GPL-3.0', bytes=100)
    m['provenance']['ai'] = {'used': False}
    m['fidelity']['label'] = 'Engineering description'
    (robot / 'manifest.json').write_text(json.dumps(m))
    old_version = state.version('robot')
    review = root / 'review' / 'robot'
    (review / 'reviews').mkdir(parents=True)
    facts = {'corresponding_source': {'metadata': m['corresponding_source'], 'inspection': 'ready'}}
    (review / 'facts.json').write_text(json.dumps(facts))
    (review / 'viewer-check.json').write_text('{"checks":[]}')
    notice = root / 'notice'
    notice.write_text('Used for: robot\n')
    monkeypatch.setattr(gates, 'LICENCE_FILE', notice)
    record = {'protocol': reviewers.PROTOCOL, 'version': old_version,
              'evidence_basis': evidence.evidence_basis(facts), 'model': 'independent',
              'family': 'other', 'result': {'verdict': 'pass', 'criteria': {
                  k: {'result': 'pass'} for k in (
                      'licence_covers_asset', 'licence_permits_use', 'corresponding_source_complete')}}}
    (review / 'reviews' / 'evidence-1.json').write_text(json.dumps(record))
    assert gates.evaluate('robot', old_version)[0]['B']['pass'] is True

    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
        member = tarfile.TarInfo('BUILD.md')
        member.size = 7
        archive.addfile(member, io.BytesIO(b'changed'))
    data = buffer.getvalue()
    source, provenance, cache = bundle
    (cache / source['local_file']).write_bytes(data)
    source.update(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
    class Opener:
        def open(self, url, timeout):
            return io.BytesIO(data)
    monkeypatch.setattr(copyleft.urllib.request, 'build_opener', lambda *args: Opener())
    m['corresponding_source'], m['corresponding_source_verification'] = copyleft.prepare(source, provenance, cache)
    (robot / 'manifest.json').write_text(json.dumps(m))
    new_version = state.version('robot')
    assert new_version != old_version
    assert copyleft.source_error(m, remote=True) is None
    # Reproduce the former hole: latest() accepts the old pass on stale facts.
    assert gates.latest('robot', 'evidence', new_version, gates.basis_of('robot')) == record
    result, stage, reason = gates.evaluate('robot', new_version)
    assert stage == 'licensing_blocked'
    assert result['B']['pass'] is False and result['H']['pass'] is False
    assert 'regenerate packet and review' in reason
    facts['corresponding_source']['metadata'] = m['corresponding_source']
    (review / 'facts.json').write_text(json.dumps(facts))
    assert gates.latest('robot', 'evidence', new_version, gates.basis_of('robot')) is None
