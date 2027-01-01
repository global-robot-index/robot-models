"""Offline tests for gri_models.sources.simready.verify_package.

Fake USD bytes only; no USD parser is ever invoked (no pxr imports).
"""
import hashlib
import json
from pathlib import Path

import pytest

from gri_models.sources import simready

ROOT_NAME = "test/standardbots_test.usd"
ROOT_BYTES = b"fake-root-usd"
LINK_BYTES = b"fake-link-usd"
BOM_NAME = "com.nvidia.simready.packaging.bom.json"
MANIFEST_NAME = "com.nvidia.simready.packaging.json"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def make_package(root: Path) -> None:
    """Build a minimal SimReady package with a manifest, BOM and two USDs."""
    _write(root / ROOT_NAME, ROOT_BYTES)
    _write(root / "test" / "link.usd", LINK_BYTES)

    bom = {
        "items": [
            {"relative_path": ROOT_NAME, "size": len(ROOT_BYTES),
             "hash": {"sha256": _sha256(ROOT_BYTES)}},
            {"relative_path": "test/link.usd", "size": len(LINK_BYTES),
             "hash": {"sha256": _sha256(LINK_BYTES)}},
        ]
    }
    bom_bytes = json.dumps(bom, sort_keys=True).encode("utf-8")
    _write(root / ".metadata" / BOM_NAME, bom_bytes)

    manifest = {
        "license": "cc-by-4.0",
        "metadata": [
            {"name": BOM_NAME, "hash": {"sha256": _sha256(bom_bytes)}},
        ],
    }
    _write(root / MANIFEST_NAME, json.dumps(manifest, sort_keys=True).encode("utf-8"))


def _digest(root: Path) -> str:
    return _sha256((root / MANIFEST_NAME).read_bytes())


def test_verify_success(tmp_path: Path) -> None:
    root = tmp_path / "standardbots_test"
    make_package(root)
    simready.verify_package(root, ROOT_NAME, _digest(root))


def test_tampered_auxiliary_layer_raises(tmp_path: Path) -> None:
    root = tmp_path / "standardbots_test"
    make_package(root)
    # Same length, wrong hash -> BOM entry no longer matches.
    _write(root / "test" / "link.usd", b"fake-LINK-usd")
    with pytest.raises(ValueError):
        simready.verify_package(root, ROOT_NAME, _digest(root))


def test_unlisted_root_raises(tmp_path: Path) -> None:
    root = tmp_path / "standardbots_test"
    make_package(root)
    _write(root / "test" / "other.usd", b"fake-other-usd")
    with pytest.raises(ValueError):
        simready.verify_package(root, "test/other.usd", _digest(root))
