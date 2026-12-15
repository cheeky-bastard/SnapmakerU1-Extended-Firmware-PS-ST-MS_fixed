#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: Copyright (c) 2026 cheekyb52
set -euo pipefail
[[ "${CREATE_FIRMWARE:-}" == 1 && $# == 1 ]] || { echo "Run through the firmware builder" >&2; exit 1; }
rootfs=$(realpath -- "$1")
[[ -d "$rootfs/home/lava/klipper/klippy" ]] || { echo "Missing Klipper tree" >&2; exit 1; }
cd -- "$rootfs"
sha256sum --check --strict <<'CALIBRATION_MODIFIED'
1edd4812880e46366d0a20446b2d650037980e3abecae0f2fc75f78ee49127a9  home/lava/klipper/klippy/kinematics/extruder.py
4191b1df2f750572e9274f849de8129adbccb4ef8266d2805665aa4dabb303db  home/lava/klipper/klippy/extras/extruder_config_bak.py
7a0458423c171b551dff328a8d9bc74bf398626a578db0afa76cc34b7eb3f71c  home/lava/klipper/klippy/extras/probe_inductance_coil.py
CALIBRATION_MODIFIED
python3 -B - "$rootfs" <<'CHECK_PYTHON'
from pathlib import Path
import sys
root=Path(sys.argv[1])/'home/lava/klipper'
for relative in ('klippy/kinematics/extruder.py','klippy/extras/extruder_config_bak.py','klippy/extras/probe_inductance_coil.py'):
    path=root/relative
    compile(path.read_bytes(),str(path),'exec')
print('Calibration Python syntax verified without imports or bytecode writes')
CHECK_PYTHON
