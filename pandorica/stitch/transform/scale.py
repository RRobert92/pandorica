# PANDORICA — analytical tools for electron microscopy
# Copyright (c) 2026 Robert Kiewisz
#
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# See LICENSE for details.

"""
Scale unit (ρ) for serial-section stitching.

``rho(coords)`` is the median nearest-neighbour spacing of a section. ρ is the natural
length unit of the sampling; expressing sampling-dependent thresholds in units of ρ makes
the pipeline portable across voxel sizes.
"""

import numpy as np

from pandorica.utils.pointcloud import pc_median_dist


def _xyz(coords: np.ndarray) -> np.ndarray:
    """
    Return the spatial ``[x, y, z]`` columns from a point array.

    Accepts the ``[N, 4]`` ``[id, x, y, z]`` spatial-graph contract or a bare
    ``[N, 3]`` point cloud.

    :param coords: Point array of shape ``[N, 4]`` or ``[N, 3]``.
    :type coords: np.ndarray
    :return: Spatial coordinates of shape ``[N, 3]``.
    :rtype: np.ndarray
    """
    coords = np.asarray(coords)
    if coords.ndim != 2 or coords.shape[1] not in (3, 4):
        raise ValueError(f"coords must be [N, 3] or [N, 4]; got shape {coords.shape}")
    return coords[:, 1:4] if coords.shape[1] == 4 else coords


def rho(coords: np.ndarray) -> float:
    """
    Median nearest-neighbour spacing (ρ) of a section, in coordinate units.

    ρ is the dataset-derived length unit used to normalise every spatial
    threshold downstream, replacing voxel-scale-dependent constants.

    :param coords: Spatial graph ``[N, 4]`` (``[id, x, y, z]``) or point cloud
        ``[N, 3]``.
    :type coords: np.ndarray
    :return: Median nearest-neighbour distance.
    :rtype: float
    """
    return float(pc_median_dist(_xyz(coords)))
