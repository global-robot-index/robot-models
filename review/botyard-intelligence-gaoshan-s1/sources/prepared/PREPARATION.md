# Botyard Intelligence Gaoshan S1 — right forearm and hand (prepared source)

Source: `s1_dexhand_right.urdf` and its 24 STL meshes, sent to Global Robot Index by Botyard Intelligence
(sales@botyard.ai) on 24 Dec 2026 in `s1_dexhand_urdf.zip`.

Permission (email from sales@botyard.ai, 24 Dec 2026 12:58 HKT), asked as "interactive 3D view, credited to
Botyard and free to view and download": "Yes, the urdf files can be converted, we can follow Apache 2.0 license."

Only change by GRI to the maker's files: in the URDF every mesh path `file:///home/botyard/下载/s1_dexhand_urdf/`
was replaced by the empty prefix, so the mesh paths are relative (`meshes/gs_s1/...`). Meshes are byte-identical to the
maker's files. The maker's README is kept as `MAKER-README.md`.

## Our question and what the maker's answer covers

Our question to Botyard Intelligence of 23 Dec 2026 (the licence part, as sent): "B) URDF: may we convert the files into
an interactive 3D view, credited to Botyard and free to view and download? If yes, which licence should we show ..."
(the rest of the sentence is not reproduced here; the question asked for the licence to be named).

The maker's answer (24 Dec 2026 12:58 HKT): "Yes, the urdf files can be converted, we can follow Apache 2.0 license."

What "the urdf files" are: the maker's folder holds ONE archive, `s1_dexhand_urdf.zip`, which contains the URDF files
(`s1_dexhand_left/right.urdf`, `s1_hand_left/right.urdf`), all the STL meshes they use (`meshes/gs_s1/`, 24 of them are used by
`s1_dexhand_right.urdf`), a README and a preview script, together. The URDF cannot be shown without its meshes, so the
meshes are part of "the urdf files" the maker agreed to; no separate mesh licence was offered or asked for.

Wrist: the archive's wrist meshes are `falink1.STL` and `pmbase.STL` only (small linkage parts). It has no mesh for the two long
connecting rods between forearm and palm that the product photo shows.
