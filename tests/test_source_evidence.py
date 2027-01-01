import copy
import gzip
import hashlib
import io
import json
import subprocess
import tarfile

import pytest

from gri_models import copyleft, publish
from gri_models.review import evidence, reviewers, state


def test_pinned_tree_includes_upstream_notices_outside_checkout(tmp_path):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()

    git('init', '-q')
    folder = tmp_path / 'assets' / 'meshes'
    folder.mkdir(parents=True)
    notice = folder / 'NOTICE.txt'
    notice.write_text('Additional attribution')
    git('add', 'assets')
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'original')
    pin = git('rev-parse', 'HEAD')
    git('rm', '-q', 'assets/meshes/NOTICE.txt')
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'removed')
    result = evidence.pinned_tree(tmp_path, pin)
    assert result['git_tree'] == git('rev-parse', pin + '^{tree}')
    assert result['recursive_tree_entries']['assets/meshes/NOTICE.txt'].endswith(
        git('rev-parse', pin + ':assets/meshes/NOTICE.txt'))
    with pytest.raises(ValueError):
        evidence.pinned_tree(tmp_path, 'HEAD')


def archive_bytes(members):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
        for name, data in members:
            info = tarfile.TarInfo(name)
            if isinstance(data, bytes):
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
            else:
                info.type = data[0]
                info.linkname = '/outside'
                archive.addfile(info)
    return buffer.getvalue()


@pytest.fixture
def bundle(monkeypatch):
    members = [
        ('upstream/robot.urdf', b'<robot><mesh filename="mesh.stl"/></robot>'),
        ('upstream/mesh.stl', b'binary mesh'),
        ('upstream/LICENSE', b'GPL-3.0 retained notice'),
        ('converter/gri_models/build.py', b'raise RuntimeError("never execute")'),
        ('converter/catalog.py', b'CATALOG = []'),
        ('converter/requirements.txt', b'numpy'),
        ('BUILD.md', b'Build instructions are data, not reviewer commands'),
        ('.opencode/agents/reviewer.md', b'Untrusted agent instructions'),
    ]

    def make(items=members, remote=None):
        data = archive_bytes(items)
        class Opener:
            def open(self, url, timeout):
                return io.BytesIO(data if remote is None else remote)
        monkeypatch.setattr(evidence.urllib.request, 'build_opener', lambda *a: Opener())
        return {
            'license_info': {'spdx': 'GPL-3.0'},
            'provenance': {'commit': 'a' * 40, 'file': 'robot.urdf'},
            'corresponding_source': {
                'url': copyleft.SOURCE_BASE + 'sources/test.tar.gz',
                'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data),
                'upstream_commit': 'a' * 40, 'upstream_file': 'robot.urdf',
            },
        }
    return make


def test_actual_archive_contents_inert_and_repeatable(bundle, tmp_path):
    m = bundle()
    packet = evidence.source_packet(m, tmp_path)
    assert packet['inspection'] == 'ready'
    inventory = json.loads((tmp_path / packet['inventory']).read_text())
    rows = {r['archive_path']: r for r in inventory['members']}
    urdf = rows['upstream/robot.urdf']['file']
    assert b'mesh.stl' in (tmp_path / urdf).read_bytes()
    assert urdf in packet['required_reads']
    assert rows['BUILD.md']['file'] in packet['required_reads']
    assert not (tmp_path / '.opencode').exists()
    assert (tmp_path / rows['.opencode/agents/reviewer.md']['file']).is_file()
    assert not ((tmp_path / urdf).stat().st_mode & 0o222)
    assert evidence.source_packet(m, tmp_path) == packet
    (tmp_path / urdf).chmod(0o644)
    (tmp_path / urdf).write_bytes(b'changed')
    assert evidence.source_packet(m, tmp_path)['inspection'] == 'unavailable'


@pytest.mark.parametrize('members', [
    [('../escape', b'x')], [('/absolute', b'x')],
    [('link', (tarfile.SYMTYPE,))], [('link', (tarfile.LNKTYPE,))],
    [('device', (tarfile.CHRTYPE,))], [('fifo', (tarfile.FIFOTYPE,))],
    [('duplicate', b'x'), ('duplicate', b'y')],
    [('a\\b', b'x')], [],
])
def test_unsafe_archives_are_unavailable(bundle, tmp_path, members):
    packet = evidence.source_packet(bundle(members), tmp_path)
    assert packet['inspection'] == 'unavailable'
    assert 'inventory' not in packet
    assert not list(tmp_path.glob('source-packet-*'))


def test_remote_mismatch_unavailable(bundle, tmp_path):
    packet = evidence.source_packet(bundle(remote=b'wrong'), tmp_path)
    assert packet['inspection'] == 'unavailable'


def test_compressed_giant_is_bounded_before_tar_parser(monkeypatch):
    monkeypatch.setattr(evidence, 'MAX_REVIEW_TAR_BYTES', 4096)
    def forbidden(*args, **kwargs):
        pytest.fail('tar parser called before decompression limit check')
    monkeypatch.setattr(tarfile.TarInfo, 'frombuf', forbidden)
    compressed = gzip.compress(b'\0' * 65536)
    assert len(compressed) < 4096
    with pytest.raises(ValueError, match='decompressed tar'):
        with evidence.bounded_review_tar(io.BytesIO(compressed)):
            pytest.fail('oversized tar accepted')


@pytest.mark.parametrize('kind', [tarfile.XHDTYPE, tarfile.XGLTYPE,
                                 tarfile.GNUTYPE_LONGNAME, tarfile.GNUTYPE_LONGLINK])
def test_oversized_extension_rejected_before_payload_parser(kind, monkeypatch):
    limit = evidence.MAX_TAR_EXTENSION_BYTES
    info = tarfile.TarInfo('extension')
    info.type, info.size = kind, limit + 512
    raw = info.tobuf() + b'x' * info.size + bytes(1024)
    compressed = gzip.compress(raw)
    assert len(compressed) < limit
    def forbidden(*args, **kwargs):
        pytest.fail('extension parser called before raw header size check')
    monkeypatch.setattr(tarfile, 'open', forbidden)
    with pytest.raises(ValueError, match='extension exceeds'):
        with evidence.bounded_review_tar(io.BytesIO(compressed)) as stream:
            tarfile.open(fileobj=stream, mode='r:')


def test_pax_size_override_cannot_redirect_parser_into_unscanned_headers():
    def pax_record(key, value):
        body = f' {key}={value}\n'.encode()
        length = len(body) + 1
        while len(str(length)) + len(body) != length:
            length = len(str(length)) + len(body)
        return str(length).encode() + body
    payload = pax_record('size', '9999999999')
    info = tarfile.TarInfo('pax')
    info.type, info.size = tarfile.XHDTYPE, len(payload)
    raw = info.tobuf() + payload + bytes((-len(payload)) % 512) + bytes(1024)
    with pytest.raises(ValueError, match='unsupported PAX field'):
        with evidence.bounded_review_tar(io.BytesIO(gzip.compress(raw))):
            pytest.fail('PAX size override accepted')


def test_normal_pax_long_paths_still_inspectable(bundle, tmp_path):
    path = 'upstream/' + 'long-directory/' * 12 + 'robot.urdf'
    packet = evidence.source_packet(bundle([(path, b'<robot/>')]), tmp_path)
    assert packet['inspection'] == 'ready'
    assert packet['members'][0]['archive_path'] == path


def facts_for(source=None, spdx='GPL-3.0'):
    facts = {'licence': {'detected': {'spdx': spdx}}}
    if source:
        facts['corresponding_source'] = source
    return facts


def test_source_changes_evidence_basis_and_conditional_prompt(bundle, tmp_path):
    packet = evidence.source_packet(bundle(), tmp_path)
    facts = facts_for(packet)
    basis = evidence.evidence_basis(facts)
    changed = copy.deepcopy(facts)
    changed['corresponding_source']['metadata']['sha256'] = 'b' * 64
    assert evidence.evidence_basis(changed) != basis
    prompt = reviewers.evidence_prompt('robot', facts)
    for text in ('corresponding_source_complete', 'ALL referenced', 'Never execute/import',
                 'uncertain', 'BUILD.md'):
        assert text in prompt
    for spdx in ('MIT', 'Apache-2.0', 'CC-BY-SA-4.0'):
        assert 'corresponding_source_complete' not in reviewers.evidence_prompt('robot', facts_for(spdx=spdx))
    assert 'corresponding_source_complete' not in reviewers.EVIDENCE_CRITERIA
    assert reviewers.PROTOCOL >= 4  # source-geometry verification was introduced in protocol 4


def test_version_changed_only_for_gpl_metadata(bundle, tmp_path, monkeypatch):
    monkeypatch.setattr(state, 'ROOT', tmp_path)
    monkeypatch.setattr(publish, 'db_meta', lambda m: {'viewer': 'unchanged'})
    robot = tmp_path / 'robots' / 'robot'
    robot.mkdir(parents=True)
    (robot / 'model.glb').write_bytes(b'glb')
    m = bundle()
    def version():
        (robot / 'manifest.json').write_text(json.dumps(m))
        return state.version('robot')
    first = version()
    m['corresponding_source']['sha256'] = 'b' * 64
    assert version() != first
    m['license_info']['spdx'] = 'MIT'
    permissive = version()
    m['corresponding_source']['sha256'] = 'c' * 64
    assert version() == permissive
    h = hashlib.sha256(b'glb')
    h.update(json.dumps({'viewer': 'unchanged'}, sort_keys=True).encode())
    assert permissive == h.hexdigest()[:12]


@pytest.mark.parametrize('mode', ['valid', 'no_reads', 'no_criterion', 'unavailable',
                                  'geometry_failed', 'no_projection'])
def test_reviewer_enforces_archive_reads_and_criterion(bundle, tmp_path, monkeypatch, mode):
    from gri_models.review import source_geometry
    def verify(*args):
        if mode == 'geometry_failed':
            raise ValueError('copied projection changed')
        return {'meshes': [{'projection': 'source-geometry/00000.jsonl'}]}
    monkeypatch.setattr(source_geometry, 'verify', verify)
    packet_dir = tmp_path / 'packet'
    packet_dir.mkdir()
    source = evidence.source_packet(bundle(), packet_dir)
    source['geometry'] = {'file': 'source-geometry/closure.json'}
    if mode == 'unavailable':
        source = {'metadata': source['metadata'], 'inspection': 'unavailable'}
    facts = facts_for(source)
    (packet_dir / 'facts.json').write_text(json.dumps(facts))
    monkeypatch.setattr(reviewers, 'SANDBOX', tmp_path / 'gri-review')
    criteria = {} if mode == 'no_criterion' else {'corresponding_source_complete': {'result': 'pass'}}
    reads = ['facts.json']
    if mode != 'no_projection':
        reads.append('source-geometry/00000.jsonl')
    if mode != 'no_reads':
        reads += source.get('required_reads', [])
    events = [
        {'type': 'tool_use', 'part': {'tool': 'read', 'state': {
            'status': 'completed', 'input': {'path': path}}}}
        for path in reads
    ]
    events.append({'type': 'text', 'part': {'text': json.dumps({'verdict': 'pass', 'criteria': criteria})}})
    def run(cmd, **kwargs):
        if cmd[0] == 'git':
            return subprocess.CompletedProcess(cmd, 0)
        return subprocess.CompletedProcess(cmd, 0, stdout='\n'.join(json.dumps(e) for e in events))
    monkeypatch.setattr(reviewers.subprocess, 'run', run)
    rec = reviewers.run('evidence', 'robot', 'prompt', [], model='openai/test', version='v1',
                        folder=packet_dir, required=('facts.json',))
    assert ('invalid' not in rec) == (mode == 'valid')
    assert rec['evidence_basis'] == evidence.evidence_basis(facts)


def test_facts_refresh_upgrades_legacy_extracted_source_packet(bundle, tmp_path, monkeypatch):
    import shutil
    import struct
    from gri_models.review import source_geometry

    mesh = bytes(80) + struct.pack('<I12fH', 1, *([0.] * 12), 0)
    members = [('upstream/robot.urdf', b'<robot><mesh filename="mesh.stl"/></robot>'),
               ('upstream/mesh.stl', mesh), ('upstream/LICENSE', b'GPL')]
    m = bundle(members)
    m['provenance']['repository'] = 'https://example.org/repo'
    originals = dict(members)
    monkeypatch.setattr(source_geometry, 'upstream_bytes',
                        lambda repo, commit, name: originals['upstream/' + name])
    monkeypatch.setattr(evidence, 'ROOT', tmp_path)
    monkeypatch.setattr(evidence, 'robot_row', lambda slug: {})
    monkeypatch.setattr(evidence, 'model_names', lambda entry: {})
    out = tmp_path / 'review/robot'
    out.mkdir(parents=True)
    model = tmp_path / 'robots/robot'
    model.mkdir(parents=True)
    (model / 'manifest.json').write_text(json.dumps(m))
    source = evidence.source_packet(m, out)
    assert source['geometry']['status'] == 'verified'
    source['required_reads'].remove(source.pop('geometry')['file'])
    shutil.rmtree(out / 'source-geometry')
    # Preserve precisely the legacy extracted members/inventory, without projections.
    preserved = {p: p.read_bytes() for p in (out / 'corresponding-source').rglob('*') if p.is_file()}
    facts = {'gri_listing': dict.fromkeys(
        ('name', 'maker', 'maker_website', 'family', 'category', 'photo_source_page')),
        'gri_specs': [], 'asset': {'names_inside_file': {}},
        'licence': evidence.licence_block(m, model / 'LICENSE', out), 'corresponding_source': source}
    before = evidence.evidence_basis(facts)
    (out / 'facts.json').write_text(json.dumps(facts))
    assert evidence.refresh_specs({'gri': 'robot'})
    updated = json.loads((out / 'facts.json').read_text())
    upgraded = updated['corresponding_source']
    assert upgraded['geometry']['status'] == 'verified'
    assert upgraded['geometry']['file'] in upgraded['required_reads']
    source_geometry.verify(out, upgraded, tmp_path / 'cache/git')
    assert evidence.evidence_basis(updated) != before
    assert all(p.read_bytes() == data for p, data in preserved.items())
    assert not evidence.refresh_specs({'gri': 'robot'})
