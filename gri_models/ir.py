"""Intermediate representation shared by every importer.

Importers (MJCF, URDF, meshes, ...) turn a source model into a RobotIR in its own
frame (metres, `up` axis as given). Processing then normalises it, so the viewer
never needs to know where a model came from.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Piece:
    """One visual geometry in world coordinates at the rest pose."""
    v: np.ndarray          # (n, 3) float64
    f: np.ndarray          # (m, 3) int64
    rgba: np.ndarray       # (4,) float in 0..1


@dataclass
class Body:
    """A rigid link of the robot (MJCF body / URDF link)."""
    key: str               # stable id inside the model (e.g. 'b12' or the link name)
    name: str              # name in the source file
    parent: str | None     # key of the parent body, None for the root
    origin: np.ndarray     # (3,) frame origin in world
    pieces: list[Piece] = field(default_factory=list)


@dataclass
class Joint:
    """A documented joint between two bodies, world frame at the rest pose."""
    name: str
    type: str              # revolute | prismatic | continuous | ball | free | fixed
    parent: str | None     # body key
    child: str             # body key
    origin: np.ndarray     # (3,) pivot
    axis: np.ndarray       # (3,) unit axis
    limit: tuple[float, float] | None = None  # rad or m
    mimic: tuple[str, float, float] | None = None  # (leader joint, multiplier, offset): q = m * q_leader + o


@dataclass
class RobotIR:
    bodies: list[Body]
    joints: list[Joint]
    up: str = 'z'          # 'z' (ROS, MuJoCo) or 'y' (glTF)
    source_format: str = ''
    notes: list[str] = field(default_factory=list)
    workspace: dict | None = None  # STEP: ruler from a separate, omitted swept volume

    def body(self, key: str) -> Body:
        return next(b for b in self.bodies if b.key == key)

    def geo_bodies(self) -> list[Body]:
        return [b for b in self.bodies if b.pieces]
