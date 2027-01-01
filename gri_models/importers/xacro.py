"""Xacro -> URDF without a ROS install: `$(find pkg)` resolves to package.xml folders inside the source repo."""
from __future__ import annotations

import re
from pathlib import Path

import xacro
from xacro import substitution_args as sa


def packages(repo_dir: Path) -> dict[str, Path]:
    out = {}
    for px in Path(repo_dir).rglob('package.xml'):
        m = re.search(r'<name>\s*([^<\s]+)\s*</name>', px.read_text(errors='ignore'))
        if m:
            out.setdefault(m.group(1), px.parent)
    return out


def expand(path: Path, repo_dir: Path, args: dict | None = None, out: Path | None = None,
           extra: dict | None = None, *, omit_material_include: str | None = None,
           env_properties: dict[str, str] | None = None) -> Path:
    pkgs = {**packages(repo_dir), **{k: Path(v) for k, v in (extra or {}).items()}}

    def find(pkg):
        if pkg not in pkgs:
            raise sa.SubstitutionException(f'package {pkg!r} not in {repo_dir}')
        return str(pkgs[pkg])

    sa._eval_find = find
    sa._eval_dict['find'] = find
    sa._find.__globals__['_eval_find'] = find
    # Older maker Xacros test this optional include with str.__len__(); modern
    # Xacro rejects dunder access. Translate only this known expression, without
    # editing source/includes or relaxing safe_eval for any other expression.
    safe_eval = xacro.safe_eval

    def legacy_extra_include(expr, *a, **kw):
        if isinstance(expr, str) and expr.strip() == 'extra_xacro.__len__() > 0':
            expr = 'len(extra_xacro) > 0'
        return safe_eval(expr, *a, **kw)

    xacro.safe_eval = legacy_extra_include
    try:
        mappings = {k: str(v) for k, v in (args or {}).items()}
        if omit_material_include or env_properties:
            xacro.init_stacks(str(path))
            doc = xacro.parse(None, str(path))
            root = doc.documentElement
            # Freeze a manufacturer's top-level variant selectors. Do not export
            # process-wide variables or change the resolver for nested includes.
            for key, value in (env_properties or {}).items():
                if not re.fullmatch(r'[A-Z_][A-Z_0-9]*', key) or not re.fullmatch(r'[A-Za-z0-9_-]+', value):
                    raise ValueError('expected a literal Xacro environment selector')
                properties = [node for node in root.childNodes if node.nodeName == 'xacro:property'
                              and node.getAttribute('value') == f'$(env {key})']
                if len(properties) != 1:
                    raise ValueError(f'expected exactly one Xacro environment property for {key}')
                properties[0].setAttribute('value', value)
        if omit_material_include:
            # Some robots import a separately licensed colour palette. Omit that one
            # top-level include before expansion, without opening it or changing the checkout.
            if not re.fullmatch(r'\$\(find \w+\)/urdf/materials\.urdf\.xacro', omit_material_include):
                raise ValueError('expected a package material palette')
            matches = [node for node in root.childNodes
                       if node.nodeName == 'xacro:include' and node.getAttribute('filename') == omit_material_include]
            if len(matches) != 1:
                raise ValueError('expected exactly one matching top-level material palette include')
            root.removeChild(matches[0])
        if omit_material_include or env_properties:
            xacro.process_doc(doc, mappings=mappings)
        else:
            doc = xacro.process_file(str(path), mappings=mappings)
    finally:
        xacro.safe_eval = safe_eval
    out = out or Path(path).with_suffix('').with_suffix('.gri.urdf')
    out.write_text(doc.toprettyxml(indent=' '))
    return out
