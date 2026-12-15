#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: Copyright (c) 2026 cheekyb52
set -euo pipefail
[[ "${CREATE_FIRMWARE:-}" == 1 && $# == 1 ]] || { echo "Run through the firmware builder" >&2; exit 1; }
# multiACE 2.00 replaces extruder.py and its coordinate reference.
# Refuse this known-incompatible combination before modifying the image.
case "${PROFILE:-}" in
  *-multiace*) echo "multiACE 2.00 bypasses independent offsets; this combination is not supported on 2.2.0" >&2; exit 1 ;;
esac
rootfs=$(realpath -- "$1")
[[ -d "$rootfs/home/lava/klipper/klippy" ]] || { echo "Missing Klipper tree" >&2; exit 1; }
cd -- "$rootfs"
# Refuse an unreviewed source set before applying any calibration patch.
sha256sum --check --strict <<'CALIBRATION_BASELINE'
9107f1a44a3d9131daa916a31afcbaadcdf686c6a513ec3c5e4b59d7a809d1d6  home/lava/klipper/klippy/kinematics/extruder.py
56be84ec9b7f30cfa496e86591fe5e767ce79d716fd93fdf112dabc25001e5da  home/lava/klipper/klippy/extras/extruder_config_bak.py
5101985efaf803a44845d1cc868a6e2f63bece6ee8a4ef32a5dab624def564c7  home/lava/klipper/klippy/extras/probe_inductance_coil.py
fce61a3256e376b566b8676c8b95f9c3082846881995af8cb0369af581938157  home/lava/klipper/klippy/queuefile.py
CALIBRATION_BASELINE
