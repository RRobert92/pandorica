# PANDORICA — analytical tools for electron microscopy
# Copyright (c) 2026 Robert Kiewisz
#
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# See LICENSE for details.

"""File discovery and pairing in :func:`pandorica.io.amira.sort_tomogram_files`."""

import os

import pytest

from pandorica.io import amira

_LATTICE_HEAD = "# AmiraMesh BINARY-LITTLE-ENDIAN 2.1\ndefine Lattice 4 4 2\n"
_GRAPH_HEAD = (
    "# AmiraMesh BINARY-LITTLE-ENDIAN 2.1\ndefine VERTEX 2\ndefine EDGE 1\n"
    'Parameters {\n    ContentType "HxSpatialGraph"\n}\n'
)
# macOS writes an AppleDouble "._<name>" companion next to every file on
# exFAT / FAT / network drives: binary metadata, not Amira data.
_APPLEDOUBLE = b"\x00\x05\x16\x07\x00\x02\x00\x00Mac OS X        " + b"\x00" * 64


def _write(path, data):
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode) as f:
        f.write(data)


def _name(path):
    return path and path.split("/")[-1]


@pytest.mark.parametrize("hidden_first", [True, False])
def test_appledouble_companions_are_ignored(tmp_path, monkeypatch, hidden_first):
    for sec in ("sec01", "sec02"):
        _write(tmp_path / f"{sec}.rec.am", _LATTICE_HEAD)
        _write(tmp_path / f"{sec}.rec_spatialGraph.am", _GRAPH_HEAD)
        _write(tmp_path / f"._{sec}.rec.am", _APPLEDOUBLE)
        _write(tmp_path / f"._{sec}.rec_spatialGraph.am", _APPLEDOUBLE)
    # The directory order depends on the file system; test both extremes.
    listing = sorted(os.listdir(tmp_path), key=lambda f: f.startswith(".") != hidden_first)
    monkeypatch.setattr(amira, "listdir", lambda path: list(listing))

    images, coords = amira.sort_tomogram_files(str(tmp_path))

    assert [_name(p) for p in images] == ["sec01.rec.am", "sec02.rec.am"]
    assert [_name(p) for p in coords] == [
        "sec01.rec_spatialGraph.am",
        "sec02.rec_spatialGraph.am",
    ]
