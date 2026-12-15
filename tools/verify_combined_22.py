#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: Copyright (c) 2026 cheeky-bastard
"""Verify packed calibration changes and preservation of stock 2.2 motion."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def functions(data, prefix=''):
    result = {}
    tree = ast.parse(data) if isinstance(data, (str, bytes)) else data
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            result[prefix + node.name] = ast.dump(node, include_attributes=False)
        elif isinstance(node, ast.ClassDef):
            result.update(functions(node, prefix + node.name + '.'))
    return result


def verify(profile):
    lock = json.loads(Path('combined-source-lock.json').read_bytes())
    assert lock['firmware_line'] == '2.2.0'
    variant = next(v for v in lock['variants'] if v['profile'] == profile)
    packed = Path('tmp/calibration-verification')
    stock_container = Path('tools/tmp/test')
    stock = Path('tmp/extracted-2.2.0/rootfs')
    built = Path('tmp/firmware/rootfs')
    image = packed / 'rk-unpacked/rootfs.img'
    records = {}

    def read(relative):
        data = subprocess.check_output(['unsquashfs', '-cat', str(image), relative])
        assert data == (built / relative).read_bytes(), 'Packed/build mismatch: ' + relative
        records[relative] = digest(data)
        return data

    assert read('etc/BUILD_PROFILE').decode().strip() == variant['display_name']
    for name in ('etc/FULLVERSION', 'etc/BUILD_VERSION'):
        label = read(name).decode()
        assert variant['display_name'] in label and 'cheeky' not in label.lower()

    # Every updater payload, including both AT32 images, is stock byte-for-byte.
    updater = {}
    for name in ('UPFILE_MAGIC_VER', 'UPFILE_EXT', 'at32f403a.bin', 'at32f415.bin', 'gd32h757.bin', 'MCU_DESC'):
        data = (packed / name).read_bytes()
        assert data == (stock_container / name).read_bytes(), name
        updater[name] = digest(data)

    # Check original Snapmaker phase modules, stepper/helper interfaces and
    # recovery payloads separately from the deliberately modified native files.
    for relative, expected in lock['stock_preserved_files'].items():
        data = read(relative)
        assert digest(data) == expected, relative
        assert data == (stock / relative).read_bytes(), relative
    for relative, expected in lock['paxx_motion_files'].items():
        assert digest(read(relative)) == expected, relative

    allowed = {
        'klippy/kinematics/extruder.py': ({
            'PrinterExtruder._update_extruder_offset',
            'PrinterExtruder.get_center_base_position',
            'PrinterExtruder.cmd_SET_EXTRUDER_BASE_POSITION'}, {
            'PrinterExtruder._save_base_position_preserving_reference'}),
        'klippy/extras/extruder_config_bak.py': ({
            'ExtruderConfigBak.__init__', 'ExtruderConfigBak.update_extruder_config', 'load_config'}, {
            'ExtruderConfigBak.validate_base_position', 'ExtruderConfigBak._reference_from_data',
            'ExtruderConfigBak.load_offset_reference', 'ExtruderConfigBak.get_offset_reference',
            'ExtruderConfigBak.get_status', 'ExtruderConfigBak.update_base_positions'}),
        'klippy/extras/probe_inductance_coil.py': ({
            'ExtruderOffsetCalibration.cmd_EXTRUDER_OFFSET_ACTION_SAVE_RESULT'}, set()),
    }
    for entry in lock['native_files']:
        relative = 'home/lava/klipper/' + entry['path']
        data = read(relative)
        expected = (lock['afc_extruder_sha256'] if variant['afc'] and entry['path'].endswith('kinematics/extruder.py')
                    else entry['modified_sha256'])
        assert digest(data) == expected, relative
        compile(data, relative, 'exec')
        if entry['path'] in allowed:
            before = functions((stock / relative).read_bytes())
            after = functions(data)
            changed, added = allowed[entry['path']]
            changed = set(changed)
            if variant['afc'] and entry['path'].endswith('kinematics/extruder.py'):
                changed.add('ExtruderStepper._get_extruder_index')
            assert set(before) - set(after) == set(), relative
            assert set(after) - set(before) == added, relative
            assert {key for key in before if before[key] != after[key]} == changed, relative

    macro_name = 'usr/local/share/firmware-config/extended/klipper/70_tool_offsets.cfg'
    macro = read(macro_name)
    assert digest(macro) == lock['macro_sha256']
    assert b'\n    PROBE_XYZ_OFFSET_CALIBRATE_ADVANCED ' in macro
    assert b'\n    PROBE_XYZ_OFFSET_CALIBRATE ' not in macro
    assert digest(read('home/lava/klipper/klippy/queuefile.py')) == lock['queuefile_sha256']
    cleanup = read('usr/local/share/firmware-config/force-cleanup.sha256').decode()
    for expected in (
        'ea4733329ae5575a5b42d26284f8d79178f5153bdb2cbe832907df749625cde0  klipper/70_tool_offsets.cfg',
        'e3190a1073e0829f411c0f13bbb31a15ed85e2e9c159af01f2e2b4ff0d37ae8d  klipper/71_phase.cfg'):
        assert expected in cleanup.splitlines()
    listing = subprocess.check_output(['unsquashfs', '-ll', str(image)]).decode()
    for forbidden in ('/usr/local/share/phase-stepping/', '/extended/klipper/71_phase.cfg',
                      '/etc/init.d/S49phase-config', '/klippy/extras/motor_harmonics.py'):
        assert forbidden not in listing, forbidden

    if variant['afc']:
        metadata = json.loads(read('home/lava/AFC-Klipper-Add-On/build-source.json'))
        assert metadata['source_commit'] == lock['afc_source_commit']
        installer = read('home/lava/AFC-Klipper-Add-On/include/U1_extended_firmware_install.sh')
        assert digest(installer) == lock['afc_installer_modified_sha256']
        assert b'/oem/.debug' not in installer
        read('usr/local/sbin/afc-restore-modules')
        read('etc/hooks/klipper.d/12-afc.sh')
        assert b'if_cmd: test -e /var/run/printer-v1' in read('usr/local/share/firmware-config/functions/26_enable_afc.yaml')

    report = {'profile': profile, 'motion': 'Snapmaker stock 2.2 phase stepping',
              'updater_sha256': updater, 'verified_payload_sha256': records,
              'native_ast_scope_verified': True, 'stock_probe_phase_wrapper_preserved': True,
              'justin_phase_overlay_included': False, 'hardware_acceptance': 'pending',
              'multiace_combination': 'blocked pending provider-specific integration'}
    Path('firmware/verification.json').write_text(json.dumps(report, indent=2) + '\n')
    Path('firmware/payload-sha256.txt').write_text(''.join(value + '  ' + key + '\n' for key, value in sorted(records.items())))
    print('Packed payload, stock MCU/recovery/phase preservation, calibration AST scope and migration hashes verified')


if __name__ == '__main__':
    verify(sys.argv[1])
