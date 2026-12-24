"""Licence policy, model fidelity levels and supported viewing modes.

GRI is a commercial site, so a converted model may be hosted only under a licence that allows
redistribution of modified copies with attribution and without a non-commercial clause.
"""
from __future__ import annotations

import re

ALLOWED = {'Apache-2.0', 'MIT', 'BSD', 'BSD-2-Clause', 'BSD-3-Clause', 'BSD-3-Clause-Clear', 'Clear BSD',
           'CC-BY-4.0', 'CC0-1.0', 'Zlib', 'BSL-1.0', 'ISC', 'MPL-2.0',
           'MulanPSL-2.0',    # permissive; keep the licence text and the notices (section 4)
            'OpenAtom-OHL-1.0',  # no SPDX id; permissive: licence copy or URL, notices, modification notice (3.1)
            # Retain both original licences/notices; asset coverage still needs independent review.
            'Apache-2.0 AND BSD-3-Clause', 'MIT AND Apache-2.0'}
SHARE_ALIKE = {'CC-BY-SA-4.0', 'CC-BY-SA-3.0'}          # ok, but our GLB is then shared under the same licence
REVIEW = {'GPL-2.0', 'GPL-3.0', 'LGPL-2.1', 'LGPL-3.0', 'NASA-1.3',
          'Universal Robots Terms for Graphical Documentation'}  # needs a human reading of the terms


# Class "built from the maker's public CAD file" (GRI decision of 24 Dec 2026, data/DECISIONS.md): the maker's own
# public file, no licence stated, shown with credit and a source link. Never CC BY, never offered for download.
MAKER_CAD = 'LicenseRef-Maker-Public-CAD'


def license_status(spdx: str | None) -> str:
    """'allowed' | 'share-alike' | 'maker-cad' | 'review' | 'blocked'."""
    if not spdx:
        return 'review'
    s = spdx.strip()
    if s == MAKER_CAD:
        return 'maker-cad'
    if s in ALLOWED:
        return 'allowed'
    if s in SHARE_ALIKE:
        return 'share-alike'
    if re.search(r'\bNC\b|-NC-|-NC$|\bND\b|-ND-|-ND$|proprietary|all rights reserved', s, re.I):
        return 'blocked'
    return 'review'


def detect_spdx(text: str) -> str | None:
    """Best-effort SPDX id from a LICENSE file's text."""
    t = text[:4000]
    # the title line wins (some BSD files quote an Apache-licensed third-party part further down)
    head = re.sub(r'^== .* ==\s*', '', text.strip())[:120]  # combined files start with '== <path> =='
    for rx, spdx in ((r'^BSD 3-Clause', 'BSD-3-Clause'), (r'^BSD 2-Clause', 'BSD-2-Clause'), (r'^MIT License', 'MIT'),
                     (r'^\s*Apache License', 'Apache-2.0')):
        if re.search(rx, head, re.I) and 'clear' not in head.lower():
            return spdx
    rules = [
        (r'Apache License,?\s+Version 2\.0', 'Apache-2.0'),
        (r'BSD 3-Clause Clear|Clear BSD', 'BSD-3-Clause-Clear'),
        (r'Redistribution and use in source and binary forms.*?Neither the name', 'BSD-3-Clause'),
        (r'Redistribution and use in source and binary forms', 'BSD-2-Clause'),
        (r'Permission is hereby granted, free of charge', 'MIT'),
        (r'Attribution-NonCommercial', 'CC-BY-NC-4.0'),
        (r'Attribution-ShareAlike 4\.0', 'CC-BY-SA-4.0'),
        (r'Attribution 4\.0 International', 'CC-BY-4.0'),
        (r'GNU LESSER GENERAL PUBLIC LICENSE', 'LGPL-3.0'),
        (r'GNU GENERAL PUBLIC LICENSE\s+Version 3', 'GPL-3.0'),
        (r'Mozilla Public License,? v(ersion)? 2\.0', 'MPL-2.0'),
        (r'Universal Robots', 'Universal Robots Terms for Graphical Documentation'),
        (r'木兰宽松许可证[，,]\s*第2版|Mulan Permissive Software License[，,]\s*Version 2', 'MulanPSL-2.0'),
        (r'开放原子开放硬件许可证\s*第一版|OpenAtom Open Hardware License,?\s*Version 1\.0', 'OpenAtom-OHL-1.0'),
    ]
    for rx, spdx in rules:
        if re.search(rx, t, re.S | re.I):
            return spdx
    return None


FIDELITY = {
    1: ('reconstructed-exterior', 'Reconstructed exterior'),
    2: ('segmented-exterior', 'Segmented exterior'),
    3: ('engineering-description', 'Engineering description'),
    4: ('verified-cad', 'Verified engineering CAD'),
}


def modes(fidelity: int, n_parts: int, n_joints: int, internals: bool = False) -> list[str]:
    """Viewer modes the geometry actually supports (never more)."""
    m = ['orbit']
    if fidelity >= 2 and n_parts >= 2:
        m += ['explode', 'parts']
    if fidelity >= 3 and n_joints > 0:
        m.append('joints')
    if fidelity >= 4 and internals:
        m.append('internals')
    return m
